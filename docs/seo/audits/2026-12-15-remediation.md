# Indexing remediation — 15 December 2026

## Scope and evidence

The URL Inspection snapshot covers 777 sitemap URLs. Google reported 449 discovered but not indexed, 322 unknown, 4 indexed, 1 excluded by noindex and 1 crawled but not indexed. These are stored inspection results for this inventory, not a domain-wide count or a live test. See the [investigation](2026-12-15-investigation.md) and [inspection data](2026-12-15/gsc-sitemap-inspection.json).

The sitemap was submitted successfully with zero reported errors or warnings. A successful submission does not guarantee indexing. The inspected inventory includes 665 products and 58 schematics. Google had indexed one product and no schematics.

## Priorities

| Priority | Evidence and owner | Action |
|---|---|---|
| P0 | SiteGround access logs show 55 HTTP 500 responses to Googlebot user agents from IPs in Google's common crawler ranges, all on 12 December. The failures include 19 clean sitemap URLs. All 55 timestamps coincide to the UTC second with a PHP parse error in `dtb-marketing/bootstrap.php`. | Hosting and deployment own artifact integrity. Compare deployed bootstrap bytes and release history, and investigate the historical parse errors. The current local bootstrap passes PHP lint. No verified-range 500 responses appear in the supplied logs after 12 December. Timestamp correlation alone cannot prove request-level causation. |
| P1 | No incoming rendered anchors were found for the 58 sitemap schematic details in the earlier graph. `StorefrontRouteRenderer`, `SitemapUrlRepository` and schematic selector components own discovery links. | Local changes expose canonical detail links in raw /parts HTML and as React links. Verify all 58 destinations after deployment. |
| P1 | Category page 2 was served with noindex and the first-page canonical. `StorefrontRouteRenderer` and `ProductsCatalogPlatform` own the policy. | Local changes make unfiltered category pages 2–100 self-canonical and crawlable, with real pagination links. Filtered and parts selector routes retain noindex. Verify distinct results, bounds and canonical agreement in staging. |
| P1 | Two hydrated product brand links led to 404 aliases. `CatalogProductNormalizer`, `ProductDetailHeader` and the route renderer own the fix. | Local changes use the actual term slug when supplied and resolve real taxonomy slugs before aliases. Verify live brand DTOs and destinations for Columbia and Platinum. Missing term slugs no longer produce guessed links. |
| P1 | The logs contain 1,941 verified-range Googlebot 301 responses, including 1,917 trailing-slash requests to /product or /products. | Preserve working redirects. Investigate source links and historical URLs before changing routing. Check current internal links for slash-free canonical destinations and avoid redirect chains. Access logs alone cannot identify the referring owner. |
| P2 | The earlier audit client observed intermittent 502 responses on /products and /help. Google had successful stored crawls. | Correlate edge and upstream logs at the recorded UTC times. A Googlebot 502 and the responsible layer remain unconfirmed. |
| P2 | Most unindexed URLs already had rendered incoming links. The specific reasons for Google’s selection remain unknown. | Review distinct product descriptions, exact identifiers, compatibility and helpful category content for high-value products. Compare impressions and recrawl results before expanding work. |

## Crawler evidence

The six supplied SiteGround log files contain 141,074 lines. Of 4,289 Googlebot user-agent requests, 4,254 matched Google's published common-crawler IP ranges. The [aggregate](2026-12-15/verified-crawler-summary.json) records statuses, days, redirect shapes and matching sitemap URLs. The [range snapshot](2026-12-15/google-common-crawlers.json) is public and its hash is recorded in the aggregate. [Google verification guidance](https://developers.google.com/crawling/docs/crawlers-fetchers/verify-google-requests) describes IP-range verification.

The PHP log records 190 parse errors in `dtb-marketing/bootstrap.php` on 12 December and nine TypeErrors in `StorefrontRouteRenderer::brand_category_description` from a null array argument. The current renderer initializes the category labels to an array. The PHP log alone does not identify the deployment that introduced the parse error or establish the integrity of the historical artifact.

The live bootstrap was read through MCP DTB. Its SHA-256 matches the local file after line-ending and final-newline normalization. This establishes current source parity for that file. The current local PHP lint passes. A Site Health read also reported that opcode caching is disabled. Hosting can assess its performance impact separately. No link to the indexing outcomes has been established.

Clean sitemap URLs appeared in 200 responses even where URL Inspection reported unknown or discovered. This does not establish that the specific web-search URL was indexed or that the stored verdict reflects the latest request. Common ranges and user-agent matching do not uniquely identify every Google crawler product. The analysis assumes the logged address is the client address. Range membership is checked against the current published list. The six inputs were checked for overlapping identical log lines. Raw logs can contain private request data and should remain outside version control.

## Search Console and rollout

No production settings or Search Console configuration were changed. Existing sitemap submission and ownership are working. There is no supported setting that forces Google to index these URLs.

1. The deployment and representative live checks are recorded below. Continue checking 200/404 bounds and canonical and robots behavior across the inventory.
2. Check Search Console’s live URL test on representative URLs after deployment. Request indexing for a small set of important repaired pages where appropriate. Keep the existing sitemap submitted and resubmit if its URL changes.
3. Review Page Indexing and Performance weekly. Track counts by URL family, crawl errors, impressions and clicks. Reinspect a bounded sample of previously unknown and discovered URLs after Google recrawls.
4. Obtain the full Page Indexing and Manual Actions reports and hosting/PHP error logs. Investigate remaining exclusions using their actual evidence.

## Validation

PHP syntax checks and 11 pagination policy cases passed. Six frontend identity and schematic route tests passed, as did targeted ESLint. An isolated staging-mode webpack build passed with an entrypoint-size warning. The Python fixture suite passed 13 tests with its optional browser test skipped in this run. A separate earlier browser run passed with Edge. Subsequent live verification is recorded below.

## Production deployment verification

Commit `756fff74834f0460d4a61adb5c798808568c5cc6` was published by the
[production frontend workflow](https://github.com/drywalltoolbox/dwt.production/actions/runs/49501516695).
The workflow completed its artifact verification, publish, and deployed-hash
checks. The three changed WordPress files were subsequently uploaded through
MCP DTB with expected live SHA-256 guards. Each file was read back byte-for-byte.

| MU-plugin file | Deployed SHA-256 | MCP backup |
|---|---|---|
| `dtb-catalog-platform/Services/CatalogProductNormalizer.php` | `0d35268b312908416d798342c724bd7d68c8b18e6102e922c41aad5f988d3c3f` | `20261215-085544-1uH2v74C` |
| `dtb-platform/Seo/SitemapUrlRepository.php` | `a320e4ce5cc85c0dec4c44959d118918d31dbd20399d378400250f287d23d6dd` | `20261215-085557-E2HDfaUY` |
| `dtb-platform/Seo/StorefrontRouteRenderer.php` | `4089aa7ea9a2afa774a94a25f3bb8ef929fa2af719914acf8cf4c3f6f75c534b` | `20261215-085609-ZuaNUMXX` |

The normalizer preserves the pre-existing live MPN fallback. Public GETs
returned 200 for `/parts`, the replacement-parts second page, both sampled
brand pages, and `/sitemap.xml`. The raw Parts page contained 58 schematic
links. The category second page had an indexable robots tag and its own
canonical. Edge browser checks found correct hydrated Columbia and Platinum
brand links and the second-page canonical, with no page errors in those
samples. The available MCP debug log was stale, so it cannot establish the
absence of new PHP errors. Google recrawl and indexing improvements remain
unverified.

The historical bootstrap already matched live source and passed local lint.
The new syntax workflow is a local CI safeguard and is not part of commit
`756fff7`. Raw logs, audit reports, and local scripts are repository artifacts
and were not uploaded to the public webroot.

## Reproduce log analysis

Use non-overlapping combined-format access logs and a fresh output filename. Download the public Google range list from the verification guidance before running.

```powershell
python scripts/seo/gsc_crawler_logs.py --ranges common-crawlers.json --inspection docs/seo/audits/2026-12-15/gsc-sitemap-inspection.json --logs access.log --php-errors php_error_log.txt --out crawler-summary-new.json
```
