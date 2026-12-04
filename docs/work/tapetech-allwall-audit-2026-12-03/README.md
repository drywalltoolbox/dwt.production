# TapeTech All-Wall Coverage, Normalization, and Production Configuration Audit

Captured 2026-12-04. Audit and local official-catalog normalization of All-Wall's TapeTech parts reference, DTB's catalog and schematic sources, and authenticated live DTB schematic/WooCommerce readbacks. No production WooCommerce or schematic records were changed.

## Identity rule

The supplied All-Wall example shows BAN003-TT as the TapeTech MPN and 19314 as All-Wall's retailer SKU. **All-Wall SKU/item IDs are discarded and are not captured, compared, or used.** Match the All-Wall manufacturer MPN to the DTB official catalog SKU. Exact text matches are distinguished from case/separator-normalized candidates.

The example establishes the intended identity mapping: All-Wall MPN BAN003-TT should be looked up as DTB SKU BAN003-TT. The current local official CSV contains no BAN003-TT part row, and live WooCommerce has no exact-SKU product record for it. All-Wall lists it at $3.99 as “TapeTech MudDog Cutter Blade Adapter BAN003-TT”; its retailer SKU is excluded. This is a concrete catalog-coverage gap, not a reason to reuse the retailer SKU.

## Findings

All-Wall links 20 parts categories. The scrape found 1,421 category listing rows and 884 unique TapeTech MPNs before filtering non-individual products. All-Wall's Style facets mark 40 MPNs as kits; product names identify three additional kits, leaving **841 individual-part MPNs** and 43 kits/bundled offers excluded from individual-part counts. Mere placement in the “Parts Kits” category is not enough to exclude a product; individually sold parts in that category remain included. The master list displays 629 mixed-brand products, including 626 TapeTech listings across 625 distinct MPNs. The Old Style category currently returns no listings. None of the 20 pages contains schematic PDF links or schematic text; the pages are a parts assortment and category coverage reference, not schematic documents. [All-Wall TapeTech parts](https://www.all-wall.com/parts/tapetech-taping-tools-parts) · [All-Wall Parts Master List](https://www.all-wall.com/parts/tapetech-taping-tools-parts/TapeTech-Taping-Tools-Parts-Master-List)

The current local official CSV contains 322 TapeTech products: 215 parts, 97 tools, and 10 toolsets. Comparing the 841 individual All-Wall MPNs with official part SKUs produced:

| MPN-to-DTB-SKU outcome | Parts |
| --- | ---: |
| Exact text match | 170 |
| Separator-normalized candidate (T-032 -> T032) | 1 |
| No official part SKU match | 670 |

Conversely, 171 of 215 DTB parts have an All-Wall individual-part MPN candidate; 44 do not. Of the 171 matches, 170 are exact and one is the unresolved separator-only candidate T-032/T032. Treating that candidate as unconfirmed leaves 671 All-Wall individual MPNs without a confirmed exact DTB SKU. The one candidate is not silently normalized into an identity match. All 884 MPNs, all 841 individual All-Wall parts, all 43 excluded kits/bundled offers, and all 215 DTB part rows have review coverage in the generated files.

The official CSV has 215 TapeTech part rows. SKU 709007 was named as a 6-pack, while All-Wall lists the exact MPN as an individual 5/16-24 hex nut. At the user's direction, the CSV now presents SKU 709007 as one individual nut at All-Wall's listed $0.99; its pack-specific copy and unsupported 72TT/73TT compatibility claim were removed. The existing configured tool SKU relationships remain unchanged. The catalog now has 215 apparent individual-part offers. Among the 841 All-Wall individual MPNs, 170 have exact DTB SKUs and one has an unresolved separator-only candidate. The remaining 670 MPNs have no official part SKU match.

The 670 All-Wall MPNs without any current DTB part SKU are coverage-review rows, not an automatic import list; verify current manufacturer status and schematic/tool applicability before adding them. The user-supplied BAN003-TT example is one concrete gap: All-Wall MPN BAN003-TT has no corresponding official CSV part SKU or live WooCommerce SKU today.

For the 170 exact individual matches, the local CSV Name now matches the All-Wall display name and Regular price matches the All-Wall listed price; existing Sale price values were cleared so DTB does not apply an additional markdown. One separator-only candidate remains unchanged. All-Wall stock observations were not copied: local stock fields remain unchanged and Veeqo remains inventory authority. DTB categories/tags and tool compatibility remain as configured; All-Wall's retailer category labels are retained in the crosswalk rather than treated as DTB taxonomy or fitment proof.

The authenticated WooCommerce snapshot was taken before this local normalization. It still matches the unchanged DTB categories, tags, brand terms, stock status, and stock quantities for all 215 part SKUs; image URL lists match for 210 and the other five have the same ordered filenames in different directories. The local CSV now intentionally differs from that snapshot on Name and Regular price for 170 rows, and on Sale price for 166 rows. This is evidence of the local source/runtime difference after editing; it does not mean production was updated. Image bytes were not downloaded or hashed.

The 18 non-empty All-Wall individual-part categories are mapped side by side to matched DTB parts, commerce categories/category keys, and configured compatible-tool SKUs. The individual-part organizer has 1,572 rows: 337 exact MPN-to-schematic-callout matches, one separator-normalized callout candidate, 37 additional MPNs with DTB configured tool links but no flattened callout, and 466 with neither an official callout nor a DTB tool relationship. Of the 338 MPNs with schematic callout coverage, 126 also have a DTB part SKU; 212 have callouts but no catalog SKU. All 841 individual MPNs remain represented, including unassigned rows. The separate DTB tool/schematic matrix includes all 215 official parts, grouped by compatible tool and callout where available. DTB's canonical compatible-tool metadata is the fitment source; a retailer category or schematic callout alone does not prove fitment.

The live schematic API still exposes only 11 TapeTech records (14 pages); two MaxxBox/EHC pages have no part references or hotspots. Local official source material includes 75 saved PDFs and a 124-row source manifest. The coverage table and resource crosswalk show missing or partial current records by family. The All-Wall pages do not fill that schematic evidence gap.

## Full schematic and family coverage

The All-Wall category table in this package records each linked family, TapeTech listing count, and live schematic coverage assessment. Notable gaps include 07TT, EZ models, PAHC, MudRunner, angle boxes, compound tubes, continuous-flow tools, MudDog, 15TTE corner roller, 81-TT handles, and 2- and 3-inch nail spotters. See tapetech_official_schematic_resource_coverage.csv for local official drawing availability and production-schematic-catalog.csv / production-schematic-part-references.csv for live coverage.

DTB has 1,286 TapeTech part occurrences in 24 flattened local schematic source files. The authenticated live API read returned 280 reference occurrences and 242 distinct normalized codes across current TapeTech schematics. Code-normalized overlaps are review candidates, not permission to alter protected SKU/MPN identity or assert fitment.

## Evidence and scope

Live WooCommerce reads returned 254 local base-product SKU matches among 255 broad TapeTech search results, plus exact reads for all 68 variations. This all-product readback compared previously audited schematic/product metadata across the broader TapeTech catalog. The detailed field-by-field name/taxonomy/price/stock/media comparison in this audit covers all 215 part rows.

This comparison reads the current working-tree products/launch/official/dtb_official_catalog.csv. That file had unrelated pre-existing changes before this task. This task changed only 170 exact-MPN TapeTech individual-part rows: their Name and Regular price, their Sale price fields, and SKU 709007's single-item quantity copy. It did not change SKU/MPN/GTIN, categories, tags, stock, compatibility, images, or any non-TapeTech rows. The live WooCommerce readback predates these local changes; no production product, catalog, schematic, or media data was changed.

## Files

- allwall_category_coverage.csv: 20 linked pages with product counts and schematic/PDF inspection.
- allwall_tapetech_category_listings.csv: 1,421 category listing rows; repeated category membership is preserved, and retailer SKU/item IDs are absent.
- allwall_tapetech_parts_inventory.csv: 884 unique MPNs with All-Wall names, descriptions, Style classification, category membership, current prices, stock observations, image URLs, and DTB candidate data.
- allwall_official_catalog_part_crosswalk.csv: one row per individual All-Wall MPN, joined to DTB official SKU and local/live name, taxonomy, price, stock, image, tool, and schematic fields.
- allwall_non_individual_products.csv: the 43 kit/bundled offers excluded from individual-part totals.
- allwall_all_products_crosswalk.csv: full crosswalk including individual parts and excluded kits/bundled offers.
- allwall_mpns_missing_from_official_catalog.csv: the 670 individual MPNs with no current official part SKU match.
- allwall_individual_parts_missing_single_part_offer.csv: the 670 All-Wall individual MPNs with no exact DTB single-part SKU offer.
- official_catalog_multi_pack_part_rows.csv: DTB part rows whose name identifies a kit, pack, or set; empty after the 709007 offer description was normalized to an individual nut.
- tapetech_official_catalog_normalization_changes.csv: field-level before/after manifest for the local catalog edits made from exact individual All-Wall MPN matches.
- tapetech_official_catalog_normalization_summary.json: counts, field scope, and exclusions for the local normalization.
- scripts/catalog/apply_tapetech_allwall_normalization.py: repeatable, bounded transformation that updates only exact individual-part MPN-to-SKU matches.
- allwall_mpn_normalized_identity_candidates.csv: the one separator-only identity candidate for manual verification.
- official_parts_missing_from_allwall_reference.csv: the 44 current official parts without an All-Wall MPN match.
- official_catalog_parts_full_comparison.csv: all 215 official DTB parts compared against All-Wall and exact-SKU live data.
- official_catalog_parts_live_differences.csv: part rows with a local/live difference in the audited fields.
- allwall_to_dtb_taxonomy_crosswalk.csv: All-Wall families cross-referenced to matched DTB taxonomy and tool keys.
- allwall_parts_by_schematic_tool.csv: the 841 individual MPNs organized by official schematic/tool evidence, configured DTB tool links, or explicit unmapped status.
- tapetech_part_tool_schematic_matrix.csv: catalog parts organized by configured compatible tool and schematic source callouts.
- dtb_tapetech_parts_review.csv: reverse review of all 215 local parts against All-Wall and flattened schematic candidates.
- tapetech_official_schematic_resource_coverage.csv: 124 official resource manifest rows and local structured-source matching.
- production-schematic-catalog.csv and production-schematic-part-references.csv: authenticated live schematic records and every returned reference.
- production-woocommerce-products.json, production-woocommerce-taxonomies.json, production-woocommerce-media.json, production-woocommerce-variations.json: read-only production evidence used in comparisons.
- audit-summary.json, production-readback-summary.json, and full-catalog-comparison-summary.json: machine-readable counts and provenance.
- scripts/catalog/audit_tapetech_allwall_reference.py and scripts/catalog/compare_tapetech_allwall_catalog.py: bounded read-only scraper and offline comparison/grouper; outputs stay in this package.

## Configuration direction

1. Keep the manufacturer MPN as the DTB catalog SKU. Disregard All-Wall retailer SKU/item IDs entirely. The 170 exact individual-part names/prices and the verified 709007 quantity presentation now match the All-Wall reference in the local official CSV.
2. Keep exact identity separate from candidate normalization; resolve T-032/T032 using manufacturer evidence before any catalog change.
3. Treat All-Wall model-family categories as a coverage checklist, not fitment authority. Use canonical DTB compatible-tool SKU relationships and exact official schematic evidence to organize parts by tool.
4. Build or repair each verified schematic model/revision, pages, part references, and hotspots from the matching official drawing. Keep revisions/discontinued status distinct.
5. Stage catalog and schematic source changes locally, regenerate derived outputs from their owner, then verify production readback before a live write.
