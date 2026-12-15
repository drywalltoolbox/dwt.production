# Google Cloud inventory

These scripts collect read-only evidence for a bulk review of projects and service accounts. They do not disable accounts, revoke keys, change IAM, enable APIs, or shut down projects.

Run from the repository root with Python and an authenticated Google Cloud CLI. Use a new output directory for each run. The quota project must be accessible to the caller and have the required APIs enabled.

```powershell
python scripts/google-cloud/inventory.py --organization=702847824428 --quota-project=drywalltoolbox --output=scripts/reports/google-cloud/2026-12-15
python scripts/google-cloud/review.py scripts/reports/google-cloud/2026-12-15 --protect-project=drywalltoolbox
python scripts/google-cloud/api-usage.py scripts/reports/google-cloud/2026-12-15 --quota-project=drywalltoolbox
python scripts/google-cloud/auth-usage.py scripts/reports/google-cloud/2026-12-15 --quota-project=drywalltoolbox
python scripts/google-cloud/credential-review.py scripts/reports/google-cloud/2026-12-15 --quota-project=drywalltoolbox --protect-project=drywalltoolbox
python scripts/google-cloud/retirement-review.py scripts/reports/google-cloud/2026-12-15 --quota-project=drywalltoolbox --protect-project=drywalltoolbox
```

The inventory includes visible projects, searchable assets and policies, organization and folder policies, project IAM, enabled services, billing status, service account and key metadata, and a bounded sample of audit logs. The optional activity query requires Policy Analyzer access. Check `errors.json` and `scope.json` for missing evidence and limits. The scripts do not retrieve private key material. Protect the output as sensitive operational metadata and keep it out of Git.

`project-review.csv`, `service-account-review.csv`, and `service-account-bindings.csv` provide a starting point for review. A missing audit event does not establish inactivity. Asset Inventory does not cover every resource or external integration. Review inherited access, cross-project grants, external systems, API credentials, billing, and owner confirmation before retirement. A protected project remains protected even when no activity is visible.

`retirement-review.csv` adds a 30-day API request summary and up to 100 administrative events per project over 365 days. The API metric covers supported requests only. The inventory itself can create API traffic. Priority labels identify projects to investigate, and never authorize shutdown. Use `--reuse-activity` to rebuild the CSV from the saved log sample without fetching logs again.

`credential-review.csv` and `user-managed-key-review.csv` combine 90-day authentication metrics with visible grants and service-account IAM policies. Metrics can be delayed or incomplete. They do not cover every use of credentials or external authorization. Check inherited access and external consumers before disabling anything.

For a confirmed redundant account, first migrate its consumers to a least-privilege identity and verify them. Disable the old account or key during a monitored observation period, retain a recovery path, and delete only after explicit approval and dependency verification. Project shutdown requires separate approval and a recovery plan. Google documents recovery limitations for shutdown projects.
