# Brand pagination and discovery review

## Local implementation

The brand landing retains its category selector and now displays a paginated product grid. The PHP route renderer and the catalog API share the same exact brand taxonomy query, catalog visibility filter, 25-item page size, and stable menu-order/ID sorting. The API retains the existing brand filter as a fallback for older backend versions. Deploy the backend before the matching frontend build.

The All Products card now links to the brand's own product grid. It returns to page one and scrolls to the grid when selected from a later page.

The existing brand pagination robots and canonical policy remains unchanged. Review distinct rendered pages and live response metadata before considering a separate indexing-policy change. Google recommends self-referencing canonicals for genuine paginated sequences.

## Evidence

Read-only MCP DTB requests compared published taxonomy membership with the existing catalog projection. Counts below are the observed product IDs, not crawler reachability counts.

| Brand | Published taxonomy | Catalog projection | Taxonomy-only |
| --- | ---: | ---: | ---: |
| Dura-Stilts | 1 | 1 | 0 |
| LEVEL5 | 26 | 26 | 0 |
| Columbia Tools | 350 | 350 | 0 |
| Platinum Drywall Tools | 39 | 39 | 0 |
| SurPro | 8 | 8 | 0 |
| TapeTech | 241 | 233 | 8 |
| USG Sheetrock Tools | 12 | 12 | 0 |

WooCommerce readback identified all eight TapeTech differences as catalog-hidden. The catalog projection contained no IDs outside the corresponding published taxonomy in this comparison.

Fresh URL Inspection results for eight URLs are in `scripts/reports/seo-brand-reachability-20261215/gsc-inspection.json`. The homepage was indexed, three brand directory/landing URLs were discovered but not indexed, and four tested URLs were unknown to Google. These results do not establish the cause of indexing selection.

An isolated production webpack build completed with an existing 1.19 MiB entrypoint warning. PHP syntax, pagination checks, frontend lint, and structured-data tests passed. A local Playwright preview used sampled MCP data and mock responses to verify a visible grid, a page-two anchor, distinct page-two product links, the All Products destination, and no browser errors. It does not verify deployed WordPress responses.

## Verification limits

Direct HTTP and normal Edge navigation encountered the SiteGround challenge. The bounded public audit produced no usable crawl graph. The saved report in `scripts/reports/seo-brand-reachability-20261215/` records this limitation. MCP catalog membership is not proof of homepage-to-product link reachability. Verify raw HTML, hydrated links, page membership, canonical and robots metadata after deployment using an authorized environment with public-page access.

Production was not changed during this review. No indexing improvement has yet been measured.
