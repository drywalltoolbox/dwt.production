# Competitor pricing investigation

## Current full-catalog audit (December 24, 2026)

The latest audit uses `products/launch/official/dtb_official_catalog.csv`, as directed by the user. It covers 946 simple/variation rows after excluding the 59 Platinum rows, including unpublished rows for complete coverage; 827 are published. The earlier `wc-product-export.csv` and Platinum-inclusive comparison notes below are historical context and are superseded for current counts by `full-catalog-pricing-audit.md` and these outputs:

- `full-catalog-pricing-audit.md` — overall evidence, pricing gaps, data-quality findings and limits.
- `full-source-price-evidence-register.csv` — 15,000+ matched price observations from current, historical, benchmark, supplier and pricing-engine sources.
- `current-published-price-gaps.csv` — published current All-Wall and Al's observations with a numeric gap.
- `merchant-center-benchmark-reconciliation.csv` — Google benchmark IDs joined to Merchant feed and official catalog.
- `official-catalog-data-quality-issues.csv` — missing brand/MPN/GTIN and related feed/catalog issues.
- `duplicate-source-listings.csv` — duplicate brand/identifier groups with prices, IDs and URLs.
- `supplier-map-source-reconciliation.csv` and `supplier-cost-source-reconciliation.csv` — dated MAP and cost checks against exact imported SKU/MPN identities.
- `competitor-vs-catalog-map.csv` — current competitor observations against populated DTB MAP fields; this is a review aid, not a policy-violation finding.
- `source-inventory.csv` — local source-file inventory across the requested catalog, pricing-engine, reference and legacy-scraper locations.

All price gaps are `official catalog effective price - observed source price`; positive means DTB is higher. All-Wall contributes 509 published exact-identity candidates: 55 DTB-higher, 238 DTB-lower and 216 within one cent. Al's contributes 29 current detail-page candidates (13 higher, 13 lower, 3 near parity) and 159 provisional current category candidates (87 higher, 43 lower, 29 near parity). The Al's detail refresh stopped on HTTP 429, and the All-Wall API returned 4,352 unique IDs against 4,354 reported; neither absence nor completeness is inferred from those gaps.

The Merchant product export has 2,131 items; 639 have blank brand and MPN. There are 571 non-Platinum duplicate brand+MPN groups in the export, each represented by two Merchant IDs sharing one normalized product URL; none has different sale prices. The official in-scope catalog has 946 blank GTINs. These are identity/feed-quality findings, not competitor price observations. Google benchmark values remain aggregated benchmarks, not named-retailer posted prices.

`run_full_catalog_price_audit.py` recreates these derived reports without modifying the official catalog or WooCommerce.

## Al's detail refresh follow-up

`als_detail_refresh.py` creates a SKU-linked URL queue from the historical product archive, the selected-brand listing refresh, the sitemap, the Al's fallback pricing evidence, the old pricing-engine report, and explicitly review-only title leads. Current detail-page price, product SKU, maker label, title, currency, retrieval time, and conservative identity decisions are appended to `als-detail-refresh.jsonl`; `als-detail-refresh-progress.json` records the checkpoint. Only current exact identifier plus compatible manufacturer and noncontradictory title can produce a detail identity candidate. A current SKU is still not absolute proof of OEM equivalence, condition, or pack size. Third-party manufacturer labels remain review-only.

The queued run uses a single request stream, at least 15 seconds between requests, no retry, and stops on 403/429. `als-detail-refresh-queue.csv` records candidate URLs and discovery sources. `als-no-detail-candidate.csv` lists official rows for which no historical, sitemap, pricing-evidence, or title URL could be found. A title lead is discovery only. A second pass found 29 additional leads by locating manufacturer codes in current or archived listing titles; 386 of the 601 originally unrefreshed published rows still have no known candidate URL. Their absence is not proof that Al's does not sell them.

`apply_als_detail_results.py` merges completed detail observations into `official-vs-competitors-detail-audited.csv`. Run it again after each additional checkpoint; it never overwrites the official catalog. Rows not checked, non-USD or missing price, conflicting detail prices, and uncertain identities remain explicit and are not treated as validated price comparisons.

The December 24 detail refresh stopped on HTTP 429 at 01:48 UTC; no Retry-After was provided. It retained 62 successful product-page observations, producing 46 current detail identity candidates for rows previously unrefreshed and 17 review decisions (one page relates to two official rows). Of the 46, 30 DTB prices were over one cent above Al's, 13 more than one cent below, and three within one cent. The latest progress file records the specific limitation. The current 393-URL queue includes 62 completed URLs; the remainder were not checked, and 386 original unmatched/unrefreshed official rows still had no candidate URL after discovery. Do not infer product absence. The 429 response stopped the run without retries or alternate network access.

## December 24 follow-up: refreshed Al's categories and detailed validation

Al's was retried after cooldown with a single request stream. The public brand-category strategy collected 1,482 distinct listing URLs across 20 pages for TapeTech, TapeTech Parts, Columbia, Columbia Parts, USG Sheetrock, Dura-Stilts, Dura-Stilt Parts, and LEVEL5 Parts, with at least 15 seconds between requests and immediate stop on 403/429. No 403/429 occurred during that run. This selected-brand inventory is not a full 3,173-URL sitemap crawl. See `als-category-progress.json` and `als-category-observations.csv` for page scope, price text, and timestamps.

`join_als_category_legacy.py` joins a fresh category observation to the September archived product identity only when the product URL is the same and the legacy matcher finds a candidate. It rechecks current listing title and brand and flags divergent trailing numeric identifiers, but historical retailer SKU is not proof of the current manufacturer's identifier. `build_current_comparison.py` emits `official-vs-both-current-comparison.csv` with all 1,005 official simple/variation rows, including unpublished items and sets. The 881 published rows include 159 Al's current-price/historical-identifier candidates, 119 identity reviews, two detail-manufacturer conflict reviews, and 601 not refreshed or without an exact match. These are observations, not repricing instructions.

All-Wall validation sampled the 15 largest positive and 15 largest negative gaps against product detail pages. All 30 detail prices matched the API; 29 showed matching page MPNs without a trailing numeric title-code conflict, while `300040F` has title code `300040` and requires review. The combined comparison flags 31 published All-Wall title-versus-MPN code differences for review; a differing title code may be a retailer identifier and is not by itself proof of a product mismatch. After this conservative flag, 509 published rows remain exact identity candidates, 39 other rows need review, two have conflicting prices, and 300 have no exact identifier match. See `allwall-gap-detail-validation.csv` for the detail sample.

Six Al's detail pages were checked after the category crawl. Their detail and category prices agreed. For FFB9-7 and FFB9-8, the current detail manufacturer fields say NorthStar Parts and Porter Cable Parts despite Columbia-labeled category cards; both are manufacturer-conflict review rows in the combined comparison. The remaining sample still requires pack and product-identity review. See `als-detail-sample-validation.csv`.

The official catalog includes one scheduled sale (`FB-26-10`) ending October 29, 2026. The legacy matcher would select its populated sale price regardless of schedule. The combined file blanks its derived effective price and gap pending verification; a December 24 WooCommerce read showed the active price was $32.99, not the expired $29.99 sale. Other file snapshots retain their original legacy calculations and must be interpreted accordingly. No live prices were changed.

## Follow-up: official catalog and legacy data

The user directed this investigation to `products/launch/official/dtb_official_catalog.csv`, the live-imported official catalog, and the existing assets under `docs/catalog_prices`, `docs/pricing_engine`, `docs/reference/market-research`, `docs/reference/data`, and `docs/work/dtb_scraper/dtb`. The earlier use of the neighboring `wc-product-export.csv` is superseded. A field-by-field comparison by SKU found no differences between those two files for sale price, regular price, brand, publication status, or `_dtb_mpn` at the time of the follow-up; the official file remains the baseline.

`refresh_allwall_legacy.py` reuses the legacy SuiteCommerce parser against All-Wall's publicly accessible paginated Item Search endpoint. Its output and page-level completeness diagnostics are `allwall-api-current.csv`, `allwall-api-current.jsonl`, and `allwall-api-progress.json`. Items without a manufacturer MPN remain unmatchable by exact All-Wall MPN. API collection uses bounded pacing and stops on 403 or 429. Count completeness alone cannot establish that live pagination returned every product while the catalog changed.

`match_legacy_evidence.py` reuses the repository's manufacturer-scoped identity and variation-contradiction classifier. It includes all official simple and variation rows, including sets and nonpublished records, and retains publication status. `official-vs-competitors-full-catalog.csv` and `competitor-match-evidence.csv` distinguish current All-Wall observations from the 2026-09-10 archived Al's scrape. Both automatic matches remain candidates for checking pack, generation, and availability. Historical Al's prices are discovery evidence only and must not be used as current prices. Conflicting per-site prices remain unresolved.

The December 24 All-Wall run read all 44 next-linked pages and produced 4,352 distinct item IDs; the endpoint reported 4,354, a discrepancy of two. A separate split-page check also returned 98 rather than 100 items for the first 100 offsets and did not recover additional IDs. Of the retrieved records, 69 lack an extracted manufacturer MPN and three lack a parsed price. `count_complete` is therefore false; missing IDs and MPN-less rows are not declared absent products.

The comparison contains all 1,005 simple/variation catalog rows, 881 published. Of those 881, the legacy matching rules classify 540 as current All-Wall exact identity candidates, 39 as needing identity review, two as conflicting same-site prices, and 300 with no exact-identifier match. The archive provides 271 historical Al's exact identity candidates among published products, not current Al's quotes. Exact candidate status does not prove that both offers contain the same package or are currently orderable.

Among the 540 published All-Wall exact-identity candidates, 57 official effective prices are more than one cent higher, 265 are more than one cent lower, and 218 are within one cent. This is an unweighted count, not a sales or margin forecast. All-Wall's API marks 510 of these candidates OutOfStock, 29 InStock, and one has conflicting stock signals among candidate records; these are structured API values, not independently confirmed purchase-flow availability. Five product pages sampled after collection displayed the API prices and MPNs, including the 12-inch tie rod's title/MPN discrepancy. Review exact item and availability before using gaps.

The archived Al's and All-Wall JSONL files under `docs/work/dtb_scraper/dtb/reports/competitor-catalog/` contain 3,239 and 4,174 observations respectively from September 10, 2026. They are preserved, not overwritten. Al's returned 429 during the subsequent targeted sample; no alternate IP or third-party crawl was used to bypass it. The legacy matcher regression suite passed 22 tests on the follow-up. `create_competition_catalog.py` was not run because it excludes sets and deletes other reports as part of its normal output cleanup.

## Historical initial scope and timestamps (superseded for the current audit)

Research snapshot collected 2026-12-24 UTC. All-Wall public category pages were collected for TapeTech drywall tools, Columbia, and USG Sheetrock (479 distinct product URLs). This is not the competitor's full catalog. Al's public sitemap listed 3,173 URLs. Its sitemap and page requests do not prove complete catalog coverage.

The source catalog is `products/launch/official/wc-product-export.csv`, a local source snapshot, not current WooCommerce truth. Live WooCommerce reads, saved in `live-woocommerce-sku-lookups.json`, cover the 67 model-code candidates and were taken at the timestamp in that file. A second set of five WooCommerce reads was used for the Al's examples below. The supplied Google export is a historical 28-day benchmark and was used to guide the inquiry, not as a competitor price.

## All-Wall

`all-wall-live-model-comparison.csv` has 67 rows with one exact live DTB SKU, compatible brand text, and that full model code at the end of the All-Wall listing title. This is a conservative candidate match, not a guarantee of identical contents, generation, or sellability. Do not use embedded codes in kit and accessory titles: they yielded false matches. The category markup reported 44 PreOrder, 18 InStock, and 5 OutOfStock; these are structured-data signals, not verified cart availability.

Of the 67 comparisons, 64 prices were exactly equal, two were one cent higher at DTB (Columbia 7CFB and 8CFB), and one was $1 higher at DTB (90TT, $80 versus $79). For 90TT All-Wall's product page shows `MPN: 90T`, despite the listing title ending `90TT`; verify product identity before applying the difference. No automatic price action is warranted from this sample.

Six product pages were checked against their category prices (90TT, 07TT, CF25COMBO, 7CFB, XHTT, TTPSS), and all six showed the same price as the category snapshot. Product detail MPNs matched the title in the other five examples. Page prices and WooCommerce prices are timestamped observations and can change.

## Al's

The robots policy returned a 10-second crawl delay for GPTBot. `sample_als.py` used that interval and stopped after the server returned HTTP 429; do not resume until rate-limit conditions are resolved. Five pages returned observations, followed by one 429. `als-sitemap-match-candidates.csv` contains slug-derived leads only, including known false positives; it is not a price file or verified match list. `als-page-sample.csv` preserves the observations and error.

Five live DTB SKU reads were checked:

- CT103: DTB $129.30 versus Al's $251.06. Al's says Columbia Parts and title includes CT103. Check actual part and condition, source, and availability before relying on the gap.
- FA280: DTB $1.10 versus Al's $1.10. Al's page says NorthStar Parts even though the title references Columbia FA280: compatible/reference identity needs review.
- FA288: DTB $1.10, described as 1/4 × 3/4 inch; Al's $2.77 describes 1/4 × 1/2 inch and Porter Cable Parts. Not a valid direct comparison without resolving the discrepancy.
- FA227: DTB $1.10, described as a 6-32 × 1/4 inch flat slot; Al's $2.33 describes a #6 Belleville washer and TapeTech Parts. Not a valid direct comparison.
- CFB10: DTB $7.30 versus Al's $17.60; title specifies 5/16-18 × 3/4 inch thumb screw on both, while Al's identifies TapeTech Parts. Verify manufacturer/cross-reference and pack count first.

## Limitations and next steps

The competitor exports are limited to the collected pages and are not exhaustive. Search results, sitemap slugs, retailer SKUs and parts-compatibility references are discovery cues, not canonical identity. Validate manufacturer, exact model, size, included items, generation, package quantity, currency, advertised price and orderability on the product detail page. Classify identical manufacturer models separately from third-party compatible parts.

For expanded coverage, seek a permitted data feed/export or written access from each retailer; All-Wall's sitemap index pointed to a 404 during this run. Al's served 429 even at the advertised delay; honor that response. For Al's, a properly licensed data source or permission is preferable to repeated automated requests. Review live WooCommerce prices again immediately before decisions, and incorporate shipping, product costs, inventory and applicable supplier terms. This is a read-only snapshot; no store or competitor data was changed.
