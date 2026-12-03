# SiteGround staging frontend

The React staging preview is mounted at `https://drywalltoolbox.com/staging/`.
It has its own `dist-staging/` build output, `/staging/` asset base path, and
noindex HTTP policy. Its publisher writes only to `public_html/staging` through
`scripts/deployment/staging-release.sh`.
The production root is owned by the separate manual-only production publisher.

## Workflows

- `.github/workflows/staging-frontend-build.yml` builds and validates
  pull-request changes for `/staging/`. It does not publish.
- `.github/workflows/staging-frontend-publish.yml` automatically builds and
  publishes commits pushed to `main`, except commits that only update
  `docs/operations/scheduled-workflows/**`. It can also be manually dispatched
  from `main` by selecting `PUBLISH_STAGING`. The build and publish jobs use the
  same immutable source SHA and workflow-run artifact.
- `.github/workflows/staging-frontend-rollback.yml` is manual-only. Enter the
  exact current release ID from the staging publication summary and select
  `ROLLBACK_STAGING`; the server script refuses a rollback if that release is
  no longer current.

Production publication is not triggered by pushes. See
`siteground-production-frontend.md` for its required manual confirmation and
release boundary.

## Release behavior

The publisher verifies the `/staging/` asset paths, the HTTP noindex rule, and
the staging robots file before packaging. It keeps a SHA-256 manifest, checks
the downloaded artifact identity, rejects unsafe archive paths, and transfers
the payload to a private incoming directory outside `public_html`. The server
script validates hashes, locks the staging target, snapshots the existing
preview, publishes under that lock, and restores the snapshot after a partial
publish failure. It retains one rollback snapshot and removes only its own
incoming upload after success. `rsync --delete` makes `/staging/` a build-owned
mirror; do not store persistent or operator-edited files there.

On the first release, the prepare action may create the exact `staging`
directory beneath an existing `public_html` and the configured private release
directory beneath its existing parent. It refuses to create missing parent
directories, accept a symlinked release root, or place release state under
`public_html`.

GitHub environment `staging` must contain these existing secrets:

| Secret | Use |
| --- | --- |
| `SITEGROUND_STAGING_SSH_HOST` | SiteGround SSH host |
| `SITEGROUND_STAGING_SSH_PORT` | SSH port; defaults to 22 |
| `SITEGROUND_STAGING_SSH_USER` | Staging-scoped SSH user |
| `SITEGROUND_STAGING_SSH_PRIVATE_KEY` | Staging SSH private key |
| `SITEGROUND_STAGING_PUBLIC_DIR` | Absolute path to `public_html/staging` |
| `SITEGROUND_STAGING_RELEASE_DIR` | Private writable path outside `public_html`; its parent must already exist |

The workflow reuses the previous staging SSH transport settings, including
the unpinned host key behavior (`StrictHostKeyChecking=no`). Do not reuse the
production deploy key for staging.

## Runtime boundary

The staging build changes only the static React files under `/staging/`. The
current `frontend/.env.staging` points WordPress and Store API requests at
`https://drywalltoolbox.com`, and checkout hands off to the canonical
WooCommerce checkout. This staging frontend is therefore suitable for visual
review and read-oriented route checks; it is not an isolated commerce sandbox.
Do not use it to create orders or test other mutations against production data.
The staging `X-Robots-Tag: noindex` header asks search engines not to index the
preview; it is not access control.

The workflow verifies deployed file hashes and probes the public shell for HTML
and noindex. A recognized SiteGround CAPTCHA challenge is reported as an
unconfirmed HTTP probe while retaining the independent server-side checksum
result. These checks do not replace rendered browser QA or end-to-end commerce
testing.
