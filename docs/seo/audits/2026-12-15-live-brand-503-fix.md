# Live brand-page 503 correction

**15 December 2026** · Backend correction deployed through MCP DTB. Google’s subsequent live test passed for the Columbia page.

## Evidence

- The user’s Search Console live test for the Columbia brand page reported a 5xx at 7:43:44 AM CST. The DTB platform log recorded an unavailable response for the same path and second.
- The catalog bootstrap skipped `BrandNormalizer`, `ProductMeta`, `CategoryNormalizer` and `CatalogProductRepository` on ordinary public brand and category requests. The SEO renderer relies on those classes. A missing brand normalizer prevents brand-taxonomy resolution, and missing catalog dependencies cause category rendering to return 503.
- The hosting log also recorded unavailable category responses with `parts_catalog_dependencies_missing`. The Columbia log used the generic `route_runtime_unavailable` reason, which does not identify its precise call site.
- The supplied Search Console sitemap screenshot shows successful processing of the sitemap index and five listed child sitemaps, with 778 discovered pages. This establishes sitemap processing at the displayed read dates.

## Google live retest

The user’s screenshots show a successful Google Inspection Tool smartphone fetch at 7:49:50 AM on 15 December. Crawling and indexing were allowed, and the declared canonical matched the Columbia brand URL. Google detected one valid breadcrumb item. The interface showed **Indexing requested**.

Google had not selected a canonical in the live test. Actual indexing, product-link coverage and agreement between initial HTML and the hydrated storefront remain unverified.

## Filtered category live test

The user’s live test of `/category/flat-boxes?brand=columbia-tools` at 7:52:42 AM showed crawl allowed and a successful fetch. Indexing was disallowed by a `noindex` robots meta tag, and the declared canonical was `/category/flat-boxes`.

This matches the deployed `has_noncanonical_catalog_query()` and `taxonomy_pagination_policy()` policy for filtered category URLs. The clean category URL is the next live test. The filtered URL should remain excluded unless a distinct, useful landing page is deliberately approved for indexing.

## Clean category live test and robots review

- The user’s 7:54 AM live test of `/category/flat-boxes` reported that the URL was available and could be indexed. The detected `BreadcrumbList` contained Home, Automatic Taping Tools, and Flat Boxes with matching URLs. This is a live eligibility test, and does not establish indexing.
- The filtered URL’s `noindex` and base canonical match `StorefrontRouteRenderer::has_noncanonical_catalog_query()` and `taxonomy_pagination_policy()`. React applies the corresponding filter policy in `ProductsCatalogPlatform.jsx`.
- MCP DTB returned `blog_public=1`. The live root `robots.txt` allows public crawling, excludes `/wp-admin/` and `/wp-json/` with explicit API exceptions, and declares the sitemap index. Google’s filtered-page test independently showed crawling allowed.
- A separate source-level risk remains for legacy `/products/brands/{brand}/categories/{category}` routes. The live `.htaccess` serves the static shell, whose initial robots meta is `noindex` and canonical points to the homepage. Normal category selector links instead use `/category/{slug}?brand={slug}`. Verify legacy link traffic and the category mapping before deciding whether a server redirect is appropriate. No Google indexing impact has been established for these legacy routes.
- The pagination, catalog bootstrap and current-build route contract tests passed locally. No robots directives were changed during this review.

## Correction and verification

`dtb-catalog-platform/bootstrap.php` now loads the same bounded catalog dependencies for public `/category/{slug}` and `/products/brands/{slug}` routes. The full catalog module remains unloaded for unrelated public routes.

- PHP syntax validation passed.
- The new `scripts/seo/tests/catalog-route-bootstrap.php` passed for brand, filtered category, parts brand, sitemap, homepage and brand-directory cases.
- The existing current-build route contract passed.
- MCP DTB readback matched local source. SHA-256 `2ad7fd03e20a1cee4082a6abc78ba658a0e5f029e9c11a0ccb47707e43bf5dff`.
- MCP backup `20261215-134727-LBahsLnA` provides the previous file. The SiteGround page-cache purge succeeded.

## Acceptance

The Columbia fetch passed in the user’s live retest. Inspect the rendered HTML and product links using **View tested page**, then repeat the live test for a category page. Check fresh platform logs if another fetch fails. Monitor the Google Index view for eventual indexing and Google-selected canonical.

To roll back, restore the bootstrap backup with a guarded write and purge the page cache. Keep the local correction in source control before the next backend deployment.
