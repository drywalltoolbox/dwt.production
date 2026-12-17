# Website SEO Audit and Performance Overview

**Site:** drywalltoolbox.com  
**Source snapshot:** December 15, 2026  
**Search performance period:** November 12–December 11, 2026  
**Prepared from:** SiteGuru audit and performance exports, supporting CSVs, and the repository’s December 15 SiteGuru review

## Executive overview

SiteGuru assigned the site a **92% health score** in its December 15 audit. The score is a useful high-level indicator within SiteGuru’s own checks. It does not establish Google index coverage, organic visibility, or field performance by itself.

The exports point to three material areas for attention:

1. **Discoverability and internal linking.** SiteGuru flagged 454 pages without internal links. The December 15 implementation review records a server-rendered `/products` catalog with product links and adjacent pagination deployed and read back. The full deployed crawl graph and frontend publication were still unverified in that review.
2. **Page experience.** All 49 URLs in the PageSpeed CSV had LCP values above 2.5 seconds. Fourteen had CLS above 0.1. Category pages were prominent in the largest layout-shift readings. These are SiteGuru’s sampled measurements, not field Core Web Vitals.
3. **Indexation eligibility and canonical policy.** The audit reported five URLs blocked by headers, including four `/parts/brands/{slug}` routes and `/repairs/start`. The clean parts-brand routes have conflicting contracts. Current route renderer and React code treat them as indexable, while the sitemap repository and SEO documentation call them noindex selector routes. SiteGuru still sees noindex headers, so production status has not been reconciled. `/repairs/start` remains an intended exclusion.

The performance report shows **4 Google clicks and 178 impressions** for its 30-day window, alongside 4 sessions and 4 users in its traffic panel. These are small volumes. The report does not establish a sustained trend, and its percentage-change labels should be read cautiously at this scale.

## At a glance

| Area | Export evidence | Interpretation |
|---|---|---|
| SiteGuru health score | 92% | Strong score within this audit’s checks, with open crawl, internal-link, and speed tasks remaining. |
| Audited URL indexation | 781 URLs: 772 indexable, 5 blocked by headers, 4 canonicalized | Four parts-brand route exclusions conflict with active renderer/React policy. The repair-intake exclusion is expected. |
| Google status in indexation CSV | 540 unknown, 146 discovered but not indexed, 6 submitted and indexed, 1 crawled but not indexed, 88 blank | This is a mixed crawl/status export, not a complete or current Google index census. |
| Canonical export | 784 URLs; 1 blank canonical; no multiple-canonical flags | The blank is the Platinum 8-inch Corner Applicator URL. The four TapeTech variant URLs are canonicalized to the family URL in the audit. |
| PageSpeed sample | 49 URLs; median score 87; median LCP 3,096 ms; median CLS 0.06856 | All sampled LCP readings exceed 2,500 ms. Fourteen sampled CLS readings exceed 0.1. |
| Search performance | 4 clicks; 178 impressions; 12 Nov–11 Dec 2026 | Low absolute volume limits conclusions about trend or business impact. |
| Traffic panel | 4 sessions; 4 users; 100% engagement; all 4 sessions classified as Direct | Tiny sample. SiteGuru reports no Search Topics configured. |

## Scope and source inventory

The audit folder contains five primary exports:

| File | Contents used in this report |
|---|---|
| [`report_39498_1797350204.pdf`](report_39498_1797350204.pdf) | Site audit report dated December 15, 2026, including health score, task list, crawl/indexation, sitemap, canonical and internal-link findings. |
| [`report_39500_1797350191.pdf`](report_39500_1797350191.pdf) | Search performance report for November 12–December 11, 2026, compared with October 13–November 11, 2026. |
| [`Noindex nofollow report for drywalltoolbox.com.csv`](Noindex%20nofollow%20report%20for%20drywalltoolbox.com.csv) | 781 URLs with indexability result, Google status, and last-crawled fields. |
| [`Canonical report for drywalltoolbox.com.csv`](Canonical%20report%20for%20drywalltoolbox.com.csv) | 784 URLs with declared and Google canonical fields. |
| [`Pagespeed report for drywalltoolbox.com.csv`](Pagespeed%20report%20for%20drywalltoolbox.com.csv) | 49 sampled URLs with SiteGuru score, LCP, and CLS values. |

The repository’s [`2026-12-15-siteguru-review.md`](../2026-12-15-siteguru-review.md) records additional live catalog, Search Console, deployment, and verification context. Those later checks are called out separately below so the SiteGuru snapshot is not confused with subsequent evidence.

## Technical SEO findings

### Crawlability and indexation

The indexation CSV has 781 rows. SiteGuru classifies them as follows:

| Indexation result | URLs | Notes |
|---|---:|---|
| Indexable | 772 | Includes pages whose Google status is unknown or not yet indexed. “Indexable” does not mean indexed. |
| Blocked by headers | 5 | Four parts-brand routes with unresolved route/sitemap policy and `/repairs/start`. |
| Canonicalized | 4 | TapeTech 81XXTT variant URLs point to the family page. |

Google-status values across all 781 rows are **540 URL unknown to Google**, **146 discovered but currently not indexed**, **6 submitted and indexed**, **1 crawled but currently not indexed**, and **88 blank**. Most rows have no recorded last-crawled time. Treat these as the exported report’s observations, not a live or exhaustive Search Console index report.

The four affected parts-brand URLs are:

- `/parts/brands/columbia-taping-tools`
- `/parts/brands/platinum`
- `/parts/brands/tapetech`
- `/parts/brands/usg-sheetrock-tools`

The fifth blocked URL is `/repairs/start`, which the current route code treats as an intake workflow that should remain excluded. For the four parts-brand routes, the previous repository review recorded a backend/frontend correction and a successful Columbia live test. The refreshed SiteGuru crawl still reports noindex headers. Current route renderer and React code treat clean brand routes as indexable, while `SitemapUrlRepository.php` and `docs/seo/sitemaps.md` still exclude them from the indexable sitemap. Treat the production status and intended policy as unresolved. Current Google URL Inspection results for the separate `/products/brands/` routes are summarized in the live-state report.

### Canonicals and duplicate URL handling

The canonical CSV contains 784 URLs. It reports no pages with multiple canonicals. One URL has no canonical value in the export: `/products/platinum-8-corner-applicator`.

The four TapeTech variant URLs below are reported as canonicalized to `/parts/schematics/tape-tech/81xxtt`:

- `/parts/schematics/tape-tech/81xxtt/8134tt`
- `/parts/schematics/tape-tech/81xxtt/8142tt`
- `/parts/schematics/tape-tech/81xxtt/8154tt`
- `/parts/schematics/tape-tech/81xxtt/8172tt`

The December 15 review recommends preserving this shared-family canonical policy because the variants share diagrams. It also records that schematic title formatting was shortened in PHP and React and that the new frontend bundle was read back from the server. The Google Canonical field is blank for 777 of the 784 CSV rows, so this export does not provide Google-selected canonical evidence for most URLs.

For the Platinum product, the review found a published, visible live WooCommerce product with ID 37029 and SKU PT-CA8, and no product-level noindex or canonical override. Search Console showed the URL as discovered but not indexed, with no successful crawl recorded. The review called for checking the public route and current live sitemap. No product identity change was made.

### Sitemap and URL coverage

The audit PDF reports sitemap groups for 18 static URLs, 669 product URLs, 30 product-category URLs, and 58 schematic URLs. It also shows `/sitemap.xml` with zero URLs. Elsewhere, the report summary shows 777 indexable sitemap pages.

The PDF’s listed child sitemap counts add up to **775**, not 777. The repository review separately records an exported sitemap snapshot of 778 unique URLs, including 668 product detail URLs and no parts-brand URLs. These figures describe different report views or snapshots and should not be merged as if they were one exact live total. The review specifically states that its sitemap file was an exported URL set and did not establish the current live sitemap index.

The December 15 review further records that the snapshot omitted the Platinum 8-inch Corner Applicator while matching 668 other product detail URLs to the live WooCommerce catalog. Eight additional products were verified as intentionally hidden and noindex. Current live sitemap XML and actual public link coverage still require direct verification.

### Internal linking and crawl paths

SiteGuru flagged **454 pages without internal links**. Its crawl summary classifies 454 pages with no internal links, zero with few links, and 330 with links. The December 15 implementation review records that server-rendered `/products` now emits bounded product links and adjacent page links with page-specific canonicals. The PHP change was deployed and read back, and the `/products` cache was purged. The aligned React changes were built locally but frontend deployment was pending at the time of that review.

The complete deployed crawl graph was not verified. The priority is to recrawl the deployed site and confirm product discovery from `/products`, paginated catalog traversal, canonical consistency, and sitemap coverage. The audit also identified internal catalogue redirects from `/catalogues` to `/catalogues/columbia` and `/catalogues/tapetech`; the existing review says those links should be updated to their verified trailing-slash destinations and retested.

### Page titles, descriptions, and similar content

The technical audit lists **51 title tasks**, **7 meta-description tasks**, and **29 similar-content tasks**. The repository review cites 42 similar-content warnings from its task review. The exports therefore do not support one reconciled similar-content count. Use the affected-URL list and current rendered content to triage these warnings, rather than relying on the headline total.

The existing review notes that title changes were deployed for schematic pages. Re-audit actual rendered titles after publication. For product pages, preserve canonical SKU, MPN, brand, and compatibility identity. Similarity warnings are prompts for editorial review, not proof that product pages should be merged or rewritten in bulk.

### Broken pages and redirects

The audit task list flags **one broken page** as high impact and **one affected page** for internal redirects. Its detailed redirect table shows that the single referring page, `/catalogues/`, links to two redirecting URLs, `/catalogues/tapetech` and `/catalogues/columbia`, both returning 301 to trailing-slash destinations. The PDF’s task summary does not identify the broken-page URL. Confirm the broken URL against a current crawl, status codes, and actual links before changing routes. The audit’s site-wide checks say missing pages return 404 and that the www and trailing-slash variants redirect consistently.

### Backlinks and authority

SiteGuru flags backlinks as a high-impact, site-wide issue and its task list reports a proprietary domain ranking of zero in the December 15 review. This is a SiteGuru metric. It does not demonstrate a Google penalty or indicate that disavowal is appropriate. Review relevant referring domains, industry relationships, and referral quality before choosing outreach or remediation.

## Performance overview

### SiteGuru PageSpeed sample

The PageSpeed CSV covers 49 URLs. Summary statistics calculated from the exported rows are:

| Measure | Result |
|---|---:|
| SiteGuru score, median | 87 / 100 |
| SiteGuru score, mean | 85.31 / 100 |
| LCP, median | 3,096 ms |
| LCP, mean | 3,259 ms |
| CLS, median | 0.06856 |
| CLS, mean | 0.10000 |
| URLs with LCP over 2,500 ms | 49 of 49 |
| URLs with CLS over 0.1 | 14 of 49 |

Largest observed LCP values in the sample:

| Page | LCP | CLS | SiteGuru score |
|---|---:|---:|---:|
| `/parts/schematics/columbia/angle-head` | 5,405 ms | 0.10609 | 75 |
| `/parts/schematics/columbia/cam-lock-tube` | 4,952 ms | 0.03234 | 80 |
| `/parts/schematics/columbia/automatic-flat-box` | 4,727 ms | 0.10609 | 78 |
| `/parts/schematics/columbia/box-filler` | 4,502 ms | 0.03459 | 83 |
| `/help/guides/automatic-taper-setup` | 4,133 ms | 0.03552 | 86 |

Largest observed CLS values in the sample:

| Page | CLS | LCP | SiteGuru score |
|---|---:|---:|---:|
| `/category/replacement-parts` | 0.43938 | 3,111 ms | 50 |
| `/category/automatic-taping-tools` | 0.21607 | 3,107 ms | 64 |
| `/category/taping-finishing-tools` | 0.21607 | 3,151 ms | 82 |
| `/category/automatic-tool-sets-kits` | 0.20899 | 3,377 ms | 81 |
| `/category/semi-automatic-tool-sets-kits` | 0.20899 | 3,096 ms | 81 |

The audit task list flags 34 pages for speed issues, while its accompanying PageSpeed CSV contains 49 URL rows. These are different reported populations. The December 15 review records local browser tests that reproduced category layout shifts and improved on subsequent local runs. Those tests used captured catalog responses, mocked ancillary requests, and five captured product cards. They are useful implementation evidence, but they do not establish production or field Core Web Vitals. Recheck after frontend publication using deployed pages and field data when available.

### Search and traffic performance

The performance PDF covers November 12–December 11, 2026 and compares with October 13–November 11, 2026.

| Metric | Exported value |
|---|---:|
| Google clicks | 4 |
| Google impressions | 178 |
| Sessions | 4 |
| Users | 4 |
| Engagement rate | 100% |
| Traffic-source sessions classified as Direct | 4 |

The PDF displays changes of +300% for clicks and +1,383% for impressions. The report does not show the underlying baseline counts in its text, and the current-period counts are low. Avoid using these percentages as evidence of a durable growth rate.

Three product pages each show one Google click: `/products/1-8-ss-e-clip`, `/products/4-40-x-3-4-hex-bolt`, and `/products/tapetech-basic-box-set`. The homepage, `/products`, `/parts`, `/repairs`, `/products/brands`, and `/help` appear among the listed top pages with zero clicks. The report lists keywords including “drywall mud pump,” “drywall toolbox,” “columbia pump,” “drywall bazooka,” and “shoe stilts,” with reported average positions, but very few impressions per term. No Search Topics were configured. The report provides no low-hanging-fruit, growing/declining content, or competing-pages findings for the selected window, and its AI visibility section contains no detailed metric in the extracted export.

## Prioritized action plan

| Priority | Action | Evidence of completion |
|---|---|---|
| P1 | Reconcile clean `/parts/brands/{slug}` indexability across route renderer, React SEO output, sitemap generation, and SEO documentation. Retain noindex for `/repairs/start`. | Deployed header/meta/canonical behavior and sitemap inclusion agree with the chosen route policy. |
| P1 | Publish the aligned frontend catalog and verify the deployed `/products` hub and first, middle, and last catalog pages. | Rendered product links and pagination are crawlable; page canonicals and navigation are correct. |
| P1 | Re-crawl internal links and product discovery after deployment. | Crawl graph shows products reachable through HTML links; the 454-page orphan finding is resolved or reduced with URL-level exceptions documented. |
| P1 | Verify the Platinum product route and current live sitemap inclusion. | Public URL returns the expected status and canonical; sitemap inclusion is confirmed or intentionally corrected. |
| P2 | Address sampled category CLS and slow LCP, then retest deployed templates and key schematic pages. | Repeatable lab runs plus field Core Web Vitals where data is available. Keep the local mock-response results separate from production measurements. |
| P2 | Resolve catalogue links that redirect and verify the reported broken page with a fresh crawl. | Internal links point directly to final URLs; the broken URL and response are identified and corrected or intentionally retired. |
| P2 | Review the 51 title, 7 description, and URL-level similarity warnings. | Affected-URL register records the decision and evidence for each change, with product identifiers preserved. |
| P3 | Review backlink data and establish a measured outreach/referral-quality baseline. | Relevant sources and actions are documented; no disavowal is based solely on SiteGuru’s proprietary score. |
| P3 | Configure Search Topics and maintain a longer comparable search-performance window. | A reporting baseline exists with enough clicks/impressions to interpret changes cautiously. |

## Evidence limits and reconciliation notes

- The technical audit and performance report are snapshots dated December 15 and use different scopes. The performance window ends December 11.
- The indexation CSV contains both indexability and Google-status fields. “Indexable” is a SiteGuru crawl assessment, not proof of Google indexing.
- The Sitemap section’s child counts total 775, while its summary says 777. The repository review records a separate 778-URL export snapshot. The current live sitemap was not established by those counts.
- Similar-content task totals differ: 29 in the audit PDF and 42 in the repository review. Reconcile from affected URLs before reporting one total.
- SiteGuru’s PageSpeed figures are sampled URL readings. They are not field Core Web Vitals or a current production performance guarantee.
- Search and traffic volumes are very small. Percentage changes and single-click keyword/page entries should not be treated as stable trends.
- The repository review records SiteGround robot challenges during public browser verification. MCP file readback establishes deployed file contents but does not prove complete rendered behavior or crawler access.

## Source notes

This report consolidates the exports in this folder and the operational context already recorded in [`2026-12-15-siteguru-review.md`](../2026-12-15-siteguru-review.md). The CSV summary values above were calculated directly from the exported rows. No changes to site configuration or production behavior are part of this report.
