# SiteGround production frontend release

The production React storefront is mounted at the canonical domain root. Its
build publishes into `/home/customer/www/drywalltoolbox.com/public_html`, where
WordPress core remains in `/wp`. Do not deploy the `dist-staging/` artifact to
the root: its asset URLs use `/staging/`.

## Release workflow

`.github/workflows/production-frontend-publish.yml` is manual-only. It has no
`push` trigger. Dispatch it from `main` and select `PUBLISH_PRODUCTION` in the
required confirmation input. The job rejects every other ref or confirmation.
It builds with `npm run build:production`, validates root asset paths and the
production `.htaccess`, packages a checksum manifest, reads production SSH
configuration from the GitHub environment, stages the artifact outside the
webroot, and publishes the storefront shell last. The `siteground-production`
environment currently has no GitHub protection rules; configure required
reviewers there if a second human approval is wanted in addition to the
manual dispatch and typed choice. The release script updates only the
allowlisted storefront files. It never mirrors or deletes the whole
`public_html` tree, and preserves `/wp`, `/staging`, `/brands`, `/logos`,
`/assets/email`, `.well-known`, uploads, and other unrelated site content.
Within `/brands`, the release manages only validated nested
`schematic_data*.json` files (excluding the schema and authoring template).
Those source datasets are included in rollback snapshots; brand logos and all
other existing `/brands` files remain outside the release boundary.

Before manual production publication, keep
`SITEGROUND_PRODUCTION_UPDRAFT_BACKUP_VERIFIED=true` set only after the owner
confirms the Updraft full-site backup exists. A push to `main` does not start
this workflow; the separate staging publisher may update `/staging/`.

`.github/workflows/production-frontend-build.yml` runs the same production
build and root-path checks on pull requests that touch frontend or routing
files. It never publishes.

## Required GitHub environment settings

The public React shell is served from `public_html` and does not pass through
WordPress's `wp_head()` hook. Keep the Search Console verification meta tag in
`frontend/index.html`; Google periodically checks that it remains present.

Environment `siteground-production` needs these secrets:

- `SITEGROUND_SSH_HOST`
- `SITEGROUND_SSH_USER`
- `SITEGROUND_SSH_PORT`
- `SITEGROUND_PRODUCTION_SSH_PRIVATE_KEY`
- `SITEGROUND_PRODUCTION_SSH_KEY_PASSPHRASE`

The public key file is not a GitHub secret; it is the matching key authorized
by SiteGround.

It also needs these variables:

- `SITEGROUND_PRODUCTION_PUBLIC_HTML_ROOT`: absolute path ending in `/public_html`
- `SITEGROUND_PRODUCTION_FRONTEND_RELEASE_ROOT`: absolute, writable path outside `public_html`
- `SITEGROUND_PRODUCTION_SSH_KEY_FINGERPRINT`: SHA256 fingerprint of the authorized production deploy key
- `SITEGROUND_PRODUCTION_UPDRAFT_BACKUP_VERIFIED`: `true` after confirming the full-site backup exists

Use the dedicated `dtb-github-production` key whose SiteGround account can
write the storefront allowlist in `public_html` and the private release
directory. Its encrypted private key and passphrase belong in the two
production environment secrets above. The workflow decrypts only a temporary
runner copy and removes it after the job. Like the retired staging publisher,
production SSH uses `StrictHostKeyChecking=no` with `/dev/null` as its
known-hosts file; it does not pin the SiteGround server host key. Do not reuse
the WordPress Git deployment key or a staging-only account.

## Deployment and rollback boundaries

The deployment script snapshots the existing frontend-owned files outside the
webroot, verifies the release checksums, writes static assets first, and swaps
the public route manifest and `index.html` before activating `.htaccess` as the
routing cutover. The manifest contains only static-route editorial content;
WordPress reads it for initial HTML while WooCommerce remains catalog truth.
It keeps one rollback snapshot, representing the immediately previous
production release, after successful publication. Older valid incoming
release directories left by interrupted uploads are removed only after a
successful publish while the deployment workflow is serialized. The GitHub
artifact is retained for one day; it is transferred and consumed within the
same workflow run. The separate
rollback workflow requires `ROLLBACK_PRODUCTION` and the current source SHA.

These workflow snapshots cover the managed frontend surface. The Updraft
full-site backup is the recovery point for the full WordPress installation,
database, and the rest of the site. SiteGround `public_html` is not a disposable
frontend directory; never use `rsync --delete` against it.

After deployment the workflow verifies the root document, emitted asset URLs,
WordPress REST, native checkout, and remote file checksums. Browser-level
payment acceptance remains a separate WooPayments production-readiness check.
After those checks pass, it runs `wp --path="$PUBLIC_HTML_ROOT/wp" sg purge`
over the same production SSH connection. SiteGround documents this
command as purging the site's Dynamic, File-based, and Object caches. A purge
failure fails the publish job and appears separately in its deployment
summary, so the already-published release is visible while cache invalidation
still requires attention. This relies on SiteGround's Speed Optimizer WP-CLI
command being available for the production WordPress installation.

GitHub Actions run logs follow the repository or organization Actions
retention setting; workflow YAML cannot set a separate log-retention period.
Choose the shortest retention that still meets operational and audit needs in
GitHub repository Settings → Actions → General. Artifact retention is set on
each upload step and is independent of run-log retention.
