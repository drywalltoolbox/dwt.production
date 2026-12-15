# Production SEO validation for release #218

**15 December 2026** · Targeted checks following the frontend publication and backend deployment.

## Results

| Check | Result | Evidence |
| --- | --- | --- |
| Frontend release | Passed | [Run #218](https://github.com/drywalltoolbox/dwt.production/actions/runs/49546357382) completed successfully, including deployed hashes and public-root verification. |
| Live catalog brand filter | Fixed and retested | The live REST controller and repository lacked the `brand_term` implementation. Before correction, Columbia, TapeTech and an invalid brand all returned the same 669 products. After correction, Columbia returned 350, TapeTech 233 and the invalid brand zero. These are current API totals, not unique catalog-wide counts. |
| Filtered category | Passed for sample | Columbia plus `flat-boxes` returned four products, with an empty second page. Sampled Columbia and TapeTech pages one and two returned distinct IDs. This checks the API boundary, not the rendered page. |
| Public HTML and hydration | Blocked | The HTTP audit received a SiteGround CAPTCHA response. An ordinary Edge navigation also received HTTP 202. No storefront HTML, rendered links, canonical or robots parity was verified through those clients. The audit's missing-sitemap warnings reflect incomplete access. |
| Search Console | Sample checked | URL Inspection returned 15 successful stored results. Two were indexed, six discovered but not indexed and seven unknown. This targeted sample cannot estimate site-wide status. Four of 13 URLs also present in the earlier inventory changed between discovered and unknown. No post-release crawl or indexing gain was established. |
| Search performance | Baseline only | Site Kit reported 323 impressions and 6 clicks for 17 November through 14 December. The period predates release #218 and cannot measure its impact. |

## Additional backend deployment

The validation exposed two missing live dependencies. Both were deployed through MCP DTB with expected-hash protection, read back against local source and followed by a successful global page-cache purge.

| File under `dtb-catalog-platform/` | Readback SHA-256 | Backup ID |
| --- | --- | --- |
| `Infrastructure/CatalogProductRepository.php` | `79f3c88d6d7beabb4b24cfa5e359e7a4a07faf19ef259523058cfbb6b30baec7` | `20261215-132342-5PUEJisW` |
| `Rest/CatalogProductsController.php` | `9c83fc5d78e7ecf7d1870fb3b05b37214e6e3d04ab636db7ea70d157013500bf` | `20261215-132350-iI985wra` |

PHP lint and focused brand, REST forwarding and route tests passed. The Python suite passed 15 tests with one optional browser test skipped. Rollback should restore the controller before the repository using guarded writes, then purge the page cache.

## Evidence and remaining checks

Local reports are in `scripts/reports/seo-release-validation-20261215T131949Z/`, including before/after catalog responses, URL Inspection results and HTTP/browser limitations. Search Console returns Google's stored inspection data and does not perform a live rendering test.

When approved public HTML access is available, compare initial HTML and hydrated DOM for brand pages, page two, filtered categories and parts-brand routes. Check canonical, robots, actual product IDs and links. Traverse linked pages from the homepage and compare with sitemap inventory. Recheck the same Search Console cohort after Google has had an opportunity to recrawl.
