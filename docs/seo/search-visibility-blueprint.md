# Drywall Toolbox Search Visibility Blueprint

**Prepared 15 December 2026**  
**Purpose** — Define the engineering work worth implementing from the [search reference review](audits/2026-12-15-search-reference-review.md), with explicit decisions and verification. Track execution in the [implementation register](audits/2026-12-15-search-visibility-implementation-tracker.md).

**Current-build focus** — The [source discrepancy review](audits/2026-12-15-current-build-discrepancies.md) identifies the server brand link, filtered category projection, conditional sitemap conflicts and parts-brand routing differences. Start with these concrete contracts and verify the five leading priorities against actual build behavior.

This is an implementation blueprint. It does not assert that proposed changes have been published or that Google has indexed the affected URLs. Work can proceed together wherever dependencies permit. There are no calendar phases.

## 1. Engineering decision

The strongest opportunity is to make the public catalog consistently reachable and understandable. Resolve the brand listing discrepancy, prove linked paths to products and schematics, keep URL signals consistent, and ensure product facts agree across server HTML, the hydrated storefront and structured data. These changes address observable mechanisms. Google’s selection of any individual URL remains outside DTB’s control.

The captured sitemap cohort contained 777 URLs, including 449 discovered, 322 unknown and 4 indexed. The remaining two had other recorded states. These are historical inspection results for that cohort, not a current domain-wide index count. A later eight-URL sample and the enumerated 669-product comparison do not establish the cause of those outcomes. The historical PHP errors and redirects warrant reliability checks, but do not prove a current outage.

**Start with the brand grid and real crawl paths** — Finish SEO-05 including the server’s All Products destination, verify SEO-04, and establish SEO-06 and SEO-15. The server currently ignores the brand filter when selecting category products and drops it from pagination links. Preserve release safeguards and capture the SEO-16 baseline alongside this work. Correct verified redirect and product-fact discrepancies next when their owners can act.

**Invest where evidence supports a change** — Exact compatibility and selective product improvements have potential value, but need verified data. Existing sampled fixes need wider verification before more implementation. Hosting, performance and sitemap changes depend on a reproduced problem.

**Do not implement** — Global directory-slash changes, blanket brand indexability changes, fabricated MPNs or reviews, bulk generated copy, artificial link acquisition, competing sitemap generators, or ranking promises based on scores. Preserve private-route protection and catalog identities.

### Evidence and limitations

| Evidence | What it supports | What it cannot establish |
| --- | --- | --- |
| Active PHP and React source | Ownership, current rendering rules, differing implementations | Which exact bytes are running in production |
| Local tests and mock browser | Behavior for tested fixtures and routes | Live data parity or Google rendering |
| Recorded live samples | Behavior at the sampled URLs and time | Exhaustive coverage or current behavior |
| Search Console inspection | Google’s stored state and selected canonical when supplied | A live response, indexing guarantee or full-domain count |
| Verified crawler logs | Requests and responses for the observed period | Google’s reason for excluding a URL |
| Similarity sample | Candidates for manual content review | Duplicate-content penalties or causation |

The readable review covers 20 references. The separate [audit file](audits/2026-12-15-search-reference-review-audit.md) was found to contain null bytes, so its original text could not be inspected. The blueprint uses the readable study and linked DTB records. Recover a valid audit copy before claiming full coverage of that file.

### Ranked work queue

The order weighs potential reach and customer value, strength of DTB evidence, remaining effort and regression risk. Impact describes the expected benefit if the work succeeds. Confidence describes evidence for the need, not certainty of a Google ranking gain. Estimates are rough hands-on engineering hours for the remaining bounded work, including focused tests. They exclude hosting access delays, release approval, Google processing and catalog-wide editorial review. Re-estimate after discovery.

| Rank | Item | Impact | Confidence | Effort | Why this position |
| --- | --- | --- | --- | --- | --- |
| 1 | SEO-05 Brand grid alignment | High | High | 2–6 h | Confirmed server/React mismatch, locally tested fix, broad brand discovery |
| 2 | SEO-04 Brand destinations | High | High | 1–3 h | Check the already corrected links across terms; small remaining verification cost |
| 3 | SEO-06 Entry-point crawl | High | High | 4–12 h | Determines which products are actually unreachable; access is currently blocked |
| 4 | SEO-15 Route contract | High | High | 4–10 h | Catches conflicting signals across templates and protects private routes |
| 5 | SEO-07 Legacy redirects | Medium | High | 2–6 h | Scoped local rule work exists; hosting verification and chain checks remain |
| 6 | SEO-09 Product schema parity | Medium | Medium | 4–10 h | Local projection tested; live factual comparison can expose widespread mismatches |
| 7 | SEO-16 Search Console baseline | High | High | 2–5 h | Enables sound decisions and outcome tracking; no direct visibility gain itself |
| 8 | SEO-12 Verified part links | High | Medium | 8–20 h | Strong contractor task value where exact relationships exist |
| 9 | SEO-11 Selective product content | High | Medium | 8–24 h | Start with a bounded high-value sample; broader editorial effort is separate |
| 10 | SEO-08 Public specifications | Medium | High | 2–5 h | Expand checks on the already sampled projection before further changes |
| 11 | SEO-02 Schematic detail links | Medium | High | 2–6 h | Existing sampled links need coverage verification |
| 12 | SEO-03 Category pagination | Medium | High | 2–5 h | Sampled page-two fix exists; check boundaries and filters |
| 13 | SEO-13 Edge reliability | High if active | Low | 2–8 h | Historical 502s need correlated hosting evidence before changes |
| 14 | SEO-14 Mobile experience | Medium | Low | 4–12 h | Measure template bottlenecks before committing to optimizations |
| 15 | SEO-10 Sitemap freshness | Medium | Medium | 3–8 h | Verify actual invalidation defects before changing dates |
| 16 | SEO-18 Internal search | Medium | Low | 3–8 h | Valuable for shoppers; organic indexing impact is indirect |
| 17 | SEO-19 Feed and image parity | Medium | Low | 3–8 h | Useful when feed access and actual discrepancies are established |
| 18 | SEO-20 Guide connections | Medium | Medium | 4–12 h | Useful for specific tasks after exact destinations are verified |
| 19 | SEO-17 Editorial references | Medium | Low | 4–12 h | Optional outreach has uncertain returns and requires editorial review |
| 20 | SEO-01 Bootstrap monitoring | Low while stable | High | 1–3 h | Existing incident is historical; keep release checks active |

Work can run concurrently. Capture SEO-16 before changes, and apply SEO-01 release safeguards throughout. An active outage, security issue or data-integrity failure immediately takes precedence over this order. If public crawl access remains blocked, continue independent source and catalog checks and keep SEO-06 explicitly blocked. Do not reimplement items already verified without evidence of a regression.

## 2. Authority and route contract

Paths below are relative to the repository root. The PHP SEO directory is `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/`. Extend its existing renderer and sitemap service. The marketing module owns product SEO overrides, the catalog owns identifiers and taxonomy, the schematic module owns relationships, WooCommerce owns runtime offers and stock projections, and React owns presentation. Do not introduce a second SEO, product or sitemap authority.

| Route class | Intended public behavior | Validation |
| --- | --- | --- |
| Home and catalog entry | 200, self canonical where indexable, useful ordinary links to public catalog sections | Links exist in raw HTML and hydrated UI |
| Published product | 200, clean canonical, index eligible when public, listed once in sitemap | Visible facts, schema and WooCommerce agree |
| Category landing and unfiltered pagination | Stable URL per real page, working previous/next links, page-specific canonical for supported distinct pages | Check page 1, 2, final and out-of-range |
| Brand landing and pagination | Align real product sets across renderers first. Preserve current later-page noindex policy until distinctness and reachability justify a change | Compare ordered product IDs and canonical/robots in both renderers |
| Schematic detail | 200 and canonical only for published public records, linked from navigable public routes | Validate actual destination and links to verified parts |
| Guides | Index eligible only for useful public content at stable URLs | Check manifest, route response and sitemap |
| Search and arbitrary filters | Contain combinatorial URLs, keep noncanonical variants out of the sitemap and index according to policy | Test query combinations and clean equivalents |
| Tracking parameters | Clean canonical for equivalent content | Preserve functional parameters that actually change content |
| Account, cart, checkout, order, preview and API | Preserve access controls and nonindexable policy | No private data in public HTML, sitemap or shared cache |
| Removed or invalid route | Real 404/410 where appropriate, relevant permanent redirect only for genuine replacement | No generic homepage redirect or soft 404 |

Canonicals are signals and Google may select another URL. Robots.txt controls crawling and is not access control. A noindex directive needs to be crawlable to be read. Keep authenticated content protected independently of SEO directives.

### Implementation dependencies

| Work to coordinate | Dependency and release boundary |
| --- | --- |
| Brand grid and link parity | SEO-04 and SEO-05 share catalog term identity. Publish the compatible backend before the frontend, then inspect both stages. SEO-06 measures the resulting graph. |
| Route signals and redirects | SEO-03, SEO-07 and SEO-15 share URL expectations. Test the origin and hosting rules together. Keep a scoped hosting rollback available. |
| Product facts | SEO-08, SEO-09, SEO-11 and SEO-19 share source identity and facts. Resolve a data defect with the catalog or WooCommerce owner before adjusting presentation. |
| Schematic discovery | SEO-02 and SEO-12 depend on published schematic and exact compatibility records. An absent mapping needs catalog review. |
| Measurement | Capture the SEO-16 cohort and route baseline before changing it. SEO-10, SEO-13 and SEO-14 can be investigated independently. |

### Source path key

Short PHP filenames in the work items refer to `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/` unless a module is named. The module names below expand under `drywalltoolbox/wp/wp-content/mu-plugins/`.

| Owner | Source locations |
| --- | --- |
| Public route and sitemap | `dtb-platform/Seo/StorefrontRouteRenderer.php`, `dtb-platform/Seo/SitemapUrlRepository.php`, `dtb-platform/Seo/SitemapService.php` |
| Product SEO metadata | `dtb-marketing/Seo/ProductSeoController.php` |
| Catalog identity and search | `dtb-catalog-platform/Services/BrandNormalizer.php`, `dtb-catalog-platform/Infrastructure/CatalogProductRepository.php`, `dtb-catalog-platform/Rest/CatalogProductsController.php` |
| Public specifications | `dtb-catalog-platform/Domain/CatalogSpecificationPolicy.php` |
| Storefront presentation | `frontend/src/pages/ProductsCatalogPlatform.jsx`, `frontend/src/pages/ProductDetailPage.jsx`, `frontend/src/components/catalog/ProductsCategorySelector.jsx`, `frontend/src/components/catalog/Pagination.jsx` |
| Hydrated metadata and schema | `frontend/src/components/shared/SEOHead.jsx`, `frontend/src/utils/schema.js`, `frontend/src/utils/catalogDtoAdapters.js` |
| Schematic navigation | `frontend/src/pages/SchematicsPage.jsx`, `frontend/src/hooks/useSchematicRouteState.js`, `frontend/src/components/schematics/ToolSelector.jsx`, plus the owning `dtb-schematics` records and APIs |
| Public guide inventory | `frontend/public/storefront-public-routes.json`, `dtb-platform/Seo/SitemapUrlRepository.php` and the route renderer |
| Audit and search evidence | `scripts/seo/dtb_indexing_audit.py`, `scripts/seo/gsc_inspect.py`, `scripts/seo/gsc_crawler_logs.py` |

## 3. Implementation work

Work is ordered by the ranked queue above. Stable IDs preserve links to prior evidence.

### SEO-05 — Align brand landing and paginated product grids

**Decision** — Finish the locally tested alignment. Decide later-page indexing only after measuring distinct content and reachability.

**Owner and files** — `StorefrontRouteRenderer.php::taxonomy_products`, `render_taxonomy`, `taxonomy_pagination_policy`, `frontend/src/pages/ProductsCatalogPlatform.jsx`, `frontend/src/components/catalog/ProductsCategorySelector.jsx`, `Pagination.jsx`, catalog query contract.

1. Use the same brand term ID, visibility rules, stable ordering and page size in PHP and React. The local work uses the brand-term query and a stable menu-order/ID tie-break.
2. Render the brand’s actual paginated product grid on direct navigation and hydration. Point “All Products” at the brand grid rather than the generic noindex shell.
   The server still constructs `/products?brand=…` in `brand_category_links()`, while React links to the brand grid. Update the server link using the resolved term and test its actual href.
3. Compare ordered IDs and links on page 1, page 2 and the last page across both renderers. Check protected and hidden products remain excluded.
4. Measure whether later pages contain distinct useful inventory and are reachable from entry points. If a policy change is justified, update server and hydrated canonical/robots rules together and test sitemap policy. Do not automatically index every page.

**Acceptance** — The same URL shows the same ordered product IDs and pagination in raw and hydrated views. Brand links and the All Products action resolve correctly. Existing noindex policy remains consistent until an explicitly verified policy change. Publish compatible backend and frontend releases together, with backend first where required. Roll back the paired release if parity fails.

### SEO-04 — Resolve brand destinations by protected identity

**Decision** — Use actual published taxonomy destinations. Avoid global brand-name normalization changes for a link defect.

**Owner and files** — `drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Services/BrandNormalizer.php`, `StorefrontRouteRenderer.php`, `frontend/src/pages/ProductDetailPage.jsx`, catalog REST output in `dtb-catalog-platform/Rest/CatalogProductsController.php`.

1. Resolve each product’s brand through the catalog’s assigned term identity and canonical slug. Preserve protected brand IDs and aliases.
2. Pass the resolved public destination to server and client presentation. Avoid synthesizing a slug from a display name where a term exists.
3. Check every published term and representative products, including Columbia and Platinum. Treat missing or ambiguous assignments as catalog issues for review.

**Acceptance** — Public brand links resolve directly to the intended 200 landing page in both renderers. No identity rewrite or 404 alternate slug is introduced. Revert link mapping if a term resolves incorrectly.

### SEO-06 — Measure the real crawl graph

**Decision** — Run a bounded link traversal from public entry points. The previous 669-URL comparison enumerated pages from API counts and cannot prove a crawler can reach them.

**Owner and files** — `SitemapUrlRepository.php::homepage_links`, `catalog_links`, `taxonomy_urls`, `StorefrontRouteRenderer.php`, `scripts/seo/dtb_indexing_audit.py`, `scripts/seo/gsc_crawler_logs.py`.

1. Seed a same-origin queue from the homepage and separately report paths from catalog and schematic entry points. Do not seed the reachability run with sitemap URLs or API enumeration.
2. Follow ordinary canonical hrefs with explicit request, depth, timeout and concurrency limits. Record source, target, status, canonical, depth and redirect chain. Exclude private and unbounded query spaces.
3. Run raw HTML and browser-rendered traversals separately where authorized access works. Compare discovered eligible product and schematic URLs to a separately captured sitemap inventory.
4. Review missing URLs by reason, including blocked response, orphan, pagination gap and wrong canonical. Add links through existing navigation where useful.

**Acceptance** — Report exact denominators, reached URLs, unreachable URLs, shortest observed paths and limits for each mode. A challenge or truncated crawl is inconclusive. Respect hosting controls and do not bypass challenges. Remove temporary audit output if it contains sensitive data.

### SEO-15 — Enforce route eligibility consistently

**Decision** — Create a representative automated route matrix covering the contract in section 2.

The [current-build review](audits/2026-12-15-current-build-discrepancies.md) found that filtered category HTML selects unfiltered products and its pagination drops the brand query. It also identified conditional sitemap conflicts with canonical overrides and visibility settings.

**Owner and files** — `StorefrontRouteRenderer.php`, `SitemapUrlRepository.php`, `SitemapService.php::filter_robots_txt`, `frontend/src/components/shared/SEOHead.jsx`.

1. Test status, canonical, robots meta and headers, title, sitemap membership and ordinary links for each route class.
2. Include tracking parameters, filters, search, pagination bounds, missing records and private routes. Compare raw HTML with hydrated head state.
3. Fix only conflicting signals. Retain authorization, nonindexable private routes and the existing sitemap authority.
4. Reuse the catalog’s brand-filtered category query in the server projection and preserve the filter in page links. Compare ordered product IDs for a real category/brand pair. Inspect actual canonical overrides and visibility states before adjusting sitemap eligibility.

**Acceptance** — Matrix passes for agreed cases and errors are explicit. No private URL enters the public sitemap or becomes accessible through a routing change. Revert the policy change if access or canonical regressions appear.

### SEO-07 — Eliminate verified redirect chains

**Decision** — Fix the documented legacy aliases with scoped routing rules. The 1,941 historical redirects included 33 aliases with an extra hop. No redirect loop has been established.

**Owner and files** — Hosting/Apache routing configuration and the [P1 follow-up](audits/2026-12-15-p1-p2-deployment.md). WordPress PHP deployment access does not establish authority over Apache configuration.

1. Inspect the active hosting configuration and map each verified old URL to its exact canonical target. Check `/catalogues` and its slash variant for the previously observed redirect/canonical conflict separately from legacy product aliases. A conflict does not establish an HTTP loop.
2. Use narrowly scoped permanent redirects only where needed. Avoid global `DirectorySlash Off`, unrelated redirects or moving assets.
3. Update internal links and sitemap references to the destination. Test slash and non-slash variants, query handling, directory assets and unrelated routes.

**Acceptance** — Each mapped alias reaches its relevant final URL in one redirect and that URL returns 200 with the expected canonical. Preserve normal directory behavior. Roll back only the scoped rules if routing regressions occur.

### SEO-09 — Reconcile product schema and identifiers

**Decision** — Keep one product entity projection per page and validate both stages against authoritative facts. The source-level currency and brand differences do not prove live errors.

**Owner and files** — `StorefrontRouteRenderer.php::build_product_schema`, `replace_product_schema`, `product_offer`, `frontend/src/pages/ProductDetailPage.jsx`, `frontend/src/utils/schema.js::buildProductSchema`, `frontend/src/utils/catalogDtoAdapters.js`.

1. Compare WooCommerce and catalog values with raw and hydrated JSON-LD for simple products and selected variations. Check canonical URL, name, brand, SKU, MPN, image, price, currency, availability and genuine eligible reviews.
2. Apply the user-confirmed catalog rule to sellable items. Official catalog SKU equals manufacturer MPN when that identity is verified. Preserve exact strings and leading zeros. Variable-parent SKUs are brand family IDs and must not be copied into a parent MPN.
3. Use authoritative variation identifiers and offers when available. Do not infer a variation’s MPN, price or stock from the parent without a valid projection.
4. Match PHP and React semantics and prevent duplicate product entities after hydration. Validate against Google’s applicable product requirements.

**Acceptance** — Representative product and variation fixtures match the authoritative source at both stages, with no invented identifiers or reviews. Missing facts are omitted where allowed and flagged otherwise. Revert to the prior projection if parity fails. Merchant feed acceptance is a separate check.

### SEO-16 — Measure Google outcomes without overstating causality

**Decision** — Maintain comparable cohorts and separate indexing, search performance and commerce outcomes.

**Owner and files** — `scripts/seo/gsc_inspect.py`, `scripts/seo/dtb_indexing_audit.py`, `scripts/seo/gsc_crawler_logs.py`, existing reports and Search Console property.

1. Preserve the 777-URL baseline and exact URL/ID mapping. Inspect the same cohort within API quotas and record inspection time, Google-selected canonical, last crawl and coverage state.
2. Segment Search Console page/query performance by brand, part number and category intent, device and country. Record impressions, clicks, CTR and position with identical date and aggregation settings.
3. Reconcile the historical 248/5 and 265/6 impression/click reports before comparing them. Track organic conversions and revenue through the commerce analytics owner.
4. Record release cohorts and stock, promotion, seasonality and search changes. Compare similar unchanged pages where feasible.

**Acceptance** — Every report has a date, scope, denominator and consistent dimensions. Report small samples as inconclusive. An indexing request, sitemap submission or rise in clicks does not guarantee a causal improvement.

### SEO-12 — Link verified schematic-to-part relationships

**Decision** — Add useful links only where exact compatibility exists.

**Owner and files** — `dtb-schematics` authoritative records and APIs, `dtb-catalog-platform` compatibility, `StorefrontRouteRenderer.php::render_product_relationship_links`, schematic and product detail React presentation.

1. Resolve stable schematic IDs and callouts to exact SKU or verified brand plus MPN through the owning services.
2. Render canonical product links on diagrams and relevant schematic links on product pages where the relationship is approved. Generic category links do not establish compatibility.
3. Leave ambiguous, missing and discontinued mappings for review. Never use request-time fuzzy matching to assert fitment.

**Acceptance** — Every added relationship matches an authoritative record and opens the intended product or diagram. Test ambiguous and missing matches. Remove only the new links if mapping quality fails.

### SEO-11 — Improve product differentiation with verified facts

**Decision** — Review candidates individually. The heuristic flagged 44 of 665 inspected products at similarity 0.90 or above. It removed identifiers and normalized numbers, so it can obscure real differences.

**Owner and files** — `products/` canonical catalog inputs, `dtb-catalog-platform` enrichment, `dtb-marketing/Seo/ProductSeoController.php` for metadata overrides, product detail presentation.

1. Reconcile candidate IDs with the current eligible product set. Prioritize demand, missing facts and user selection difficulty, preserving the sampled discovered/unknown distinction.
2. Verify manufacturer model, MPN, dimensions, fitment, included components and exclusions against official sources. Record evidence and distinguish unknown values.
3. Add useful visible facts and descriptive unique titles where needed. Avoid changing protected IDs, repeating keyword lists or requiring a word count.
4. Review near-identical variants for genuine user differences and canonical policy before proposing consolidation.

For example, a replacement-part page should identify the manufacturer part number, compatible tool models, relevant dimensions and what is included when those facts are verified. A tool page may need size, mechanism and included accessories. Use descriptive titles and summaries that distinguish the model and task. Review existing metadata overrides before introducing new ones. Avoid changing titles merely to satisfy a character-count rule.

**Acceptance** — Each changed record has source-backed facts, correct identity and editorial review. Compare a matched unchanged cohort where practical. Roll back inaccurate content from the recorded prior values. Similarity reduction alone is not success.

### SEO-08 — Expose useful public product specifications

**Decision** — Retain the local/public specification projection and check its breadth and privacy.

**Owner and files** — `dtb-catalog-platform/Domain/CatalogSpecificationPolicy.php::filter_rows` and `public_rows_from_meta`, `StorefrontRouteRenderer.php::render_product`, product detail React components.

1. Project only approved public specification rows, with escaped labels and values. Preserve units, model-specific differences and variation context.
2. Compare initial HTML and hydrated product content across simple, variable, parts and tools. Identify missing source facts for catalog review.
3. Test forbidden internal fields and empty specifications.

**Acceptance** — Approved values match the catalog, appear in the initial response and remain consistent after hydration. No internal data leaks or fabricated specifications. Revert the projection if private fields appear.

### SEO-02 — Make schematic details discoverable

**Decision** — Keep ordinary links from public schematic entry points and verify the whole published set.

**Owner and files** — `StorefrontRouteRenderer.php` methods `render_schematic` and route projections, `frontend/src/pages/SchematicsPage.jsx`, `frontend/src/hooks/useSchematicRouteState.js`, `frontend/src/components/schematics/ToolSelector.jsx`, schematic domain records.

1. Reconcile published schematic IDs with the public link projection. Confirm the landing page exposes real href destinations without requiring interaction.
2. Match the server and React destinations to the owning schematic route builder. Preserve model context and existing controls.
3. Crawl each destination and record missing, redirected and inaccessible links. Recheck raw and hydrated navigation.

**Acceptance** — Each eligible published schematic has a reachable canonical detail URL, or a documented exception. No unpublished record is exposed. Roll back the link projection if it exposes private or invalid records.

### SEO-03 — Preserve valid category pagination

**Decision** — Retain page-specific canonicals for real unfiltered category pages. Verify the full boundary contract.

**Owner and files** — `StorefrontRouteRenderer.php::render_taxonomy`, `taxonomy_products`, `taxonomy_pagination_policy`, `has_noncanonical_catalog_query`, `frontend/src/pages/ProductsCatalogPlatform.jsx`, `frontend/src/components/catalog/Pagination.jsx`.

1. Verify stable sort, page size, URL generation and distinct product IDs for page 1, page 2 and the last valid page.
2. Ensure server and React emit usable hrefs for previous/next pages and preserve the correct query context. Invalid or empty out-of-range pages must have an explicit response policy.
3. Test filtered and tracking variants separately so they do not inherit the clean page’s indexability accidentally.

**Acceptance** — Each supported clean page resolves directly to its own content and canonical, links work without JavaScript, and filters remain contained. Restore the prior pagination policy if tests reveal duplicate or private URLs.

### SEO-13 — Diagnose intermittent upstream failures

**Decision** — Investigate the recorded intermittent 502s on catalog/help paths. Stored Google crawls succeeded, so an active Googlebot outage is unproven.

**Owner and files** — Hosting, edge/cache configuration and PHP runtime observability. Relevant route implementation in `StorefrontRouteRenderer.php`.

1. Collect bounded, redacted samples with UTC timestamps, status, request correlation and upstream timing. Verify crawler client IP against current published ranges or DNS verification as appropriate.
2. Correlate edge, origin and PHP logs. Separate edge challenges, timeouts and application errors.
3. Fix the confirmed owner through its normal release or hosting process. Do not weaken security controls to make an audit pass.

**Acceptance** — Root cause has correlated evidence and representative responses recover without security regressions. If logs are unavailable, record the limit and retain monitoring. Restore the prior hosting configuration if a fix degrades service.

### SEO-14 — Optimize measured mobile experience

**Decision** — Measure by template and task before changing assets or rendering behavior.

**Owner and files** — Frontend product, catalog, brand and schematic pages, shared image components and owning styles. Use field data where available and lab traces to diagnose.

1. Record mobile field LCP, INP and CLS at the 75th percentile by available URL or origin scope. Good thresholds are 2.5 s, 200 ms and 0.1 respectively.
2. Diagnose the actual limiting resource or interaction. Consider responsive image sizes, reserved dimensions, priority for the main image, deferred offscreen media and reduced blocking work only where traces support them.
3. Test representative devices, keyboard operation, gallery interactions and layout stability. Avoid degrading product identification or checkout.

**Acceptance** — Document comparable before/after measurements and functionality. Missing field data is inconclusive. Revert changes that worsen experience or accessibility.

### SEO-10 — Make sitemap freshness truthful

**Decision** — Investigate significant changes and invalidation before modifying timestamps.

**Owner and files** — `SitemapUrlRepository.php::product_urls`, `guide_urls`, `SitemapService.php::register`, `invalidate_from_post`, `invalidate_from_term`, `document`, `build_document` and other owning invalidation hooks.

1. Trace product content, visibility, taxonomy, price and inventory write paths. Determine which change public page content and which already update the post modification timestamp.
2. Test cache invalidation for representative changes and deletes. Correct missing owner hooks only where a real stale sitemap is reproduced.
3. Emit lastmod only when the timestamp accurately represents a significant page change. Do not set all dates to the request time or introduce a competing sitemap.

**Acceptance** — Eligible canonical URLs remain accurate after representative changes, and dates change only when justified. Test cache expiry and invalidation. Roll back timestamp logic if it generates artificial freshness.

### SEO-18 — Verify internal product search

**Decision** — Audit exact-part search as a customer discovery task. Do not create an alternative search authority.

**Owner and files** — `dtb-catalog-platform/Infrastructure/CatalogProductRepository.php::find_ids`, `dtb-catalog-platform/Rest/CatalogProductsController.php`, active storefront search consumer.

1. Test exact SKU and verified MPN, punctuation, leading zeros, brand plus part number, variable parent and variation identity.
2. Inspect how results are ordered and which products are visible. Fix only reproducible failures using existing catalog query contracts.
3. Keep ambiguous results distinguishable and search URLs outside the indexable catalog inventory.

**Acceptance** — Known test identifiers return the correct public product or clearly report no match. No protected identity is normalized or exposed incorrectly. Roll back query changes that impair bounded performance or visibility.

### SEO-19 — Check feed and image consistency

**Decision** — Validate product surfaces where the corresponding feed or image data exists. Treat feed eligibility separately from organic indexing.

**Owner and files** — WooCommerce and catalog product data, `dtb-media` image ownership, Merchant Center feed owner, product schema projections.

1. Compare sampled feed IDs, item group IDs, MPN/GTIN, landing URLs, price, availability and image URLs against sellable variants and visible pages.
2. Verify public image response, correct model/variation, useful alt text and stable URLs. Avoid substituting a generic image for a distinct part.
3. Fix the authoritative field or adapter and verify feed refresh independently.

**Acceptance** — Sampled feed and page facts agree, media is accessible, and identity is stable. Record unavailable feed access as unverified. Restore the prior projection if a change affects unrelated products.

### SEO-20 — Connect useful guides to real tasks

**Decision** — Improve existing guides where they answer verified buying or repair questions. Avoid mass-producing landing pages.

**Owner and files** — `frontend/public/storefront-public-routes.json`, `StorefrontRouteRenderer.php` guide rendering, `SitemapUrlRepository.php::guide_urls`, `frontend/src/` guide presentation and editorial source.

1. Review guides for distinct purpose, author/source attribution and current technical facts.
2. Link to verified products, diagrams and relevant categories where helpful. Use real canonical destinations and reciprocal links where useful.
3. Test guide routes, sitemap membership and content consistency. Keep unsupported compatibility claims out of copy.

**Acceptance** — Reviewed guides resolve directly, answer a specific task and link to valid related resources. Track guide engagement and relevant search queries without promising ranking gains. Revert inaccurate editorial changes.

### SEO-17 — Earn relevant editorial references

**Decision** — Optional, evidence-led growth work. No backlink quotas or guaranteed ranking gains.

**Owner and files** — Marketing and `docs/marketing/` for approved editorial work.

1. Identify genuine manufacturer, trade education and repair resources where DTB can contribute verified expertise or a useful reference.
2. Review relevance, editorial independence and disclosure requirements. Avoid paid ranking links, link exchanges and manufactured anchor ratios.
3. Track referral quality and relevant search exposure separately.

**Acceptance** — Any outreach or publication has an approved business purpose and accurate content. Stop manipulative or low-value campaigns. No automatic link purchasing or disavowal.

### SEO-01 — Release reliability and PHP bootstrap

**Decision** — Retain release safeguards and monitor the historical incident. Escalate only with fresh failures.

**Owner and files** — Hosting and release workflow, `drywalltoolbox/wp/wp-content/mu-plugins/00-dtb-loader.php`, loaded MU modules, [remediation record](audits/2026-12-15-remediation.md).

1. Lint changed PHP and its bootstrap dependencies using the production-compatible PHP version. Check loader composition and expected artifact hashes before release.
2. After an authorized release, read back the deployed files and check representative public responses. Correlate fresh application and hosting errors with request IDs or timestamps and verified client IPs.
3. Retain the previous known-good release and documented rollback path. If a bootstrap failure recurs, restore through the existing deployment process and verify service recovery.

**Acceptance** — Lint and readback pass for the exact release, public routes return expected responses, and the observed log interval shows no related new parse errors. The historical 55 correlated responses alone do not prove request-level causation.

## 4. Decisions from the reference study

Numbers correspond to the numbered sources in the [reference review](audits/2026-12-15-search-reference-review.md). Google documentation establishes documented behavior and eligibility. Third-party observations can suggest tests and editorial ideas, but cannot establish a ranking weight or a DTB root cause.

| Study sources | DTB decision | Work |
| --- | --- | --- |
| 1, maintaining SEO | Adopt access, canonical, migration and Search Console checks. Do not manufacture update dates. | SEO-01, 07, 10, 15, 16 |
| 2, search generation | Use intent and context to organize content. No fixed ranking formula is known. | SEO-11, 16, 20 |
| 3, SEO.com | Use the technical checklist as leads. Reject its impact labels as measured DTB effects. | SEO-09, 14, 15 |
| 4 and 5, Backlinko | Adopt useful content and descriptive navigation. Treat correlations, word counts and link targets as unproven interventions. | SEO-11, 17, 20 |
| 6 and 7, ecommerce articles | Adopt clear categories, accurate product details and mobile usability. Reject generic prescriptions without catalog evidence. | SEO-04, 05, 08, 11, 14 |
| 8, 9 and 10, Google ranking guidance | Use relevance, trust and quality as principles. No site-wide score, guaranteed gain or exact factor weights are established. | SEO-11, 16, 17, 20 |
| 11, pagination | Adopt crawlable page URLs and consistent content. Investigate brand policy after proving distinct page content. | SEO-03, 05, 06 |
| 12, site structure | Adopt link paths through actual categories, brands and products. Measure from entry points. | SEO-02, 06, 12 |
| 13 and 14, ecommerce surfaces | Align product facts and assess eligible search appearances. Treat Merchant Center and organic results separately. | SEO-09, 19 |
| 15 and 18, URL design | Preserve stable URLs and contain filters. Avoid disruptive URL changes for keywords alone. | SEO-07, 15 |
| 16, large sitemaps | Keep the existing authority and verify inventory and freshness. Partition only if limits or measured operations require it. | SEO-10, 15 |
| 17, crawlable links | Use meaningful hrefs and test links without JavaScript and after hydration. | SEO-02, 05, 06, 12 |
| 19, developer guidance | Verify initial and rendered content, status and metadata together. | SEO-08, 09, 15 |
| 20, redirects | Use relevant permanent redirects for real moves. Test chains and unrelated routes. | SEO-07 |

### Recommendations to reject or defer

| Proposal or inference | Decision and reason |
| --- | --- |
| Fixed word counts, heading counts, keyword density, LSI lists or keyword meta tags | Reject as targets. Write accurate, complete content for the task. |
| Domain Authority or Domain Rating targets, link quotas, anchor ratios or IP diversity | Reject. Vendor scores and observed correlations do not establish Google weights. Avoid manipulative links. |
| CTR or dwell-time manipulation | Reject. Position and presentation influence clicks. Use CTR diagnostically with query and position context. |
| E-E-A-T score, topical page volume or social mentions as direct ranking levers | Reject the score or causal claim. Demonstrate real expertise, attribution and trustworthy product facts where useful. |
| Patents or leaked field names as proof of current ranking behavior | Treat as hypotheses. They do not establish use, direction or weight. |
| Automatic freshness dates, bulk rewrites or fabricated unique copy | Reject. Update material facts and preserve actual model differences. |
| Special AI markup or llms.txt as a Google indexing requirement | Reject the requirement. Maintain useful public HTML and ordinary search eligibility. Correct broken llms.txt links if maintained. |
| Blanket pagination indexing, robots changes or plugin deactivation | Defer until distinct content, link reachability, ownership and dependencies are verified. |
| Sitemap submission, valid schema or indexing requests as guaranteed indexing | Reject. These assist discovery or eligibility and do not compel selection. |

## 5. Verification and release procedure

### Local checks

Run focused checks from the repository root. These are suggested verification commands for the corresponding changes. Their presence here does not mean they were executed for this blueprint.

```powershell
php -l drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php
php scripts/seo/tests/brand-catalog-pagination.php
php scripts/seo/tests/taxonomy-pagination.php
php scripts/seo/tests/p1-routing.php
php scripts/seo/tests/specification-rendering.php
python -m unittest discover -s scripts/seo/tests -v
Push-Location frontend
npm run test:structured-data
node --experimental-loader ./tests/asset-loader.mjs --test ./tests/brand-catalog-pagination.test.js
Pop-Location
```

Use the repository’s configured Python environment where dependencies require it. Run frontend lint and the normal production build for frontend changes. Inspect build warnings and verify generated route artifacts through the established build checks. Add regression fixtures for each changed contract, including hidden products, empty results, alternate brand names, variable products and invalid routes.

### Read-only production verification

Use a new output directory and bounded requests. The audit’s normal crawl may seed from sitemap inventory, so its coverage must not be reported as an entry-point-only reachability proof. Use a separate bounded href traversal for SEO-06. A SiteGround challenge or inaccessible page is a recorded limitation.

```powershell
python scripts/seo/dtb_indexing_audit.py --quick --no-render --max-urls 100 --out scripts/reports/seo-quick-20261215-new
python scripts/seo/gsc_inspect.py --urls <public-url-list.txt> --out <new-inspection.json> --limit 20 --workers 1
```

Replace placeholders and choose unused output paths before running. The Search Console command uses the locally configured application-default credentials and the DTB property. Respect API quotas. The audit does not bypass edge protection and an unverified user-agent comparison is not evidence of Googlebot identity.

For each representative URL, record the request time, final status and redirect chain, canonical, robots meta and headers, title, visible primary content, ordinary links, and structured data. Compare initial HTML with a real hydrated page where accessible. Test page 1, 2 and the final page, a filtered URL, a missing record, a product variation and protected surfaces. Do not record authenticated page content in public reports.

### Release and recovery

1. Record changed files, local checks, release identity and previous known-good artifact. Keep unrelated work intact.
2. Publish through the owning backend and frontend release workflows only with authorization. For the brand grid, publish the compatible backend before the matching frontend. Handle hosting rules through the hosting owner.
3. Read back deployed PHP or hashes where the deployment system supports it. Verify deployed frontend asset identity and representative public responses. A successful build alone does not establish deployment.
4. Roll back the affected release or scoped routing rule if availability, authorization, canonical signals or product membership regress. Recheck after rollback.
5. Update the register with exact evidence, time and scope. Mark a change verified only when its stated acceptance criteria have been met. Record Google’s later observations separately.

## 6. Measurement and completion

| Measure | Definition | Interpretation |
| --- | --- | --- |
| Public reachability | Eligible canonical URLs reached from home through ordinary links divided by eligible URLs in the separately captured inventory | Report raw and rendered results, depth, missing reasons and crawl limits |
| Routing integrity | Tested public URLs with expected status, canonical, robots and sitemap membership divided by tested URLs | Break down by route class and retain failures |
| Product parity | Tested products and variations with matching authoritative, visible and structured facts divided by tested entities | Report missing data and mismatches separately |
| Google indexing | Stored inspection state and selected canonical for the same URL cohort | Separate unknown, discovered, crawled and indexed states. Do not extrapolate to all URLs |
| Organic visibility | Search Console impressions, clicks, CTR and position for comparable page and query cohorts | Segment brand, part number, category, device and country. Review demand and query mix |
| Business outcomes | Organic orders and revenue from the approved commerce analytics source | Account for attribution, stock, promotions and seasonality |
| Page experience | Field LCP, INP and CLS at the 75th percentile where available | Record scope and sample availability. Lab tests diagnose issues |

For each change, record its hypothesis, affected URLs, baseline, release identity, validation evidence, rollback and observed outcomes. Where practical compare similar unchanged pages. Allow for recrawling and normal variation. Mark low-volume results inconclusive.

The [implementation register](audits/2026-12-15-search-visibility-implementation-tracker.md) owns mutable status. This blueprint owns the proposed scope and acceptance criteria. Update either when source evidence changes. No result is considered deployed or indexed solely because it appears in this document.
