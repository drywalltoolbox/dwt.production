"""Collect bounded admin activity and rank projects for retirement review."""

import argparse
import concurrent.futures
import csv
import json
import os
import shutil
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--quota-project", required=True)
    parser.add_argument("--protect-project", action="append", default=[])
    parser.add_argument("--reuse-activity", action="store_true", help="Reuse the saved administrative log sample")
    args = parser.parse_args()
    root = args.inventory
    read = lambda name: json.loads((root / name).read_text(encoding="utf-8-sig"))
    projects = read("projects.json")
    details = read("project-details.json")
    billing = read("billing.json")
    usage = read("api-usage-30d.json")["projects"]
    asset_inventory = read("assets.json")
    assets = asset_inventory or []
    gcloud = shutil.which("gcloud.cmd" if os.name == "nt" else "gcloud")
    if not gcloud:
        parser.error("gcloud is not on PATH")

    def activity(pid):
        command = [gcloud, "logging", "read", 'log_id("cloudaudit.googleapis.com/activity")',
                   "--freshness=365d", "--limit=100", "--order=desc", "--project=" + pid,
                   "--billing-project=" + args.quota_project,
                   "--format=json(timestamp,protoPayload.serviceName,protoPayload.methodName)"]
        try:
            response = subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                                      errors="replace", timeout=120, env=dict(os.environ, CLOUDSDK_CORE_DISABLE_PROMPTS="1"))
            if response.returncode:
                return {"status": "unavailable", "events": []}
            events = json.loads(response.stdout or "[]")
            return {"status": "sample_limit" if len(events) >= 100 else "complete", "events": events}
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return {"status": "unavailable", "events": []}

    if args.reuse_activity:
        admin = read("admin-activity-365d.json")
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
            admin = dict(zip((p["projectId"] for p in projects), pool.map(activity, (p["projectId"] for p in projects))))
    (root / "admin-activity-365d.json").write_text(json.dumps(admin, indent=2), encoding="utf-8")
    ignored = {"cloudresourcemanager.googleapis.com/Project", "serviceusage.googleapis.com/Service",
               "compute.googleapis.com/Route", "compute.googleapis.com/Subnetwork",
               "logging.googleapis.com/LogSink", "logging.googleapis.com/LogBucket"}
    rows = []
    for p in projects:
        pid = p["projectId"]
        data = details.get(pid, {})
        services = usage.get(pid, {})
        requests = sum(services.get("requests_by_service", {}).values())
        types = sorted({a["assetType"] for a in assets if a.get("project") == "projects/" + p["projectNumber"]
                        and a.get("assetType") not in ignored})
        accounts = data.get("accounts")
        active = admin[pid]
        events = active["events"]
        methods = sorted({(e.get("protoPayload") or {}).get("methodName", "") for e in events} - {""})
        noteworthy = [m for m in methods if not (m == "CreateProject" or m.endswith(".EnableService")
                                                  or m.endswith(".GetOperation"))]
        billed = billing.get(pid, {}).get("billingEnabled", "unknown")
        if pid in args.protect_project:
            decision = "Protected connected project"
        elif types or accounts or requests or billed is True or noteworthy:
            decision = "Investigate dependencies before retirement"
        elif asset_inventory is None or billed == "unknown" or accounts is None or services.get("status") != "complete" or active["status"] != "complete" or not data.get("iam"):
            decision = "Incomplete evidence"
        else:
            decision = "Priority retirement review - owner confirmation required"
        rows.append({"project_id": pid, "review": decision, "billing_enabled": billed,
                     "direct_project_owners": ", ".join(member for binding in (data.get("iam") or {}).get("bindings", [])
                                                        if binding["role"] == "roles/owner" for member in binding.get("members", [])),
                     "accounts": "unknown" if accounts is None else len(accounts), "api_requests_30d": int(requests),
                     "api_usage_status": services.get("status", "unknown"), "admin_activity_status": active["status"],
                     "latest_admin_event": events[0].get("timestamp", "unknown") if events else "none observed",
                     "admin_methods_requiring_review": ", ".join(noteworthy),
                     "other_asset_types": ", ".join(types)})
    rows.sort(key=lambda r: (not r["review"].startswith("Priority"), r["project_id"]))
    with (root / "retirement-review.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else ["project_id"])
        writer.writeheader()
        writer.writerows(rows)
    print("Retirement review saved for", len(rows), "projects. No cloud changes made.")


if __name__ == "__main__":
    main()
