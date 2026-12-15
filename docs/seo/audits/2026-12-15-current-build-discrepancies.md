# Current Build Search Visibility Discrepancies

**Source review** — 15 December 2026  
**Scope** — Active PHP, React and tracked Apache routing. Findings describe source behavior. Production parity and Google impact remain unverified unless explicitly recorded.

## Highest-value findings

| Rank | Finding | Evidence and likely effect | Action |
| --- | --- | --- | --- |
| 1 | Brand listing links disagree | Confirmed in source. PHP `brand_category_links()` emits `/products?brand=…` for All Products. React `ProductsCategorySelector` points to the brand’s own grid. The PHP route treats the filtered catalog URL as noindex and canonicalizes it to the clean catalog. | Align the server link with the resolved brand grid, retaining the existing public term identity. Test direct HTML and hydrated hrefs for every published brand. SEO-05 and SEO-04. |
| 2 | Filtered category HTML describes a different product set | Confirmed in source. `render_taxonomy()` calls `taxonomy_products()` for the category without passing the `brand` query. React parses the brand filter and requests it from the catalog. PHP pagination also constructs links without that filter. | Reproduce with a category and brand pair. Reuse the catalog’s filtered query contract for the server projection and preserve filters in pagination, or choose a verified equivalent route. Retain noindex for arbitrary filters. SEO-15 and SEO-05. |
| 3 | Sitemap and product canonical rules can disagree | Conditional source conflict. `SitemapUrlRepository::product_urls()` always emits the product slug. `render_product()` supports `_dtb_seo_canonical` overrides. A populated, different valid override can leave the old URL in the sitemap. | Read the actual override population and destination status before changing inventory. Include only the intended eligible canonical and test redirects, robots and sitemap membership together. SEO-15. |
| 4 | Sitemap and catalog visibility use different exclusions | Conditional source conflict. Sitemap `product_query()` excludes `exclude-from-search`; catalog `find_ids()` excludes `exclude-from-catalog` and conditionally search exclusions. The sets can differ by WooCommerce visibility setting. | Compare actual IDs by visibility state and intended public eligibility. Align the sitemap with explicit indexing policy without exposing hidden items. SEO-15. |
| 5 | Parts brand routes can change meaning after hydration | Confirmed conditional source behavior. PHP renders `/parts/brands/{term}` as a parts listing. For recognized schematic brands, `Parts.jsx` navigates to `/parts?schematic_brand=…`, and `SchematicsPage` uses the base canonical with noindex for query URLs. | Check actual public links and route intent for each recognized brand. Decide whether the route is a parts listing or schematic selector and align both renderers. Preserve direct product discovery and avoid blanket indexing. SEO-02 and SEO-15. |

These are source discrepancies or conditional risks. Their frequency, production deployment state and effect on Google selection have not been established. The first two are reproducible implementation differences and merit focused fixes and tests.

## Source and verification details

All PHP paths below are under `drywalltoolbox/wp/wp-content/mu-plugins/`.

### Brand All Products

- `dtb-platform/Seo/StorefrontRouteRenderer.php` lines 815–841 builds the server link. The same renderer marks catalog queries with a brand parameter noncanonical through `has_noncanonical_catalog_query()`.
- `frontend/src/components/catalog/ProductsCategorySelector.jsx` builds the brand-grid anchor. `frontend/src/pages/ProductsCatalogPlatform.jsx` renders the grid.
- Test the actual anchor before JavaScript and after hydration, including brand terms with aliases. Confirm the destination is a public 200 and the intended grid is reachable. The fragment scrolls to the grid in the client.

### Filtered categories

- `StorefrontRouteRenderer.php` lines 675–705, 748–800 and 978–1081 select category products and construct pagination. The category query sets the category but does not consume a brand filter.
- `frontend/src/utils/catalogFacets.js` builds `/category/{slug}?brand={brand}`. `frontend/src/pages/ProductsCatalogPlatform.jsx` parses catalog query state and supplies it to the catalog product hook.
- Compare ordered product IDs for an actual brand/category pair and page two. Check query preservation, raw and hydrated canonicals, noindex headers and empty results. Do not assume Google indexes filtered URLs.

### Sitemap eligibility

- `dtb-platform/Seo/SitemapUrlRepository.php` lines 146–166 and 471–505 emit slug URLs and apply the search visibility exclusion.
- `dtb-platform/Seo/StorefrontRouteRenderer.php` lines 87–100 accepts same-origin canonical overrides and a noindex flag.
- `dtb-catalog-platform/Infrastructure/CatalogProductRepository.php` lines 386–405 applies catalog visibility and conditional search visibility.
- Compare published IDs, visibility, noindex and canonical overrides with the actual sitemap. A difference in code does not prove any current product is affected. Preserve legitimate search-only or catalog-only business decisions.

### Parts brand intent

- `StorefrontRouteRenderer.php` `taxonomy_route()` and `render_taxonomy()` handle the server listing.
- `frontend/src/pages/Parts.jsx` redirects recognized brands to query-based schematic state. `frontend/src/data/schematicBrands.js` owns recognized IDs and aliases. `frontend/src/pages/SchematicsPage.jsx` sets the query-page policy.
- Compare direct and hydrated behavior for actual linked brand URLs, including unrecognized brands and `all=1`. Determine the intended landing before changing routing or indexing.

## Existing routing and reachability

- The tracked `drywalltoolbox/.htaccess` and sitemap now use `/catalogues/` as the catalogue hub destination. The slash redirect is present in source. Live hosting configuration was not inspected in this review.
- A homepage projection of 12 products and up to 18 category/brand links does not prove all products are linked. Traverse ordinary hrefs from the homepage separately from sitemap enumeration, then compare inventories. Record missing reasons and limits.
- Verify the explicit legacy alias rules before the generic product redirect in `drywalltoolbox/.htaccess`. The local redirect contract test checks rule structure, not the deployed Apache response.

## Validation performed

The PHP brand-query, taxonomy-pagination, catalogue-sitemap and specification-rendering checks passed. The frontend brand-pagination test passed both cases. The Python audit suite passed 15 tests with one optional Chromium test skipped, using the repository virtual environment. These tests do not cover all discrepancies above.

A normal read-only HTTP request to `/products/brands` returned a SiteGround challenge with HTTP 202. The probe stopped at that response. No live HTML, crawler graph or production deployment was verified. No Firecrawl calls were made.

## Next work

1. Add regression cases for the server All Products destination and filtered-category product membership and pagination.
2. Inspect actual sitemap eligibility differences and canonical overrides through authorized read-only catalog access.
3. Resolve the parts-brand route intent, then compare raw and hydrated output for representative routes.
4. When normal public HTML access is available, measure actual linked paths and compare the same URLs with Search Console evidence.
5. Keep production changes within the existing release and hosting ownership boundaries. Record readback and rollback evidence after any authorized release.
