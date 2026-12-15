# Technical indexing investigation — 15 December 2026

The [remediation report](2026-12-15-remediation.md) adds subsequent SiteGround and PHP log correlation, live bootstrap verification and local fixes.

## Google’s observed index state

Local gcloud application-default credentials now have owner access to both DTB Search Console properties. The domain property was used for all 777 distinct URLs in the captured sitemap. Every inspection returned HTTP 200. This is a snapshot of Google’s stored index information, not a live fetch.

| Google coverage state | URLs |
|---|---:|
| Discovered, currently not indexed | 449 |
| URL unknown to Google | 322 |
| Submitted and indexed | 4 |
| Excluded by noindex | 1 |
| Crawled, currently not indexed | 1 |

The four indexed URLs in this inventory are the homepage, help, drywall stilts category and mud pump seal U-cup product. This count applies to the inspected sitemap inventory. It is not a domain-wide indexed count.

| Sitemap family | Total | Discovered | Unknown | Indexed | Other |
|---|---:|---:|---:|---:|---:|
| Products | 665 | 393 | 271 | 1 | 0 |
| Categories | 30 | 15 | 13 | 1 | 1 noindex |
| Schematics | 58 | 27 | 31 | 0 | 0 |
| Brands | 7 | 6 | 1 | 0 | 0 |
| Static | 17 | 8 | 6 | 2 | 1 crawled |

The sitemap API reported 778 submitted URLs, zero errors and zero warnings, last downloaded 13 December. The local capture contained 777 URLs. The one-URL difference may reflect different snapshots. Google marks the API’s indexed count deprecated, so it was excluded from the diagnosis. [Google sitemap API reference](https://developers.google.com/webmaster-tools/v1/sitemaps)

Search Console web performance for 15 November–12 December returned 248 impressions, 5 clicks, 2.02% CTR and average position 5.52. The preceding 28 days returned 9 impressions and zero clicks. These small totals do not support a stable ranking estimate. Thirty legacy product URL rows accounted for 50 impressions, and 59 of 97 page rows contained a query string. Performance rows can reflect historical URL selection.

## Confirmed implementation issues

### 1. Schematic discovery lacks crawlable links

The 14 December settled DOM capture found no incoming anchors to any of the 58 sitemap schematic details from the 777 sitemap pages. Today’s Google inspection reports 27 discovered and 31 unknown. This establishes a link gap and an indexing outcome. It does not establish Google’s reason for each exclusion.

In `frontend/src/components/schematics/ToolSelector.jsx`, selection calls `onSelectTool`. `ProductsCategorySelector.jsx` sets `to` to undefined for schematic selection, so `MediaSelectorCard` renders a button. `SchematicsPage.jsx` and `useSchematicRouteState.js` handle navigation. The sitemap independently includes the detail URLs.

Use canonical route links for public schematic cards, preserving the existing interactive behavior and accessibility. Use the authoritative schematic identity and route contract. Verify all 58 destinations from raw HTML and rendered anchors, then monitor inspection results.

### 2. Catalog pagination points to the first page for canonicalization

`DTB_StorefrontRouteRenderer::render_taxonomy` emits `noindex` for every `page` parameter and uses the base path as canonical. A live request to `/category/replacement-parts?page=2` returned 200, `noindex, follow`, and the first-page canonical. Its 25 product links were absent from the initial bounded raw link capture. Google reports 17 discovered and 8 unknown for those linked products.

This is a concrete mismatch for distinct, sequential result pages. Evaluate indexable self-canonical pagination for unfiltered category and brand pages, with stable next/previous anchors. Preserve noindex for private routes and unwanted filter combinations. Test page bounds, distinct product sets, canonical URLs and links. [Google pagination guidance](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading)

### 3. Hydrated brand links can lead to invalid aliases

The 14 December paired capture found Columbia and Platinum product pages with valid raw brand links that changed after hydration to `/products/brands/columbia-taping-tools` and `/products/brands/platinum`. Both aliases returned 404 in that capture. The canonical taxonomy routes returned 200. `ProductDetailHeader.jsx` derives the destination using `brandToSlug(brandLabel)` in `catalogUrlState.js`. Compare this mapping with the runtime taxonomy and `DTB_BrandNormalizer`.

Use the authoritative brand slug for links and validate raw HTML, hydrated hrefs and destination responses. Confirm alias handling at the hosting boundary. The observed two samples do not establish the full affected population or Google’s response.

### 4. Public entry points returned intermittent 502 to the audit client

The 15 December Python runs and a separate paced request reproduced 502 on `/products` and `/help`. Other sampled routes returned 200. Google’s stored inspection reports a successful crawl of `/products` on 14 December and indexed `/help` from 3 December. Client response differences can involve the edge, cache, timing or upstream. Googlebot failure is unverified.

Trace the recorded UTC timestamps through SiteGround CDN, nginx and PHP logs. `StorefrontRouteRenderer::render_content` calls `SitemapUrlRepository::homepage_links` for `/products`. The help route uses the public route manifest. The renderer returns 503 for its own unavailable path, so the observed 502 cannot yet be attributed to that branch. Local and live renderer and sitemap source matched after newline normalization.

## Additional evidence and limits

The prior full rendered graph joined to current inspection results shows 63 URLs with zero rendered incoming anchors, including all 58 schematic details. Another 708 URLs with rendered incoming links are discovered or unknown. Link gaps therefore cannot explain the whole population. The raw graph had 516 URLs without incoming anchors. Captures are from different dates and do not establish what Googlebot saw. The per-URL join is in `2026-12-15/gsc-link-correlation.jsonl`.

The category `/category/automatic-tapers` has a Google noindex verdict from its 3 December crawl. Its current 200 response has an indexable robots tag and a self-canonical. Recheck after Google recrawls. The `/products` verdict is crawled but not indexed with a matching Google canonical. Content usefulness, duplication and other selection signals remain hypotheses.

The sampled legacy product redirect and trailing-slash redirect returned 301 to clean product URLs. No site-wide canonical conflict was demonstrated by the inspection results. Most unindexed URLs lack a reported Google canonical. Verified Googlebot access logs and a complete Page Indexing report remain unavailable. Obtain hosting logs with verified crawler IPs and Search Console Page Indexing and Manual Actions reports.

## Remediation order

1. Restore reliable public entry-point responses and correlate 502s with hosting logs. Check cache and upstream behavior before changing PHP.
2. Add crawlable canonical schematic links and fix hydrated brand destinations. Validate links against actual route responses.
3. Correct unfiltered pagination canonicals and indexing policy after checking the route contract. Preserve bounded queries and filter exclusions.
4. Review product and category content for distinct, useful information. Prioritize high-value products with low discovery. Compare inspection states and impressions after deployment and recrawling.

## Reproducibility

The full inspection is in `2026-12-15/gsc-sitemap-inspection.json` with a streaming JSONL checkpoint and URL input list. The sitemap response and pagination check are alongside it. The local read-only tool is `scripts/seo/gsc_inspect.py`. It uses gcloud application-default credentials and does not store tokens. Google limits URL Inspection to 2,000 queries per site per day and 600 per minute. [Google API limits](https://developers.google.com/webmaster-tools/limits)

The HTTP audit’s original bounded run is in `2026-12-15-baseline/`. Its orphan warnings predate the incomplete-graph fix. The corrected run in `2026-12-15/` stopped on repeated 5xx. All 13 local fixture tests passed, including Edge. Live browser rendering and verified Googlebot traffic were not established by this run.

Production was unchanged. The new API evidence supersedes the earlier URL Inspection access limitation.
