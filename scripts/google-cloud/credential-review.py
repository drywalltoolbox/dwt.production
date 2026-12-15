"""Review service account authentication, grants and impersonation policies."""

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
    args = parser.parse_args()
    root = args.inventory
    read = lambda name: json.loads((root / name).read_text(encoding="utf-8-sig"))
    details = read("project-details.json")
    auth = read("auth-usage-90d.json")["projects"]
    with (root / "service-account-bindings.csv").open(encoding="utf-8-sig", newline="") as handle:
        grants = list(csv.DictReader(handle))
    gcloud = shutil.which("gcloud.cmd" if os.name == "nt" else "gcloud")
    if not gcloud:
        parser.error("gcloud is not on PATH")
    jobs = [(pid, a) for pid, data in details.items() for a in data.get("accounts") or []]

    def policy(job):
        pid, account = job
        try:
            result = subprocess.run([gcloud, "iam", "service-accounts", "get-iam-policy", account["email"],
                                     "--project=" + pid, "--billing-project=" + args.quota_project, "--format=json"],
                                    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
                                    env=dict(os.environ, CLOUDSDK_CORE_DISABLE_PROMPTS="1"))
            if result.returncode:
                return account["email"], None
            return account["email"], json.loads(result.stdout)
        except (ValueError, OSError, subprocess.TimeoutExpired):
            return account["email"], None

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        policies = dict(pool.map(policy, jobs))
    (root / "service-account-iam-policies.json").write_text(json.dumps(policies, indent=2), encoding="utf-8")
    rows, key_rows = [], []
    for pid, account in jobs:
        email = account["email"]
        uid = account.get("uniqueId")
        metrics = auth.get(pid, {})
        account_metric = metrics.get("service_account/authn_events_count", {})
        key_metric = metrics.get("service_account/key/authn_events_count", {})
        events = [s for s in account_metric.get("series", []) if s["unique_id"] == uid]
        key_events = [s for s in key_metric.get("series", []) if s["unique_id"] == uid]
        roles = sorted({r["resource"].replace("//cloudresourcemanager.googleapis.com/", "") + " " + r["role"]
                        for r in grants if r["service_account"] == email})
        policy_data = policies[email]
        impersonators = sorted({b["role"] + " " + m for b in (policy_data or {}).get("bindings", []) for m in b.get("members", [])})
        keys = (details[pid].get("keys") or {}).get(email)
        count = sum(s["events"] for s in events)
        status = "Observed authentication - preserve" if count else "No account authentication observed - verify dependencies"
        if account_metric.get("status") != "complete" or keys is None or policy_data is None:
            status += " (incomplete evidence)"
        rows.append({"project_id": pid, "account": email, "protected_project": pid in args.protect_project,
                     "disabled": account.get("disabled", False), "auth_events_90d": count,
                     "auth_status": account_metric.get("status", "unknown"),
                     "latest_auth_hour_end": max((s["latest_hour_end"] for s in events if s["latest_hour_end"]), default="unknown"),
                     "grants_found": " | ".join(roles), "impersonation_policy": "unknown" if policy_data is None else " | ".join(impersonators),
                     "review": status})
        for key in keys or []:
            if key.get("keyType") != "USER_MANAGED":
                continue
            key_id = key.get("name", "").split("/")[-1]
            matching = [s for s in key_events if s["key_id"] == key_id]
            key_count = sum(s["events"] for s in matching)
            key_rows.append({"project_id": pid, "account": email, "key_id": key_id, "created": key.get("validAfterTime"),
                             "disabled": key.get("disabled", False), "auth_events_90d": key_count,
                             "auth_status": key_metric.get("status", "unknown"),
                             "latest_auth_hour_end": max((s["latest_hour_end"] for s in matching if s["latest_hour_end"]), default="unknown"),
                             "review": "Preserve - observed authentication" if key_count else "Verify consumers before disabling"})
    for name, records in (("credential-review.csv", rows), ("user-managed-key-review.csv", key_rows)):
        with (root / name).open("w", encoding="utf-8-sig", newline="") as handle:
            if records:
                writer = csv.DictWriter(handle, fieldnames=list(records[0]))
                writer.writeheader()
                writer.writerows(records)
    print("Reviewed", len(rows), "accounts and", len(key_rows), "user-managed keys. No cloud changes made.")


if __name__ == "__main__":
    main()
