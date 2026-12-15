# P1 and P2 indexing follow-up

## Findings

The supplied logs contain 1,941 verified Googlebot 301 responses. Of these,
33 requests for explicit legacy `/product/` aliases took an additional hop
through `/products/` before reaching the canonical product. Three sampled
production chains confirmed 301 → 301 → 200. The local Apache rules now match
both legacy bases before the generic redirect. The two tracked copies of
`.htaccess` match. Their production publication has not been verified.
MCP DTB's managed PHP file interface does not deploy Apache rules.

The live catalog review covered 677 published products. All had nonempty
short and full descriptions. After removing exact names and SKUs and
normalizing numeric tokens, 44 products scored at least 0.90 in a five-word
shingle comparison. Of these, 24 were discovered and 20 were unknown in the
stored inspection data. The score is a review heuristic and cannot establish
Google's reason for selecting a URL. Review each flagged page for meaningful
differences, manufacturer evidence and overlapping intent before editing.
The [review register](2026-12-15/content-review/review.csv) and its
[summary](2026-12-15/content-review/summary.json) preserve the results.

Search performance for November 15 through December 12 showed 6 clicks and
265 impressions across the returned data. Legacy product URL variants appear
in historical performance rows. Those rows do not establish current link
sources or current indexing status.

## PHP deployment

The catalog specification policy projects existing public specification rows
into the server-rendered product page. It excludes internal identity fields,
escapes output and bounds the number of rows. The public product bootstrap
must load the policy on its reduced execution path.

MCP DTB backed up and atomically replaced each file with an expected SHA-256
guard. Each replacement was read back and compared with the submitted text.

| Managed MU-plugin path | SHA-256 | Backup |
|---|---|---|
| `dtb-catalog-platform/Domain/CatalogSpecificationPolicy.php` | `8b993fcbfcb36baf04c7a36e8e4fee04065959013c14fcd3458e07676e0d6d5d` | `20261215-091445-HxYlhHMm` |
| `dtb-platform/Seo/StorefrontRouteRenderer.php` | `92a717b06a39819b506107069bce22eadf87407c70b79cad92f3eeda4a796b54` | `20261215-091456-pOkNrD0a` |
| `dtb-catalog-platform/bootstrap.php` | `a9d10e3f4b5dc24ade2770c0ac465070b53a01fad909d3af5cb901b986a9ae0c` | `20261215-091950-RMwiB3ok` |

After purging the Columbia page cache, public GETs for Columbia Automatic
Taper, LEVEL5 Compound Tube and Platinum Flat Finishing Box returned 200 with
their own canonicals and specification rows in the initial HTML. No catalog
records or Search Console settings were changed.

Local PHP lint and specification cases passed. The Python fixture suite
passed with the optional browser case skipped. A public bootstrap regression
test checks the dependency order. Google recrawl, indexing gains and traffic
improvement remain unverified.
