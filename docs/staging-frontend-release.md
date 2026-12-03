# Staging frontend release

The current staging build, publish, and rollback workflows are documented in
[SiteGround staging deployment](deployment/siteground-staging.md). Main pushes
can publish the React artifact to `/staging/`; production publication remains a
separate manual workflow.

The publisher builds the exact `GITHUB_SHA` once, validates the `/staging/`
base path and noindex policy, records a SHA-256 manifest, and passes a short-lived
artifact between jobs in that workflow run. It verifies the source and release
identities before upload and verifies the manifest again on the SiteGround
staging webroot. It never writes to the production root or WordPress runtime.

The server-side release implementation is
`scripts/deployment/staging-release.sh`. It enforces the staging-only target,
private release directory, incoming checksum, exclusive lock, one previous
release snapshot, and partial-publish recovery. A rollback requires the current
release ID and consumes its snapshot. GitHub retains the source/build history;
the server retains only the immediately previous staging snapshot.

The staging frontend still uses the production WordPress and WooCommerce API
origin for runtime requests, and checkout hands off to canonical production
checkout. The static release is isolated to `/staging/`; interactive commerce
state is not isolated. Do not use this preview for production order mutations.
