"""Read-only Google Cloud inventory. Run with --help for options."""

import argparse
import concurrent.futures
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--organization", required=True)
    parser.add_argument("--quota-project", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    executable = shutil.which("gcloud.cmd" if os.name == "nt" else "gcloud")
    if not executable:
        parser.error("gcloud is not on PATH")
    args.output.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, CLOUDSDK_CORE_DISABLE_PROMPTS="1")
    errors = []

    def read(label, *command):
        try:
            format_flag = [] if any(part.startswith("--format=") for part in command) else ["--format=json"]
            quota_flag = [] if command[:2] == ("billing", "projects") else [f"--billing-project={args.quota_project}"]
            result = subprocess.run(
                [executable, *command, *quota_flag, *format_flag],
                capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=180,
            )
            if result.returncode:
                errors.append({"operation": label, "error": result.stderr.strip()[:1200]})
                return None
            return json.loads(result.stdout or "null")
        except (subprocess.TimeoutExpired, ValueError, OSError) as exc:
            errors.append({"operation": label, "error": str(exc)[:300]})
            return None

    def save(name, data):
        (args.output / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    projects = read("projects", "projects", "list")
    if projects is None:
        save("errors.json", errors)
        raise SystemExit("Cannot list projects. See errors.json.")
    save("projects.json", projects)
    org_iam = read("organization IAM policy", "organizations", "get-iam-policy", args.organization)
    folders = read("organization folders", "resource-manager", "folders", "list", f"--organization={args.organization}")
    save("org-iam.json", org_iam)
    save("folders.json", folders)
    folder_policies = {}
    pending = list(folders or [])
    seen_folders = set()
    while pending and len(seen_folders) < 200:
        folder = pending.pop(0).get("name", "").removeprefix("folders/")
        if not folder or folder in seen_folders:
            continue
        seen_folders.add(folder)
        folder_policies[folder] = read(f"folder {folder} IAM", "resource-manager", "folders", "get-iam-policy", folder)
        pending.extend(read(f"folder {folder} children", "resource-manager", "folders", "list", f"--folder={folder}") or [])
    save("folder-iam.json", folder_policies)
    scope = f"--scope=organizations/{args.organization}"
    assets = read("organization assets", "asset", "search-all-resources", scope, "--limit=10001")
    policies = read("organization IAM", "asset", "search-all-iam-policies", scope, "--limit=10001")
    # Keep resource identifiers and IAM bindings, excluding descriptive asset payloads.
    save("assets.json", None if assets is None else [
        {k: a.get(k) for k in ("name", "assetType", "project", "location", "parentFullResourceName")}
        for a in assets
    ])
    save("iam-policies.json", None if policies is None else [
        {k: p.get(k) for k in ("resource", "assetType", "project", "policy")}
        for p in policies
    ])
    activity_probe = read("activity availability", "policy-intelligence", "query-activity",
                          "--activity-type=serviceAccountLastAuthentication", f"--project={args.quota_project}", "--limit=1")

    jobs = []
    for project in projects:
        pid = project["projectId"]
        flag = f"--project={pid}"
        jobs.extend([
            (pid, "accounts", ("iam", "service-accounts", "list", flag)),
            (pid, "iam", ("projects", "get-iam-policy", pid)),
            (pid, "services", ("services", "list", "--enabled", flag)),
            (pid, "billing", ("billing", "projects", "describe", pid)),
            (pid, "audit", ("logging", "read", 'protoPayload.authenticationInfo.principalEmail:"gserviceaccount.com"',
                            "--freshness=90d", "--limit=1000", flag,
                            '--format=json(timestamp,protoPayload.authenticationInfo.principalEmail,protoPayload.serviceName,protoPayload.methodName)')),
        ])
        if activity_probe is not None:
            jobs.append((pid, "activity", ("policy-intelligence", "query-activity",
                                           "--activity-type=serviceAccountLastAuthentication", flag, "--limit=10000")))

    results = {p["projectId"]: {} for p in projects}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(read, f"{pid} {kind}", *command): (pid, kind) for pid, kind, command in jobs}
        for future in concurrent.futures.as_completed(futures):
            pid, kind = futures[future]
            results[pid][kind] = future.result()

    key_jobs = [(pid, account["email"]) for pid, data in results.items()
                for account in (data.get("accounts") or []) if account.get("email")]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(read, f"{pid} keys {email}", "iam", "service-accounts", "keys", "list",
                               f"--iam-account={email}", f"--project={pid}"): (pid, email)
                   for pid, email in key_jobs}
        for future in concurrent.futures.as_completed(futures):
            pid, email = futures[future]
            keys = future.result()
            results[pid].setdefault("keys", {})[email] = None if keys is None else [
                {k: key.get(k) for k in ("name", "keyType", "keyOrigin", "validAfterTime", "validBeforeTime", "disabled")}
                for key in keys
            ]

    save("project-details.json", results)
    save("billing.json", {pid: data.get("billing") or {} for pid, data in results.items()})
    save("errors.json", errors)
    with (args.output / "project-summary.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["project_id", "display_name", "accounts", "enabled_apis", "billing_enabled", "audit_events_sampled", "activity_available", "review"])
        for project in projects:
            pid = project["projectId"]
            data = results[pid]
            count = lambda key: "unknown" if data.get(key) is None else len(data[key])
            billing = data.get("billing") or {}
            writer.writerow([pid, project.get("name", ""), count("accounts"), count("services"),
                             billing.get("billingEnabled", "unknown"), count("audit"),
                             "yes" if data.get("activity") is not None else "no",
                             "manual dependency review required"])
    save("scope.json", {"timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                        "organization": args.organization, "quota_project": args.quota_project,
                        "visible_projects": len(projects), "asset_limit_reached": assets is not None and len(assets) >= 10001,
                        "iam_limit_reached": policies is not None and len(policies) >= 10001,
                        "folder_limit_reached": bool(pending),
                        "audit_limit_per_project": 1000, "audit_window_days": 90,
                        "note": "Missing data is unknown. Logs are sampled and do not prove inactivity."})
    print(f"Inventory saved to {args.output}. {len(projects)} projects, {len(key_jobs)} accounts, {len(errors)} unavailable operations.")


if __name__ == "__main__":
    main()
