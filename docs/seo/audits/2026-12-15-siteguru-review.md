# SiteGuru audit review

Reviewed the exports in `docs/seo/audits/siteguru/` against the current source, live MCP DTB catalog, deployed file readback and Search Console URL Inspection API on December 15, 2026.

## Current evidence

SiteGuru reports a health score of 92. The indexation CSV contains 781 rows, including 772 indexable, 5 blocked by headers and 4 canonicalized. Its Google-status column contains 540 unknown, 146 discovered but not indexed, 6 submitted and indexed, 1 crawled but not indexed and 88 blank. These are the audit's observations and do not describe a complete current Google index.

The canonical CSV contains 784 URLs. The exported sitemap contains 778 unique URLs and no parts-brand URLs. The exports therefore cover different populations. The sitemap file is an exported URL set, and its contents do not establish the current live sitemap index.

## Findings and decisions

| Priority | Finding | Status and action |
| --- | --- | --- |
| P1, policy unresolved | Four `/parts/brands/{slug}` URLs | The current SiteGuru crawl still reports `noindex` response headers. The earlier review recorded a backend/frontend correction and a successful Columbia live test, but this crawl does not verify the noindex headers were removed. Active route code and React policy treat clean brand routes as indexable, while `SitemapUrlRepository.php` and `docs/seo/sitemaps.md` still classify them as noindex selector pages excluded from the sitemap. Google’s stored records remain unknown for these paths. Reconcile the route and sitemap contract, then verify the deployed response. Do not infer resolution from the earlier implementation note. |
| Expected | `/repairs/start` excluded | Retain the exclusion for the intake workflow. The audit's fifth header warning is intentional. |
| Expected | Four TapeTech 81XXTT variant canonicals | All four point to the family page. Preserve this policy for shared diagrams. The title format was shortened in PHP and React and the new frontend bundle was read back from the server. |
| P1 | 454 pages reported without internal links | Server-rendered /products now emits bounded product pages and adjacent page links with page-specific canonicals. PHP was deployed and read back through MCP DTB. React alignment is built locally and awaits frontend publication. The full deployed crawl graph remains unverified. |
| P1 | Platinum 8-inch Corner Applicator reported as no response | Live WooCommerce confirms ID 37029, SKU PT-CA8, published and visible, with no noindex or canonical override. GSC reports discovered, currently not indexed, with no recorded successful crawl. The SiteGuru sitemap snapshot omits it. Public route and current live sitemap still need verification. No product identity change made. |
| P2 | Two internal catalogue redirects | The audit identifies `/catalogues/columbia` and `/catalogues/tapetech` linked from `/catalogues`. The route manifest still contains the unsuffixed links. Update them to the verified trailing-slash destinations and retest. |
| P2 | 34 page-speed warnings | Among 49 sampled URLs, 14 have CLS above 0.1 and all 49 have LCP above 2,500 ms. Local browser testing reproduced category layout shifts. Initial category presentation now uses the checked-in taxonomy while live metadata resolves. Two local retests improved; frontend publication and field validation remain pending. |
| P2 | 51 title, 7 description and 42 similar-content warnings | The counts come from SiteGuru's task list. Review affected URLs and actual content after the title deployment. Preserve exact product identifiers and avoid bulk rewrites based on similarity alone. |
| Investigate | `/products` | Search Console reports crawled but currently not indexed with a successful fetch. Review the rendered hub, linked inventory and distinct content. `/parts` currently returns unknown in the stored API; an earlier live test reported a soft 404. Recheck its live rendering. |
| Investigate | Backlink warning | SiteGuru reports a proprietary domain ranking of zero. This does not establish a Google penalty or justify disavowing links. Review relevant industry links and referral quality. |

## Source ownership

- `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php` owns server metadata, canonical policy and schematic titles.
- `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapUrlRepository.php` and `SitemapService.php` own sitemap eligibility and output.
- `frontend/src/components/schematics/SchematicViewerPage.jsx` and `frontend/src/utils/schematicSeoTitle.js` own hydrated schematic titles.
- `frontend/public/storefront-public-routes.json` contains the two catalogue links that need direct destinations.

## Verification boundaries

The public HTTP client received SiteGround challenge responses during this review. Their `noindex` headers do not establish the origin page's directives. MCP DTB file readback verifies deployed files, and the Columbia GSC live-test screenshot verifies that page's eligibility. The Inspection API reports stored index data and cannot run a live test. The initial review made no production changes. The subsequent deployment is recorded below.

## December 15 implementation and verification

- The live WooCommerce inventory contained 677 published products. Eight were verified hidden and explicitly noindex. The live unfiltered catalog reported 669 products across 27 pages of 25. A separate read of all 67 pages at 10 per page returned 669 unique IDs and slugs, including Platinum. All 668 product URLs in the SiteGuru sitemap snapshot matched this live catalog set. Platinum was the only live catalog URL absent from that snapshot. The API comparison does not prove a complete HTML link graph.
- The SiteGuru sitemap snapshot contained 668 product detail URLs after excluding the brand directory. Comparing normalized URLs with WooCommerce showed nine published products absent from the snapshot. Eight were the hidden products above. The ninth was Platinum 8-inch Corner Applicator. The snapshot is historical and the current sitemap response remains unverified.
- The server renderer now queries the same bounded catalog repository used by the storefront, renders product anchors and adjacent page links, and uses a self-canonical for valid unfiltered pages. Invalid and filtered URLs remain excluded. PHP syntax and standalone pagination regression tests passed.
- MCP DTB atomically deployed dtb-platform/Seo/StorefrontRouteRenderer.php. Readback matched the local normalized file exactly, with SHA-256 dbb113add763c256e9b15490e8a45bd773919fae6b1c1d5d5caf64895a7dbb2d. The previous version was backed up under 20261215-163808-pFX4xuPl. The /products page cache was purged.
- The React changes align catalog pagination canonicals and stabilize the initial category layout. The production build passed with an entrypoint-size warning. Frontend deployment remains pending.
- A local Edge test with captured live catalog responses measured layout-shift entries of 0.04736 and 0.13738 before the change on Replacement Parts and Automatic Taping Tools. A subsequent local run measured 0 and approximately 0.000024. These are single-run local observations with mocked ancillary requests and five captured product cards. They do not establish production or field CLS.
- SiteGround presented a robot challenge to the public browser. No complete live HTML crawl, deployed hydration comparison or current sitemap XML verification was possible from that session. After frontend publication, verify the first, second and last catalog pages and the Platinum product in GSC live test. Compare actual internal links against the current sitemap, then review field Core Web Vitals and stored indexing results.
