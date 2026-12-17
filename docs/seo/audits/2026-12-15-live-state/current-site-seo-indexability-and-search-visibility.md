# Current Site Indexability and Search Visibility

**Site:** drywalltoolbox.com  
**Assessment date:** December 15, 2026  
**Search Console finalized data through:** December 12, 2026  
**Latest SiteGuru crawl completion:** December 15, 2026 at 15:44:34 as returned by SiteGuru. The response did not identify a timezone.

## Executive summary

The site is reachable by Google for some important pages and is receiving a small amount of organic search traffic. Google’s indexed-version checks returned `PASS` for the homepage, `/help`, and the Columbia product-brand landing page. It also reports that `/products` was crawled successfully on December 15, but is currently not indexed.

The latest SiteGuru crawl checked 783 pages. It reports 778 indexable pages and five pages with `noindex` response headers. Its Google coverage column shows 6 submitted and indexed, 1 crawled but not indexed, 146 discovered but not indexed, 541 unknown to Google, and 89 without a coverage value. These are SiteGuru’s URL-level crawl records. They are not a full Google index count.

The most consequential current findings are:

1. **The Platinum 8-inch Corner Applicator has a delivery or crawl discrepancy.** WooCommerce currently returns it as published, catalog-visible, purchasable, and in stock. SiteGuru reports `no_response`, and Google says the URL is discovered but not indexed without a recorded fetch. This does not establish that customers receive an error. The independent HTTP probe encountered a SiteGround challenge before reaching the storefront.
2. **The `/parts/brands/{slug}` policy is unresolved.** SiteGuru currently observes `noindex` headers on four such URLs. The route renderer and React SEO code allow clean brand routes to be indexable, while the sitemap repository and SEO documentation describe them as noindex selector routes excluded from the sitemap. Google has no recorded index status for the four paths. The intended route policy and deployed behavior need to agree.
3. **Google has not indexed many URLs in the SiteGuru crawl.** The `/products` hub is crawled but not indexed. `/parts` and many catalog, schematic, and product URLs are discovered but not indexed or remain unknown. URL Inspection returned `PASS` for only 3 of 19 selected page URLs. The selection includes both priority landing pages and ordinary catalog content.
4. **Crawl paths and performance still need work.** SiteGuru reports 454 pages without internal links, 34 slow pages, 51 title warnings, 7 description warnings, two internal redirects, and one page with no response. It reports zero broken internal links and zero structured-data issues.
5. **Search traffic remains small, and the reporting sources disagree on totals.** The direct Search Console domain-property aggregate reports 6 clicks and 219 impressions for November 15–December 12. Site Kit reports 5 and 248 for those same dates. SiteGuru reports 5 clicks and 203 impressions for November 13–December 12. Keep these source-specific figures visible rather than combining them.

## Current status

| Area | Current evidence | Status |
|---|---|---|
| SiteGuru crawl | 783 pages checked. Last completed December 15, 2026 at 15:44:34, timezone unspecified. | A current crawl exists. |
| SiteGuru indexability | 778 indexable. Five returned with `noindex` HTTP headers. | Four parts-brand routes have a policy discrepancy. `/repairs/start` is intended to remain excluded. |
| SiteGuru Google coverage | 6 indexed, 1 crawled but not indexed, 146 discovered but not indexed, 541 unknown, 89 blank. | Most URLs do not have an indexed result in this crawl’s coverage column. |
| Search Console selected URL inspections | 21 URLs checked. 3 `PASS`, 18 `NEUTRAL`. The two non-page URLs were `robots.txt` and `sitemap.xml`. | Among 19 page URLs, 3 were submitted and indexed, 6 discovered but not indexed, 1 crawled but not indexed, and 9 unknown. Four noindex selector routes and the repair intake are included in these results. |
| Google sitemap record | One sitemap index. 778 submitted, 0 indexed, no errors or warnings. Last downloaded December 15 at 13:44:24 UTC. | Conflicts with per-URL `PASS` results and observed Search Console traffic. Verify the indexed count in the Search Console Sitemaps UI. |
| SiteGuru sitemap crawl | Five sitemap entries listed as valid. It reports no missing, redirected, or error URLs in the sitemap. Its listed child counts total 775. | The current count and sitemap inventory do not reconcile with Google’s 778 submitted URLs. |
| SiteGuru orphan report | 454 pages without internal links. | High priority for crawl discovery and URL-level review. |
| SiteGuru speed report | 34 pages marked slow. | Current crawl supplies PageSpeed scores, not current field Core Web Vitals. |
| Google organic performance | Low single-digit clicks in a recent 28 to 30 day window, depending on property and reporting source. | Search visibility exists but is too small for stable trend claims. |
| Public HTTP probe | 18 requests returned HTTP 202 with `X-Robots-Tag: noindex` and a SiteGround captcha interstitial. | The origin storefront status, headers, titles, and canonicals could not be verified from this probe. |

## Google Search Console performance

The local read-only Search Console toolkit queried finalized Web search data through December 12. It checked both the domain property and the HTTPS URL-prefix property. The main 28-day window was November 15–December 12, compared with October 18–November 14.

| Source and scope | Period | Clicks | Impressions | CTR | Average position |
|---|---|---:|---:|---:|---:|
| Search Console API, `sc-domain:drywalltoolbox.com`, site total | Nov 15–Dec 12 | 6 | 219 | 2.74% | 6.6 |
| Search Console API, HTTPS URL-prefix property, site total | Nov 15–Dec 12 | 5 | 203 | 2.46% | 6.2 |
| Site Kit Search Console connection, domain property | Nov 15–Dec 12 | 5 | 248 | 2.02% | 5.5 |
| SiteGuru cached performance report | Nov 13–Dec 12 | 5 | 203 | 2.46% | Not included in the overview response |

The domain property includes protocol and hostname variants. Its page report contains impressions for both `https://drywalltoolbox.com/` and `https://www.drywalltoolbox.com/`, and one result on an `http://` URL. This accounts for some of the difference between the domain and HTTPS-prefix totals. Site Kit’s impression total still differs from the direct Search Console API result for the same dates.

Search Console API rows grouped by page report 6 clicks and 265 impressions across 99 rows. Rows grouped by query report 1 click and 90 impressions across 48 rows. Grouped rows can omit or redistribute data because Google applies query privacy and reporting limits. They should not be treated as a replacement for the ungrouped site total.

The direct domain-property comparison was 0 clicks and 6 impressions in the prior 28-day window, compared with 6 clicks and 219 impressions in the current one. The percentage increase is not a stable growth rate because the prior-period baseline was near zero. Search Console query rows show one click for “1/8 e clip.” The highest-impression visible queries include “drywall bazooka” with 9 impressions, “drywalltoolbox.com” with 6, “level 5 drywall tools” with 5, and “drywall toolbox” with 4. These are small counts.

SiteGuru’s last 7 complete days, December 6–12, report 3 clicks and 153 impressions, compared with 2 clicks and 35 impressions in the previous seven days. CTR moved from 5.71% to 1.96% as impressions rose. The sample remains small. SiteGuru attributes 2 of its last-30-day clicks and 103 impressions to AI Overviews. Its last-7-day AI Overview block reports 1 click and 78 impressions.

SiteGuru Analytics reports 4 sessions and 4 users for the last 30 days. The last seven days contain 2 sessions and 2 users. These analytics volumes are too small to support a conversion-rate conclusion.

## URL Inspection findings

The read-only local Search Console toolkit checked 21 URLs. Google’s URL Inspection API reports the indexed version. It does not run a live test or request indexing.

| URL or route group | Google’s stored result | Interpretation |
|---|---|---|
| `/` | Submitted and indexed. Successful fetch, indexing allowed, canonical is self. Last crawl December 5. | Indexed. |
| `/help` | Submitted and indexed. Successful fetch, indexing allowed, canonical is self. Last crawl December 3. | Indexed. |
| `/products/brands/columbia-tools` | Submitted and indexed. Successful fetch, indexing allowed, canonical is self. Last crawl December 15 at 13:50:16 UTC. Rich results verdict `PASS`. | Indexed product-brand landing page. |
| `/products` | Crawled but currently not indexed. Fetch successful, indexing allowed, Google canonical is self. Last crawl December 15 at 13:45:13 UTC. | Review distinct hub content, link depth, and the product discovery paths. |
| `/parts` | Discovered but currently not indexed. No indexed fetch details are present. | Google has a discovery signal without a recorded fetch. |
| `/products/brands/platinum-drywall-tools` | Discovered but currently not indexed. | Indexable route by current catalog routing. No successful Google fetch is recorded. |
| `/products/brands/usg-sheetrock-tools` | Discovered but currently not indexed. | Indexable route by current catalog routing. No successful Google fetch is recorded. |
| `/products/brands/tapetech` | URL unknown to Google. | No stored indexing record is available. |
| `/products/brands` | URL unknown to Google. | The brand directory needs a crawlable discovery path and a live rendering check. |
| Platinum 8-inch Corner Applicator | Discovered but currently not indexed. No fetch or canonical details are available. | WooCommerce product exists and is visible. SiteGuru reports no response, so the storefront route needs verification. |
| `/parts/schematics/tape-tech/81xxtt` | Discovered but currently not indexed. | Google has not recorded indexing for the family route. |
| `/parts/schematics/tape-tech/81xxtt/8134tt` | URL unknown to Google. | This variant is expected to canonicalize to the family route in current source policy. |
| `/category/replacement-parts` | Discovered but currently not indexed. | Discovery is present, but Google has no recorded successful fetch. |
| `/catalogues/` | URL unknown to Google. | Check public route links and sitemap placement. |
| Four `/parts/brands/{slug}` routes | URL unknown to Google. | The current route’s noindex policy conflicts across implementation and sitemap sources. See the policy section below. |
| `/repairs/start` | Discovered but currently not indexed. | This is an intake path marked noindex in current backend policy. It should remain outside indexable page targets. |

The remaining two checks were `robots.txt` and `sitemap.xml`. Google reports them as unknown URLs in URL Inspection, which is not a sitemap-fetch or robots evaluation. The separate Sitemaps API record confirms Google downloaded the sitemap index successfully.

## Crawlability and sitemap coverage

### Sitemaps

Search Console’s Sitemaps API returned one submitted sitemap, `https://drywalltoolbox.com/sitemap.xml`. Google marked it not pending, with zero warnings and zero errors. The latest download time is December 15 at 13:44:24 UTC. The returned `contents` record shows 778 submitted and 0 indexed.

The `indexed: 0` value belongs to this sitemap submission record. It is not the Search Console property’s total indexed page count. It conflicts with URL Inspection results that explicitly mark the homepage, `/help`, and Columbia’s product-brand page as indexed, and with the existence of organic clicks. Treat the sitemap indexed count as an unresolved data inconsistency until it is checked in the Search Console Sitemaps UI.

SiteGuru lists these child sitemap counts:

| Sitemap file | URLs reported by SiteGuru |
|---|---:|
| `static-1.xml` | 18 |
| `products-1.xml` | 669 |
| `product-categories-1.xml` | 30 |
| `schematics-1.xml` | 58 |
| **Listed child total** | **775** |

SiteGuru also lists the root sitemap index with zero pages. Its current crawl report does not list a brand child sitemap. The active `SitemapService.php` and `SitemapUrlRepository.php` can emit `/sitemaps/brands-{page}.xml` when the brand taxonomy is registered. A December 15 WooCommerce taxonomy read returned seven non-empty product-brand terms. SiteGuru’s sitemap inventory and the submitted count of 778 therefore need a direct sitemap-child reconciliation. SiteGuru reports zero sitemap URLs missing from its crawl, zero redirected URLs, and zero error URLs.

The available secondary web scraper returned an XML index that included a `brands-1.xml` child, but its response metadata said it did not request the network. The direct HTTP probe reached the SiteGround captcha interstitial. That secondary response is recorded as an unverified representation, not as current origin evidence.

### Internal links and redirects

SiteGuru reports 454 pages without inbound internal links out of 783 checked pages. The report includes a complete affected-URL list in the evidence JSON. This remains a crawl-discovery priority even though the December 15 repository review records a deployed server-rendered `/products` directory and pagination links. The current SiteGuru crawl has not shown the orphan count resolved.

SiteGuru found two internal redirecting links on `/catalogues/`:

- `/catalogues/tapetech` redirects to `/catalogues/tapetech/`
- `/catalogues/columbia` redirects to `/catalogues/columbia/`

The current crawl found zero broken internal links. The sitemap report found no sitemap URLs that redirect or return an error.

## Route policy that needs reconciliation

The four affected paths are:

- `/parts/brands/columbia-taping-tools`
- `/parts/brands/platinum`
- `/parts/brands/tapetech`
- `/parts/brands/usg-sheetrock-tools`

The current SiteGuru crawl reports `noindex HTTP header` for each. The active implementation sources disagree about the intended outcome:

- `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php` sets `indexable_parts_brand` for a clean `/parts/brands/{slug}` path when its brand taxonomy resolves, then uses that value in its pagination and noindex policy.
- `frontend/src/pages/ProductsCatalogPlatform.jsx` treats a clean parts-brand selector route as indexable in its `SEOHead` policy. Filtered and search URLs remain excluded.
- `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapUrlRepository.php` returns zero parts-brand sitemap pages and describes the routes as noindex selector surfaces.
- `docs/seo/sitemaps.md` also documents `/parts/brands/{slug}` as a noindex surface excluded from the sitemap.

The latest SiteGuru response reflects production’s noindex header. Google currently has no stored index status for these four routes. The earlier December 15 review recorded a backend/frontend correction and a successful Columbia live test, but the refreshed SiteGuru result does not confirm the noindex header changed. Resolve the intended route policy across the renderer, React, sitemap generation, and SEO contract, then verify the deployed response and sitemap.

This route question is separate from `/products/brands/{slug}` product-brand landing pages. A current Google inspection passes for Columbia’s `/products/brands/columbia-tools` landing page. Platinum and USG were discovered but are not indexed yet. TapeTech remains unknown to Google.

## Canonicals, metadata, and page quality

SiteGuru reports four canonical differences for TapeTech 81XXTT variants. Each points to the family URL `/parts/schematics/tape-tech/81xxtt`. The December 15 repository review records this as the intended shared-diagram policy. Preserve it unless the schematic family model changes.

The refreshed SiteGuru crawl reports 51 title warnings and 7 meta-description warnings. It marks 34 pages slow. Its structured-data report has zero issues. Review affected URLs from the evidence JSON and rendered page content before editing catalog copy. Preserve SKU, MPN, brand, and compatibility identity.

The older PageSpeed CSV in the SiteGuru export folder measured 49 URLs. All 49 had LCP above 2,500 ms, and 14 had CLS above 0.1. Those measurements are the earlier CSV sample and should not be presented as current field Core Web Vitals. The current SiteGuru report supplies the 34 slow-page count and PageSpeed scores, but no current field LCP or CLS series.

## Product route follow-up

The current WooCommerce read for product ID 37029 returned:

| Field | Current value |
|---|---|
| Product | Platinum 8-inch Corner Applicator |
| SKU | PT-CA8 |
| Status | Published |
| Catalog visibility | Visible |
| Purchase state | Purchasable and in stock |
| Canonical override | Blank |
| DTB noindex override | Blank |

The product record confirms WooCommerce state. It does not confirm that the public URL currently returns a successful storefront page. SiteGuru’s `no_response` finding and Google’s `Discovered - currently not indexed` status make the URL a priority for an authorized origin fetch and a Google live test.

## Prioritized work

| Priority | Work | Verification target |
|---|---|---|
| P1 | Reconcile `/parts/brands/{slug}` policy across PHP route rendering, React SEO, sitemap generation, and `docs/seo/sitemaps.md`. | Public live test shows the intended header, robots meta, canonical, useful page content, and matching sitemap treatment. |
| P1 | Verify the Platinum product route from an origin-capable environment and run Google’s live URL test. | Successful page response, expected canonical and indexing directives, and useful server-rendered content. Preserve current WooCommerce product identity. |
| P1 | Review `/products` after its successful Google fetch and `Crawled - currently not indexed` result. | Google’s stored coverage changes after the hub’s distinct content and internal catalog links are confirmed. |
| P1 | Reconcile the submitted sitemap’s 778 submitted / 0 indexed result with the SiteGuru child count of 775 and current brand sitemap implementation. | Search Console Sitemaps UI, the current XML index, every child map, and URL Inspection counts agree or have a documented explanation. |
| P1 | Review the 454 orphan URLs and confirm the deployed `/products` crawl graph. | New crawler evidence shows priority products, categories, schematics, and intended brand landing pages reachable through internal links. |
| P2 | Correct the two catalogue links that redirect and identify the one SiteGuru `no_response` URL. | Links point directly to final URLs and a fresh crawl records an observed response for the affected page. |
| P2 | Prioritize the 34 slow pages, starting with high-traffic page templates. | Current deployed tests and field Core Web Vitals are captured with dates and test method. |
| P2 | Review title and description warnings using the affected URL lists. | Each content change is evaluated against the rendered title/description and protected catalog identity. |
| P3 | Extend search and analytics monitoring beyond low-volume daily counts. | Consistent property, date range, reporting source, and comparison period are used for trend decisions. |

## Evidence pack

This dated folder contains the current report and the supporting records gathered on December 15:

- [`siteguru-crawl-evidence.json`](siteguru-crawl-evidence.json) contains all 783 SiteGuru indexation rows and the complete current issue lists for orphan pages, speed, canonicals, errors, redirects, titles, descriptions, broken links, structured data, and sitemaps.
- [`siteguru-performance.json`](siteguru-performance.json) contains the SiteGuru 7-day and 30-day Search Console and Analytics snapshots.
- [`gsc/site-total-performance.json`](gsc/site-total-performance.json) contains final-state Google API totals for the domain and HTTPS-prefix properties and their comparison periods.
- [`gsc/page-performance/`](gsc/page-performance/) contains page-level CSVs and summary JSON from the Google Search Console API.
- [`gsc/query-performance/`](gsc/query-performance/) contains query-level CSVs and summary JSON from the Google Search Console API.
- [`gsc/url-inspection-expanded/url-inspection.csv`](gsc/url-inspection-expanded/url-inspection.csv) contains 21 indexed-version URL inspections, including four indexable product-brand landing routes.
- [`gsc/sitemaps.json`](gsc/sitemaps.json) contains the raw Google sitemap submission response.
- [`platinum-product-status.json`](platinum-product-status.json) contains a minimized WooCommerce read for the Platinum product. Internal provider IDs and cost metadata were omitted.
- [`public-http-check.csv`](public-http-check.csv) and [`public-fetch-notes.md`](public-fetch-notes.md) record the SiteGround challenge observed by the external HTTP probe.
- [`gsc/priority-urls-expanded.txt`](gsc/priority-urls-expanded.txt) lists the exact URLs used for the 21 inspections.

## Verification limits

- The URL Inspection API returns Google’s stored indexed version. A neutral result with no fetch fields is not a live failure test.
- A successful inspection `PASS` establishes current indexed eligibility for that URL and the reported fetch state. It does not guarantee that a URL will remain indexed.
- The independent public HTTP probe received the SiteGround captcha page on all 18 requested URLs. Its `noindex` header is the challenge response and says nothing about the origin’s route directives.
- The SiteGuru crawl is the latest available technical crawl, while its exact timestamp timezone is unspecified.
- Search Console’s latest finalized date in the collected reports is December 12, three days before this assessment date.
- Search Console and SiteGuru return different impression totals. The report keeps the figures by source, property, grouping, and date window.
- The supplied evidence does not establish field Core Web Vitals, current Google live-test results for the Platinum route or the other product-brand pages, or a complete live rendering comparison between server HTML and hydrated React.

## Related reports and source contracts

- Previous SiteGuru export consolidation: [`../siteguru/siteguru-seo-audit-performance-overview-2026-12-15.md`](../siteguru/siteguru-seo-audit-performance-overview-2026-12-15.md)
- Existing SiteGuru review with the current route-policy correction: [`../2026-12-15-siteguru-review.md`](../2026-12-15-siteguru-review.md)
- Sitemap contract: [`../../sitemaps.md`](../../sitemaps.md)
- Previous brand pagination review: [`../2026-12-15-brand-pagination-local-implementation.md`](../2026-12-15-brand-pagination-local-implementation.md)
- Previous production brand-route correction record: [`../2026-12-15-live-brand-503-fix.md`](../2026-12-15-live-brand-503-fix.md)
