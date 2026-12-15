# Search visibility post-release verification

## Scope and evidence

The audit preserves the existing robots policy. Search Console URL Inspection reports Google's stored index data. It does not perform a live test or request indexing. The user’s separate live tests confirmed eligibility for the clean Flat Boxes category and Columbia brand page.

## Confirmed routing correction

Legacy `/products/brands/{brand}/categories/{category}` paths previously served the generic static shell. Its initial robots directive was `noindex` and its canonical pointed to the homepage. The hydrated route assigned the brand landing canonical. Current navigation uses `/category/{slug}?brand={slug}` for category pages, while legacy routes retain display-category filter semantics.

The Apache rule now sends these legacy paths to the WordPress storefront handler. The handler issues a 301 to `/products?brand=…&display_category=…`, preserving supported search, filter, sorting and pagination parameters. It encodes query values and retains the path's brand and display category. The destination remains a filtered, non-indexable view under the existing policy.

The following files were deployed through MCP DTB and read back. The SiteGround page-cache purge succeeded.

| File | Live SHA-256 |
| --- | --- |
| `dtb-platform/Seo/StorefrontRouteRenderer.php` | `49181812eeb49437db1f218449c4f2a36587cbfa84c09d232d86be2bff4b503c` |
| `.htaccess` | `2da87bf42aef23f6aae61630c3a1e669e990ac45beb20a56f89d1db694e4343e` |

Previous live hashes were `031d2a2875d967459ca16d13a053ae54a0cf79a5dfb0ac700c0d09ce119e5387` and `4f5a35615ac40691de55015549ed7a8fb64cc30812b3a2c7e8d3480d64dd71f6` respectively. Rollback requires restoring both pre-change files through guarded writes and purging the page cache. The tracked `frontend/.htaccess` contains the same rule for future frontend releases.

Local PHP syntax, legacy GET/HEAD mapping and query-encoding tests, pagination tests, bootstrap tests and current-build routing contracts passed. Public HTTP requests returned a SiteGround 202 challenge, so the actual edge 301 and destination response remain unverified. File readback proves deployment of the configuration, not the public response.

## Catalog link projection

[Live taxonomy projection](2026-12-15/live-taxonomy-projection-20261215.json) used the first-party catalog API with the category and brand-term parameters, page size 25 and popular sort used by the PHP renderer. The 37 taxonomy routes required 87 API pages and returned 669 distinct product destinations. All 665 product URLs in the saved sitemap cohort appeared in this projection. The cohort is historical and does not establish the current sitemap inventory.

The source projects up to 18 categories and 18 brands from the home and Products pages. The projected entry taxonomy routes and their pagination covered 669 products. This is a source-derived graph, not an observed HTML crawl. SiteGround prevented independent verification of the actual entry links, response statuses and rendered pagination.

[Filtered catalog parity](2026-12-15/filtered-catalog-parity-20261215.json) compared eight live category/brand API combinations with the intersection of their individual projections. All eight matched by product ID. This does not verify browser rendering or Google’s rendered DOM.

## Search Console outcomes

All 777 URLs in the saved cohort returned successful inspection responses. The [comparison](2026-12-15/gsc-post-release-summary-20261215.json) contains the full transition counts. The raw results are in [part one](2026-12-15/gsc-post-release-20261215.jsonl) and [part two](2026-12-15/gsc-post-release-part2-20261215.jsonl).

| Stored Google status | Prior | Current |
| --- | ---: | ---: |
| Discovered, currently not indexed | 449 | 432 |
| URL unknown to Google | 322 | 337 |
| Submitted and indexed | 4 | 7 |
| Crawled, currently not indexed | 1 | 1 |
| Excluded by noindex | 1 | 0 |

Google reported a last crawl for only eight URLs. Their latest crawl was 15 December at 13:54 UTC, before the legacy routing change. The seven indexed URLs include the homepage, three categories, the help page, Columbia’s brand page and one product. These results do not establish an indexing gain from the latest fix. Google canonical information was available for eight URLs, with no mismatches in that subset.

## Search performance

The Search Analytics API returned 219 impressions and 6 clicks for 15 November through 12 December, compared with 6 impressions and 0 clicks for the preceding 28 days. These are finalized web results aggregated by property. The volume is too small to attribute changes to a release. [Property totals](2026-12-15/gsc-search-performance-20261215.json) and [page breakdown](2026-12-15/gsc-search-pages-20261215.json) retain the evidence.

## Remaining work

- Verify the legacy 301 and destination using authorized public access. Keep the current robots policy.
- Verify raw and hydrated entry links and pagination with an unchallenged, authorized crawl. The catalog projection alone cannot establish Google’s actual path.
- Review Page Indexing and Manual Actions in Search Console, and compare page/query impressions after recrawls. The inspection API does not provide those reports or a live test.
- For products still awaiting selection, review distinct model facts and exact part identity against manufacturer sources. The current evidence does not establish a site-wide content defect or justify mass rewriting.
