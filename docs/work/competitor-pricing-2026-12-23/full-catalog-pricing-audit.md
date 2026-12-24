# Full catalog pricing and data audit

Audit snapshot: 2026-12-24 UTC. Comparison baseline: `products/launch/official/dtb_official_catalog.csv` as directed by the user. The catalog file is the baseline for this audit; no claim is made that a second live WooCommerce read was performed in this run. Platinum rows were excluded from all comparison outputs.

## Coverage and decision summary

- Official source contains 1111 rows overall; 946 simple/variation rows remain after excluding 59 Platinum rows. 827 of the comparison rows are published; unpublished rows remain in the row-level register for completeness.
- All-Wall: 509 published exact-identity current-price candidates have numeric price gaps: 55 where DTB is higher, 238 where DTB is lower, 216 within one cent. The candidate population has title/MPN conflicts and pagination completeness caveats; API stock signals are not checkout verification.
- Al's current category snapshot: 159 published current listing-price candidates, with 87 DTB-higher, 43 DTB-lower, 29 within one cent. These joined on historical retailer identity and current category pages; classify as provisional until product-detail identity/pack confirmation.
- Al's detail pages: 29 published identity candidates, with 13 DTB-higher, 13 DTB-lower, 3 within one cent. The broader refresh stopped on HTTP 429; unvisited rows remain unknown.
- The Google benchmark export contains 418 product-level rows and is a historical, aggregated market benchmark, not a retailer's posted product price. 307 rows map unambiguously to the uploaded Merchant product export by MPN/brand; the report's Your price agrees within one cent with the feed price on 418 of 418 report rows. All non-exact join states are exposed in the reconciliation file. The separate brand report is aggregate-only and cannot resolve SKU pricing.
- Official source catalog fields: 0 blank brands, 0 blank MPNs and 946 blank GTINs among the 946 in-scope rows. 0 rows are flagged for duplicate MPN review. No GTIN or MPN is inferred in this audit.
- Merchant product export: 2131 feed items; 639 have blank brand, 639 have blank MPN, and 639 have at least one missing field. Exact normalized brand+MPN reconciliation maps 307 of the 418 benchmark product IDs to a unique non-Platinum official SKU.
- Duplicate identity signals: All-Wall has 15 duplicate brand+MPN groups, including 9 groups with different listed prices; two groups are conflicting-price cases in the official comparison cohort. The Merchant export has 571 duplicate brand+MPN groups; all 571 share one normalized product URL across different Merchant IDs and 0 have different sale prices. This is duplicate feed-item evidence, not yet a root-cause finding about source product records. Al's category crawl has no duplicate brand+retailer-ID group.
- Supplier MAP cross-check: the Columbia March 2026 PDF has 97 exact SKU/MPN matches and 36 listed codes without an exact in-scope row; the TapeTech 2025 MAPP workbook has 75 exact matches and 151 unmatched codes; the June 2026 PDF has 0 exact matches and 103 unmatched codes. Across exact matches, 0 differ by over one cent from the corresponding catalog MAP field. Current retailer observations with a populated catalog MAP fall 3 below, 139 within one cent of, and 70 above that reference. This is not a MAP violation conclusion.
- Supplier cost reconciliation found 1300 exact-SKU/compatible-brand cost rows from TSW and LEVEL5 references; 0 differ by more than one cent from the imported catalog Cost of goods field. See the record-level file for missing/dated differences; do not treat supplier cost as a competitor price.

## How to interpret the gaps

`current-published-price-gaps.csv` contains current dated public observations only. All-Wall exact-identity API prices are a stronger identity tier but have 31 title/MPN conflict reviews, two conflicting-price cases, 39 other review cases, 69 no-MPN competitor records and a 4,354 expected versus 4,352 unique retrieved discrepancy. Al's category matches are provisional because the URL/product was current but the identity link used archived identifiers. Al's detail candidates are the strongest Al's tier; only 62 pages were observed before 429.

For each record, `dtb_minus_source_usd` is official catalog effective price minus source price. Positive means DTB is above the observed competitor price. Values within one cent are treated as parity to avoid rounding noise. Rows with scheduled sales do not get a derived official price unless current runtime price was independently verified.

## Pricing issues by priority

1. **Use the 29 Al's detail-page identity candidates first for same-item pricing review.** Thirteen show DTB above Al's by more than one cent, thirteen show DTB below, and three are within one cent. These are posted-price observations; review packs, compatibility and availability before price action.
2. **Work the All-Wall exact-identity candidates with availability separated.** The 509 candidate gaps split 55 DTB-above, 238 DTB-below and 216 near parity. 31 title/MPN conflicts, two conflicting-price cases and API stock flags need attention. The collection is short two items versus its reported count, so gaps are not a complete All-Wall universe.
3. **Treat Al's category-only candidate gaps as provisional.** 159 currently priced category candidates split 87 DTB-above, 43 DTB-below and 29 near parity. Historical identifier joins make the 159 useful for triage, but not yet reliable as automatic price targets.
4. **Resolve feed identity gaps.** The Merchant export includes 639 records with both brand and MPN blank, 571 pairs of IDs on one product URL, and only 307 benchmark IDs with unique exact official MPN/brand joins. The official comparison catalog has no populated GTIN in its imported feed fields. These data problems explain many missing match/blank-brand conditions and should be fixed through the owned catalog/feed process.
5. **Keep historic price actions out of the current competitor baseline.** Prior Al's/CSR/Wall Tools price updates and September scrapes are source history, not current posted offers. The exact-matched March 2026 Columbia MAP and September 2025 TapeTech MAPP values agree with populated catalog MAP on exact matched rows; use the dated supplier documents as policy references only.

## Sources reconciled

The register includes current All-Wall API observations, current Al's category and detail observations, the September Al's archive, the Google benchmark, historic All-Wall/Al's source masters, old Al's/Wall Tools/CSR price update reports, market-research CSVs, supplier costs, and official catalog MAP/COGS fields where present. Every entry keeps source type, observed date, URL where available, identity tier and status. Historical “new price” reports are not current competitor prices; costs/MAP are not retailer quotes.

The complete working inputs are listed in `source-inventory.csv`; summary registers are derived outputs, not price authorities. `docs/work/competitor-pricing-2026-12-23/README.md` retains the collection methodology and retailer request limits.

## Data deliverables

- `full-source-price-evidence-register.csv` — all matched source records, including historical and review-only signals.
- `current-published-price-gaps.csv` — published current competitor observations with dollar/percent gaps and source tiers.
- `merchant-center-benchmark-reconciliation.csv` — Merchant product ID, feed, official catalog, benchmark and join status.
- `official-catalog-data-quality-issues.csv` — blank/duplicate identity, GTIN, and scheduled-sale flags.
- `duplicate-source-listings.csv` — duplicate brand+identifier groups with every member title, price, source ID and URL.
- `supplier-map-source-reconciliation.csv` — printed Columbia MAP codes and dated values joined only by exact normalized SKU/MPN.
- `competitor-vs-catalog-map.csv` — current price observations positioned against populated catalog MAP fields, without policy conclusions.
- `supplier-cost-source-reconciliation.csv` — supplier cost rows checked against imported catalog Cost of goods by exact SKU and compatible brand.

## Important limits

The uploaded Merchant product export has one product-level row per feed record; its `mpn` is not proof of exact package equivalence. Google benchmark values combine marketplace signals and are not direct price quotes. Earlier All-Wall, Al's, Wall Tools and CSR report files are older research snapshots or historical price-update inputs. No prices, GTINs, brands or catalog identifiers were changed. No repricing recommendation should use a provisional identity, stale input, expired scheduled sale, unmatched GTIN, or unverified availability as though it were a current same-product offer.
