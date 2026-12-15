# Drywall Toolbox Search Visibility â€” Implementation Tracker

**Last consolidated:** 15 December 2026  
**Purpose:** Track implementation, integration, deployment and verification of search visibility improvements in one place. Work can proceed in parallel as dependencies allow. No calendar phases are required.

The [Search Visibility Blueprint](../search-visibility-blueprint.md) contains the engineering decisions, implementation steps, acceptance criteria and release checks for each register ID.

The [current-build discrepancy review](2026-12-15-current-build-discrepancies.md) records source-level findings and the limits of the live check. Prioritize these defects when executing the ranked queue.

## Latest verification

The [post-release verification](2026-12-15-post-release-verification.md) records 777 successful URL Inspection API responses for the saved cohort. Google reported 7 submitted and indexed, 432 discovered but not indexed, 337 unknown and 1 crawled but not indexed. The [comparison](2026-12-15/gsc-post-release-summary-20261215.json) includes state transitions. These are stored Google results and do not establish an effect from the latest deployment.

The live catalog projection covered all 665 saved product URLs. Eight filtered category/brand API comparisons matched by product ID. Actual HTML traversal remains unverified because SiteGround challenged public requests. A legacy brand/category routing correction was deployed and read back through MCP DTB. Its edge response still needs confirmation.

## Earlier baseline and release evidence

| Area | Current evidence | What remains |
| --- | --- | --- |
| Search Console | The captured 777-URL sitemap inventory contained 449 discovered, 322 unknown, 4 indexed, 1 excluded by noindex and 1 crawled but not indexed. | Refresh the same cohort and compare outcomes after verified releases. These counts are not a domain-wide index total. |
| Historical server errors | 55 Googlebot-user-agent 500s from common-crawler IP ranges coincided to the second with PHP parse errors on 12 December. | Monitor fresh logs and release integrity. Correlation does not prove request-level causation. |
| Published fixes | Earlier deployment records document representative PHP readbacks and frontend publication for schematic links, category pagination and brand links. | Confirm current production behavior and broaden coverage before closing the items. |
| Current local work | Brand grid, server query alignment, All Products destinations and sitemap policy have local validation. The six SEO PHP files and targeted hosting rewrite were deployed and read back through MCP DTB. | The matching frontend was published in [run #218](https://github.com/drywalltoolbox/dwt.production/actions/runs/49546357382). Verify public HTML and hydrated behavior when access permits. |
| Crawl coverage | An earlier rendered graph found no incoming links for 58 schematic details. A later check enumerated brand pages and matched 669 product URLs to the sitemap. | Measure actual linked paths from entry points. Enumeration and API membership alone cannot prove reachability. |

The latest eight-URL Search Console sample found the homepage indexed, three brand directory or landing URLs discovered but not indexed, and four URLs unknown to Google. This small sample does not establish indexing causation or improvement. The [inspection results](../../../scripts/reports/seo-brand-reachability-20261215/gsc-inspection.json) are available for review.

## How to use this tracker

Update each item as evidence changes. Keep implementation, deployment and Google outcomes separate. Use the item ID in commits, release notes and verification records.

| Status | Meaning |
| --- | --- |
| Planned | Proposed work with an owner and acceptance criteria. |
| Investigating | Evidence is incomplete or conflicting. |
| Local prepared | A local change exists and still needs full validation. |
| Local tested | Local checks passed within the stated scope. |
| Live sampled | A release or representative production check was recorded. Coverage remains limited. |
| Verified | The stated acceptance criteria were met with dated evidence. |
| Monitor | Historical issue or outcome requiring continued observation. |
| Blocked | A specific dependency or access limit prevents verification. |

Rank reflects expected impact, evidence, remaining effort and risk. P1 identifies the highest-value actionable work, P2 covers evidence-led improvements and safeguards, and P3 covers optional growth work. An active availability, security or integrity incident takes P0 precedence. Historical incidents remain monitored until fresh evidence warrants escalation.

The register currently contains 20 items. Four have live sample evidence, three have passed local tests, and one is locally prepared. Three are under investigation, six are planned, two are monitored, and one is blocked. No item has yet met full acceptance criteria.

## Implementation register

Ordered by the [blueprint ranked queue](../search-visibility-blueprint.md#ranked-work-queue). IDs remain stable.

| Rank | ID | Priority | Work | Status | Evidence and next action |
| --- | --- | --- | --- | --- | --- |
| 1 | SEO-05 | P1 | Brand landing and pagination alignment | Local tested | PHP files deployed and read back. Matching frontend published in run #218. Live catalog brand filtering was corrected and sampled. [Columbia live fetch](2026-12-15-live-brand-503-fix.md) passed after the bootstrap fix. Product-link and hydration parity remain unverified. |
| 2 | SEO-04 | P1 | Product brand destinations | Live sampled | Brand normalizer fallback deployed and read back. Verify actual taxonomy destinations across all brands and direct requests. |
| 3 | SEO-06 | P1 | Entry-point crawl reachability | Investigating | Live catalog projections cover all 665 saved product URLs and project 669 destinations. [Verification](2026-12-15-post-release-verification.md) records the source-derived paths. SiteGround still blocks independent HTML crawling. Verify raw and hydrated paths through authorized access. |
| 4 | SEO-15 | P1 | Route eligibility and sitemap policy | Local tested | Filter and pagination alignment, canonical policy and visibility changes deployed and read back. Compare actual eligible IDs and live route responses when public access permits. |
| 5 | SEO-07 | P1 | Legacy product redirects | Local prepared | The historical logs recorded 1,941 redirects and 33 explicit legacy aliases with an extra hop. The [P1 follow-up](2026-12-15-p1-p2-deployment.md) records local Apache rule changes. Verify hosting publication and representative one-hop responses. |
| 6 | SEO-09 | P1 | Product structured-data parity | Local tested | Local MPN adapter and schema tests passed. Compare initial and hydrated product and variant data against WooCommerce, including image, currency, offer and review eligibility. Production parity remains unverified. |
| 7 | SEO-16 | P2 | Search Console outcomes | Monitor | [All 777 URLs re-inspected](2026-12-15/gsc-post-release-summary-20261215.json). Google reports 7 indexed, 432 discovered, 337 unknown and 1 crawled but not indexed. Stored crawl dates do not establish impact from the latest deployment. Track subsequent recrawls, impressions and clicks. |
| 8 | SEO-12 | P2 | Schematic-to-part links | Planned | Evaluate verified compatibility relationships and exact SKU or brand plus MPN identity. Add links only where the owning catalog and schematic records establish the relationship. |
| 9 | SEO-11 | P2 | Product content differentiation | Investigating | The [content review](2026-12-15/content-review/summary.json) flagged 44 of 665 inspected products at similarity 0.90 or higher. Review exact models and manufacturer facts before editing. Similarity does not establish an indexing cause. |
| 10 | SEO-08 | P2 | Initial product specification content | Live sampled | The [P1 follow-up](2026-12-15-p1-p2-deployment.md) records PHP readbacks and three live product samples with specification rows. Check a broader sample and ensure internal fields stay excluded. |
| 11 | SEO-02 | P2 | Crawlable schematic detail links | Live sampled | Earlier raw `/parts` HTML contained 58 schematic links and the frontend route links were locally tested. Recheck every destination and measure linked paths after release. |
| 12 | SEO-03 | P2 | Category pagination | Live sampled | The [deployment record](2026-12-15-remediation.md) reports a self-canonical, indexable category page two. Test all supported boundaries, filtered variants and matching hydrated content. |
| 13 | SEO-13 | P2 | Edge and upstream response reliability | Investigating | Historical audit clients saw intermittent 502s on `/products` and `/help`. Stored Google crawls succeeded. Correlate timestamps with hosting logs before assigning a cause. |
| 14 | SEO-14 | P2 | Mobile page experience | Planned | Measure field Core Web Vitals by template where data exists. Use lab tests to diagnose measured problems. Record missing field data as inconclusive. |
| 15 | SEO-10 | P2 | Sitemap modification dates | Investigating | Post modification dates may miss significant metadata or inventory changes. Inspect actual write paths and sitemap cache invalidation before changing date semantics. |
| 16 | SEO-18 | P2 | Internal exact-part search | Planned | Test known SKU, MPN and variation searches against public catalog identity before changing query behavior. |
| 17 | SEO-19 | P2 | Feed and image consistency | Planned | Compare authoritative product and variation facts with available feeds, page images and structured data. Record unavailable feed access. |
| 18 | SEO-20 | P3 | Useful guide connections | Planned | Review existing guides for verified task-specific content and links to relevant products and schematics. |
| 19 | SEO-17 | P3 | Relevant editorial references | Planned | Consider useful manufacturer and trade references when supported by genuine relationships. Avoid artificial link quotas or ranking guarantees. |
| 20 | SEO-01 | P2 | PHP bootstrap reliability | Monitor | Historical 500s correlated with parse errors. The [remediation record](2026-12-15-remediation.md) reports live bootstrap parity and local lint. Verify fresh logs and artifact checks on each release. |

## Acceptance criteria and ownership

| Items | Responsible area | Completion evidence |
| --- | --- | --- |
| SEO-01, SEO-13 | Hosting and deployment | Fresh logs identify status and upstream behavior, PHP lint passes, and release files match expected hashes. Attribute Googlebot only with verified client IP evidence. |
| SEO-02, SEO-06, SEO-12 | `dtb-platform`, `dtb-schematics`, catalog and React | Canonical links resolve to the intended public detail pages. A bounded crawl records source, target, depth and raw or rendered mode. Exact compatibility is verified for part links. |
| SEO-03, SEO-05, SEO-15 | `StorefrontRouteRenderer.php`, `ProductsCatalogPlatform.jsx`, `Pagination.jsx` | Compare direct HTML and hydrated pages one and two. Confirm distinct product IDs, working links, bounds and expected canonical/robots for clean, filtered and private routes. Preserve brand indexing policy until evidence supports a change. |
| SEO-04 | Catalog normalizer and product header | Brand links use actual taxonomy slugs and resolve successfully for all published brand terms. Check initial and hydrated links. |
| SEO-07 | Hosting routing | Legacy aliases redirect in one hop to the correct canonical product URL. Verify the live Apache configuration and preserve working directory behavior. |
| SEO-08, SEO-09 | Catalog specification policy, PHP renderer, `ProductDetailPage.jsx`, `schema.js` | Public specs remain accurate and escaped. Compare product and variation identifiers, images, price, currency, availability and genuine reviews across initial HTML, hydrated schema and WooCommerce. Preserve exact SKU/MPN identities and leave variable-parent family IDs distinct. |
| SEO-10, SEO-15 | `SitemapUrlRepository.php`, `SitemapService.php`, platform SEO | Sitemap URLs match eligible canonical routes. Verify significant-change timestamps and invalidation with representative write paths before changing `lastmod`. |
| SEO-11, SEO-17 | Catalog and marketing | Review high-value products against manufacturer evidence. Record specific useful differences, source and approval. Measure the changed cohort without assuming causation. |
| SEO-14, SEO-16 | Performance and search analytics | Record dated field measurements where available, plus GSC page/query cohorts and inspection results. Keep sample sizes and limitations visible. |
| SEO-18 | Catalog search | Known exact identifiers resolve to the correct public product or report no match. |
| SEO-19, SEO-20 | Catalog, media, feed and editorial owners | Verify feed/image facts against authoritative products and ensure guide links resolve to relevant public resources. |

## Execution and release checks

Use these checks as work lands. They can be completed independently for each item.

- [ ] Identify the active source owner and record the exact changed files.
- [ ] Run focused tests and record commands, results and scope.
- [ ] Review rollback points and deployment dependencies for the change.
- [ ] Publish authorized backend and frontend changes through their owning workflows. Record the commit or file hashes and readback evidence.
- [ ] Verify representative production status, canonical, robots, links and visible content. Record any access challenge as a limitation.
- [ ] Recheck Search Console and crawler evidence when new data becomes available. Record outcomes without attributing gains to a change without supporting evidence.

## Source ownership map

Paths are relative to the repository root.

| Concern | Source |
| --- | --- |
| Public HTML, canonical and pagination | `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php` |
| Sitemap inventory and caching | `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapUrlRepository.php`, `SitemapService.php` in the same directory |
| Brand identity and catalog query | `drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Services/BrandNormalizer.php`, `Infrastructure/CatalogProductRepository.php` in the same module |
| Catalog REST contract | `drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Rest/CatalogProductsController.php` |
| Storefront navigation and rendering | `frontend/src/pages/ProductsCatalogPlatform.jsx`, `frontend/src/components/catalog/ProductsCategorySelector.jsx`, `frontend/src/components/catalog/Pagination.jsx` |
| Product schema | `frontend/src/pages/ProductDetailPage.jsx`, `frontend/src/utils/schema.js`, `frontend/src/utils/catalogDtoAdapters.js` |
| Search and crawler evidence | `scripts/seo/gsc_inspect.py`, `scripts/seo/dtb_indexing_audit.py`, `scripts/seo/gsc_crawler_logs.py` |

## Measurement register

| Observation | Scope | Result | Evidence |
| --- | --- | --- | --- |
| 15 December 2026 | Captured sitemap inventory | 777 inspected, 449 discovered, 322 unknown, 4 indexed, 2 other | [Full inspection](2026-12-15/gsc-sitemap-inspection.json) |
| 15 December 2026 | Brand and homepage sample | 8 inspected, 1 indexed, 3 discovered, 4 unknown | [Sample inspection](../../../scripts/reports/seo-brand-reachability-20261215/gsc-inspection.json) |
| 15 December 2026 | Enumerated brand listings | 669 unique linked product URLs matched the captured product sitemap | [Prepublish verification](2026-12-15-p1-prepublish-verification.md) |
| 15 December 2026 | Local brand preview | Page-two link and distinct sampled product links passed with mock API data | [Local implementation](2026-12-15-brand-pagination-local-implementation.md) |
| 15 December 2026 | Search performance | Low-volume historical sample. The investigation reported 248 impressions and 5 clicks while the follow-up reported 265 and 6 for the same stated dates. Reconcile query and aggregation settings before comparing. | [Investigation](2026-12-15-investigation.md), [follow-up](2026-12-15-p1-p2-deployment.md) |

## Update template

Copy this block into the relevant item or append a dated entry below when new evidence arrives.

```text
Date and item ID
Status and responsible owner
Change and exact files or release ID
Local validation and scope
Production readback and sample URLs
Google or crawler observation and sample size
Remaining work, rollback reference and evidence links
```

### Change log

- 15 December 2026 - [Columbia live retest](2026-12-15-live-brand-503-fix.md) passed at 7:49 AM, with indexing allowed and one valid breadcrumb. Indexing was requested. Actual indexing remains unconfirmed.

- 15 December 2026 - [Release #218 validation](2026-12-15-release-218-validation.md) found and corrected two missing live catalog dependencies. Targeted brand API checks now pass. Public HTML remains blocked by the hosting challenge.

- 15 December 2026 - [Frontend publish #218](https://github.com/drywalltoolbox/dwt.production/actions/runs/49546357382) succeeded, including deployed hash and public-root checks. Route-level rendering verification remains open.

- 15 December 2026 â€” [Backend deployment](2026-12-15-current-build-backend-deployment.md) completed with six PHP readbacks, targeted hosting rewrite and a successful page-cache purge. Public response verification remains pending.

- 15 December 2026 â€” Consolidated the reference review and available implementation records. Recorded local brand alignment separately from earlier published fixes. No new production deployment or indexing gain is claimed.
- 15 December 2026 â€” Ranked the register by impact, evidence, remaining effort and risk. Stable IDs and evidence remain unchanged.
- 15 December 2026 â€” Recorded current source discrepancies in brand links, filtered categories, sitemap eligibility and parts-brand routing. The live probe encountered a challenge.
- 15 December 2026 â€” Added the [engineering blueprint](../search-visibility-blueprint.md) and planned search, feed/image and guide checks. These additions have no new deployment or outcome evidence.

## Sources and limitations

- [Search reference review](2026-12-15-search-reference-review.md) covers 20 references, distinguishes documented Google behavior from ranking hypotheses, and recommends work by existing system owner.
- [Search reference audit](2026-12-15-search-reference-review-audit.md) currently contains only null bytes. Its text could not be inspected, including the copy in the available Git history. The register uses the earlier findings shared in the conversation and the linked readable evidence records. Recover a valid copy before treating this consolidation as a complete transcription of that audit.
- [Technical investigation](2026-12-15-investigation.md), [remediation](2026-12-15-remediation.md), [P1 follow-up](2026-12-15-p1-p2-deployment.md), [prepublish verification](2026-12-15-p1-prepublish-verification.md), and [brand implementation](2026-12-15-brand-pagination-local-implementation.md) provide the historical evidence and scope limits.
- Search Console inspection reflects Google's stored information. Live responses, source code, local tests, deployment readbacks and indexing outcomes are separate evidence types. A sitemap entry or valid schema does not guarantee indexing.
- Avoid mass-generated copy, fabricated identifiers or reviews, arbitrary ranking targets, and changes to private-route indexing. Keep raw logs and credentials outside this tracker.
