"""Build review CSVs from an inventory directory. Makes no cloud changes."""

import argparse
import collections
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--protect-project", action="append", default=[], help="Project ID to exclude from retirement review")
    args = parser.parse_args()
    root = args.inventory

    def read(name, default=None):
        path = root / name
        return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else default

    def write_csv(name, fields, rows):
        with (root / name).open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    projects = read("projects.json", [])
    details = read("project-details.json", {})
    assets = read("assets.json", []) or []
    policies = read("iam-policies.json", []) or []
    billing = read("billing.json", {})
    bindings = set()
    for binding in (read("org-iam.json", {}) or {}).get("bindings", []):
        for member in binding.get("members", []):
            bindings.add(("organization", binding["role"], member, bool(binding.get("condition"))))
    for folder, policy in (read("folder-iam.json", {}) or {}).items():
        for binding in (policy or {}).get("bindings", []):
            for member in binding.get("members", []):
                bindings.add(("folders/" + folder, binding["role"], member, bool(binding.get("condition"))))
    for pid, data in details.items():
        for binding in (data.get("iam") or {}).get("bindings", []):
            for member in binding.get("members", []):
                bindings.add(("projects/" + pid, binding["role"], member, bool(binding.get("condition"))))
    for policy in policies:
        for binding in (policy.get("policy") or {}).get("bindings", []):
            for member in binding.get("members", []):
                bindings.add((policy.get("resource", ""), binding["role"], member, bool(binding.get("condition"))))

    sa_bindings = sorted((resource, role, member.removeprefix("serviceAccount:"), conditional)
                         for resource, role, member, conditional in bindings if member.startswith("serviceAccount:"))
    write_csv("service-account-bindings.csv", ["resource", "role", "service_account", "conditional"],
              [dict(zip(["resource", "role", "service_account", "conditional"], row)) for row in sa_bindings])
    observed = collections.defaultdict(list)
    for target, data in details.items():
        for event in data.get("audit") or []:
            email = ((event.get("protoPayload") or {}).get("authenticationInfo") or {}).get("principalEmail")
            if email:
                observed[email].append((event.get("timestamp", ""), target))

    account_rows, project_rows = [], []
    infrastructure = {"cloudresourcemanager.googleapis.com/Project", "serviceusage.googleapis.com/Service",
                      "compute.googleapis.com/Route", "compute.googleapis.com/Subnetwork",
                      "logging.googleapis.com/LogSink", "logging.googleapis.com/LogBucket"}
    for project in projects:
        pid, number = project["projectId"], project["projectNumber"]
        data = details.get(pid, {})
        project_assets = [a for a in assets if a.get("project") == "projects/" + number]
        types = collections.Counter(a["assetType"] for a in project_assets if a.get("assetType") not in infrastructure)
        accounts = data.get("accounts")
        user_keys = 0
        for account in accounts or []:
            email = account["email"]
            keys = data.get("keys", {}).get(email)
            key_count = None if keys is None else sum(k.get("keyType") == "USER_MANAGED" for k in keys)
            user_keys += key_count or 0
            grants = [row for row in sa_bindings if row[2] == email]
            events = sorted(observed[email], reverse=True)
            owner = any(row[1] == "roles/owner" for row in grants)
            account_rows.append({"project_id": pid, "service_account": email, "disabled": account.get("disabled", False),
                                 "user_managed_keys": "unknown" if key_count is None else key_count,
                                 "direct_bindings_found": len(grants), "owner_grant_found": owner,
                                 "latest_sampled_audit_event": events[0][0] if events else "unknown",
                                 "audit_target": events[0][1] if events else "unknown",
                                 "review": "Review broad access and key" if owner and key_count else
                                           "Review broad access" if owner else "Review key dependency" if key_count else "Verify dependencies"})
        enabled = billing.get(pid, {}).get("billingEnabled", "unknown")
        project_rows.append({"project_id": pid, "name": project.get("name", ""), "billing_enabled": enabled,
                             "accounts": "unknown" if accounts is None else len(accounts),
                             "enabled_apis": "unknown" if data.get("services") is None else len(data["services"]),
                             "user_managed_keys_found": user_keys, "other_asset_types": "; ".join(f"{k} ({v})" for k, v in sorted(types.items())),
                             "review": "Protected connected project" if pid in args.protect_project else
                                       "Protect pending dependency review" if enabled is True or types or user_keys else "Review ownership and dependencies"})
    write_csv("service-account-review.csv", ["project_id", "service_account", "disabled", "user_managed_keys",
              "direct_bindings_found", "owner_grant_found", "latest_sampled_audit_event", "audit_target", "review"], account_rows)
    write_csv("project-review.csv", ["project_id", "name", "billing_enabled", "accounts", "enabled_apis",
              "user_managed_keys_found", "other_asset_types", "review"], project_rows)
    print(f"Review files written for {len(project_rows)} projects and {len(account_rows)} service accounts.")


if __name__ == "__main__":
    main()
