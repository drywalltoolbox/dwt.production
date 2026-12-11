# TapeTech enhanced package re-audit — 2026-12-10

## Scope and method

This is a fresh audit of the active [`enhanced-tapetech-library/`](enhanced-tapetech-library/) directory. It inventories every model folder, generated-package directory, nested ZIP, loose source/package image, and `dtb-config/schematic_data.json` variant. The repeatable audit is [`audit_enhanced_tapetech_packages.py`](audit_enhanced_tapetech_packages.py).

The machine audit checked archive CRCs, package/image hashes and dimensions where declared, image readability, unique hotspot IDs, label rectangles, normalized-to-pixel agreement, anchor/leader coordinates, hit-region bounds, overlapping label rectangles, part-reference resolution, package CSV/JSON occurrence parity, exact printed MPN occurrences found in the model's source-legend reconciliation, and every local image reference in every staged DTB JSON file. A source/enhanced visual index of every unique hotspot package is in [`tapetech-enhanced-package-visual-review.jpg`](tapetech-enhanced-package-visual-review.jpg).

These checks establish file and coordinate integrity. They do not make a package production-approved. Source identity, callout-to-component association, image mechanical fidelity, tight visual tracing, live catalog identity and fitment still need evidence and review. A matching source legend MPN confirms the printed identity occurs in the linked legend; it does not confirm that the generated artwork's leader points to the right component.

## Inventory result

- 22 model folders and 16 distinct hotspot-package JSON payloads, with 10 additional folder/ZIP copies of those payloads. Those duplicates are retained and shown in the detailed CSV, not added to the unique package total.
- The 16 unique package payloads contain 583 hotspot rows.
- All 36 ZIPs pass CRC validation. Twenty-two are aggregate review bundles; the other 14 are package/archive artifacts.
- All 16 package CSV files reconcile to their package JSON occurrence counts and MPN multisets. All label rectangles and anchor/leader points are structurally in bounds; all normalized/pixel rectangle pairs agree within the audit tolerance. Two 07TT packages have overlapping label rectangles (28 pairs in the unified pages 1–3 dataset; one pair on page 4).
- Thirteen package images match their declared SHA-256 and dimensions. Three legacy hotspot JSON files declare dimensions but no output-image hash; their image dimensions match. The 73 staged DTB JSON variants reference local image files that all exist. Their 2,361 summed hotspot rows include repeated architecture copies and alternative drafts; that is not a unique-callout total. The 22 `source-pdf-derived` drafts contain 655 source-text rectangles.
- No package was positively cleared for production by this audit. One review manifest claims image approval without an approval timestamp while identifying itself as `review_draft`; the claim is not treated as release approval.

## Per-model package coverage

“Package rows” count only distinct candidate hotspot package data. Zero means there is no extracted hotspot package payload for that model in the active package folders/ZIPs; source PDF/vector/DTB drafts may still exist.

| Great Lakes model | Distinct packages | Hotspot rows | Re-audit status |
|---|---:|---:|---|
| 07TT | 2 | 218 | Unified pages 1–3: 147 approximate/manual label rectangles, null/unverified component anchors, 28 overlapping label boxes. Page 4: 71 estimated mappings, 63 exact source-legend MPN occurrences and one overlapping label pair. Both remain drafts. |
| 07TT-C | 0 | 0 | Source PDF/vector drafts only. |
| 08TT | 0 | 0 | Source PDF/vector drafts only. |
| 14TT | 0 | 0 | Source PDF/vector drafts only. |
| 15TTE | 1 | 15 | 15/15 source callout count and exact linked-legend MPNs; validation calls the geometry an approximation and production approval is false. |
| 40TT | 1 | 22 | 22/22 mapped; five leader/component association concerns and uncertified altered geometry. |
| 42TT | 1 | 23 | 23/23 mapped; four source leader association errors; geometry is not certified. |
| 45TT | 1 | 20 | See the detailed 45TT finding below. |
| 48TT | 1 | 27 | Package is short two source occurrences (`480007F`, `489020`); the separate manual source-trace DTB draft contains all 29 occurrences. Package QA records several leader/geometry issues. |
| 48XTT | 1 | 31 | 31 source identities and 31 hotspot rows; geometry and leader endpoints are unverified. Manifest's `user_approved_image: true` has no timestamp and technical status is `review_draft`. |
| 76TT | 1 | 38 | 37 numbered source occurrences; includes source discrepancy `702070` vs `722070` and an unmapped `700002F` endpoint. Do not treat the count as 38 verified source callouts. |
| 80TT (record 80XXTT) | 0 | 0 | Source-vector drafts only; the corrected source draft has one mapped hotspot and is materially incomplete against the 32-row linked parts legend. |
| 81TT (record 81XXTT) | 0 | 0 | Source PDF/vector drafts only. |
| 85TT (record 85T) | 0 | 0 | Source PDF/vector drafts only. |
| 88TTE | 1 | 43 | 43 source/ledger/output rows, zero independently verified mappings; callout `880028` has no visible leader, other endpoints are estimates, and package QA flags generative geometry drift. |
| 90TT (record 90T) | 1 | 6 | Six source/output labels but zero verified mappings; package QA says the generated artwork changes mechanical geometry/relative positions. |
| CA07TT | 2 | 64 | Two competing 32-row review packages. Keep them separate; neither reports independently verified mappings. |
| EZ07TT | 1 | 56 | Source ledger has 55 callouts and package has 56 rows, including duplicated `201032G`; leaders/geometry remain review issues. |
| EZ10TT | 0 | 0 | Source PDF/vector drafts only. |
| EZ12TT | 0 | 0 | Source PDF/vector drafts only. |
| FHTT | 1 | 2 | Two package rows; source identity evidence exists, but package validation does not certify physical targets or production use. |
| XHTT | 1 | 18 | Two source/legend identity conflicts (`059616`/`059619`, `8800060`/`880060`) plus four package association/geometry concerns. Keep conflicting callouts unresolved. |

The machine-readable rows, including exact per-occurrence coordinates and package validation notes, are in [`tapetech-enhanced-package-reaudit.csv`](tapetech-enhanced-package-reaudit.csv) and [`tapetech-enhanced-package-hotspot-occurrences.csv`](tapetech-enhanced-package-hotspot-occurrences.csv). Use [`tapetech-enhanced-package-model-summary.csv`](tapetech-enhanced-package-model-summary.csv) for model/package counts, [`tapetech-enhanced-package-zip-integrity.csv`](tapetech-enhanced-package-zip-integrity.csv) for every archive, and [`tapetech-enhanced-dtb-config-variants.csv`](tapetech-enhanced-dtb-config-variants.csv) for every staged data variant and its asset references.

## 45TT package identified by the user

The exact file [`45TT/generated-package-zips/45TT-page1-hotspot-package.zip`](enhanced-tapetech-library/45TT/generated-package-zips/45TT-page1-hotspot-package.zip) is present and CRC-valid. It contains the enhanced diagram, source image, hotspot JSON and CSV, audit overlay, interactive HTML, and validation record. The JSON has 20 occurrences with 20 unique IDs; all 20 label rectangles and anchors are within the bound 1448 × 1086 image; normalized and pixel coordinates reconcile; the package CSV matches the JSON occurrence/MPN multiset; and each printed MPN occurs in the exact linked source legend. The diagram's declared PNG hash and WebP hash match the packaged bytes. The package records a passing Chromium interaction check for all 20 selections.

There is also a separate 45TT `manual-source-visual-review` dataset on the original Great Lakes source drawing. Its report says all 20 targets were visually traced, but independent review, product-link verification, fitment and production approval remain incomplete. That source-faithful trace is strong mapping evidence and must be preserved for migration.

The enhanced ZIP's own validation also records six mechanical/association differences (including the source's slotted screw vs rendered open ring, a changed insert shape, an added lower-frame crossbar, and fastener differences) and labels its status `inspection_only` with manually estimated endpoints. Therefore its *label hotspots are complete, tightly bounded and internally consistent*, while its enhanced drawing/target-point association is still not production-cleared. Preserve the hotspot dataset; resolve the diagram fidelity findings before publishing that package's image/data pair.

## Existing production architecture boundary

TapeTech must follow the existing `dtb-schematics` flow. Source diagram binaries are stored under WordPress `wp-content/uploads/2026/schematics/` and reconciled as read-only runtime media. Approved hotspot JSON belongs in the established `frontend/public/brands/**/schematic_data*.json` source layout. The backend validates and normalizes those datasets into the authoritative private `dtb_schematic` record, then links parts only through exact product/variation identity. The React viewer consumes the public collection/detail APIs. The staging `dtb-config/` variants in this audit are review material; they do not become a second runtime source or a replacement architecture.

The audit did not write to production, change a live schematic record, upload media, or deploy. Existing 8-live-record sequencing remains in force; non-live models and 07TT stay out of the live production change set until that milestone is complete.

## Live-eight exact-product resolution snapshot

The staged `catalog-resolution.csv` files were checked separately from hotspot geometry. These counts are not production link approvals; they show which source MPNs resolve to an exact, published TapeTech parts product in the saved catalog snapshot. Every row reviewed still reports `leader_target_verified=False` and `fitment_verified=False`.

| Model folder | Staged source rows | Exact published TapeTech products | Unresolved |
|---|---:|---:|---:|
| XHTT | 17 | 4 | 13 |
| 90TT (record 90T) | 5 | 1 | 4 |
| 88TTE | 40 | 12 | 28 |
| 85T | no staged resolution ledger | — | — |
| 80TT (record 80XXTT) | 2 | 0 | 2 |
| 76TT | 36 | 7 | 29 |
| 48TT | 2 in source-PDF draft; manual trace has 29 occurrences but no catalog-resolution ledger | 0 verified | unresolved |
| 42TT | 22 | 5 | 17 |

The ledgers do not establish verified leader-to-component targets or fitment for any of these eight. In particular, the two-row source-PDF drafts for 48TT and 80TT are not complete catalog mappings; the 48TT manual trace is spatially traced but still lacks product-link approval. The backend accepts exact product identity and preserves unresolved occurrences as unresolved; do not infer links from nearby SKUs or display-name similarity.

## Live-eight active source-config SKU resolution

A second, separate read-only pass checked the current `frontend/public/brands/TapeTech/Schematics/{model}/schematic_data.json` files, rather than package candidates. It found 164 distinct source-part identities across the eight existing live records: 38 resolve by exact SKU to published products in the live Replacement Parts category; 112 simple MPN identities have no exact published Replacement Parts SKU; and 14 composite/non-MPN identities need review or splitting before SKU reconciliation. Per-model totals (identities / exact / simple MPN without exact SKU / composite review) are XHTT 18/4/11/3, 90TT 5/2/3/0, 88TTE 23/4/14/5, 85TT 4/1/2/1, 80TT 30/8/20/2, 76TT 33/6/26/1, 48TT 28/8/20/0, and 42TT 23/5/16/2. The row-level register identifies each source file/schema and, for exact matches, the live product ID and permalink: [`tapetech-live-active-config-part-resolution-2026-12-10.csv`](tapetech-live-active-config-part-resolution-2026-12-10.csv).

| Existing live model | Distinct active-config MPNs | Exact live parts SKUs | No exact live parts SKU |
|---|---:|---:|---:|
| XHTT | 15 | 4 | 11 |
| 90TT (record 90T) | 5 | 2 | 3 |
| 88TTE | 18 | 4 | 14 |
| 85TT (record 85T) | 3 | 1 | 2 |
| 80TT (record 80XXTT) | 28 | 8 | 20 |
| 76TT | 32 | 6 | 26 |
| 48TT | 28 | 8 | 20 |
| 42TT | 21 | 5 | 16 |
| **Total** | **150** | **38** | **112** |

### 90T / 90TT source identity discrepancy

The preserved Great Lakes `90TT__90TT_SCH.pdf` drawing prints `722039B`; the legacy official `90T_SCH.pdf` drawing and parts-list page print `722039`. The active 90T config and the live store have an exact `722039` part (product 37164, Discharge Tube). A live exact-SKU query found no product for `722039B`. These are conflicting source identities, not an authorized alias: preserve `722039B` as the Great Lakes source reading, preserve the `722039` legacy/live evidence, and leave this callout unresolved until the catalog owner establishes the current part identity. Do not link the Great Lakes callout to SKU `722039` by similarity alone.

## Live WooCommerce replacement-parts SKU readback

Read-only live verification used the published `Replacement Parts` category (runtime category ID 7223), fully paginated through all 537 products (6 pages of 100 maximum; the final page contained 37). The source MPNS below come from the six live-eight models with unique enhanced hotspot package occurrences: 42TT, 48TT, 76TT, 88TTE, 90TT, and XHTT. Across 145 unique model/MPN pairs, 37 resolve to a published replacement-part product by exact SKU; 108 have no exact published replacement-part SKU in that category. The per-model exact product IDs, names, permalinks and unresolved MPNs are in [`tapetech-live-parts-runtime-resolution-2026-12-10.csv`](tapetech-live-parts-runtime-resolution-2026-12-10.csv).

| Model | Unique package MPNs | Exact live replacement-part SKUs | No exact live replacement-part SKU |
|---|---:|---:|---:|
| 42TT | 21 | 5 | 16 |
| 48TT | 26 | 8 | 18 |
| 76TT | 35 | 7 | 28 |
| 88TTE | 40 | 12 | 28 |
| 90TT (record 90T) | 5 | 1 | 4 |
| XHTT | 18 | 4 | 14 |
| **Total** | **145 model/MPN pairs** | **37** | **108** |

The 80TT/80XXTT and 85TT/85T targets have no unique enhanced hotspot package in this library, so they are not represented by a package-derived MPN set in this readback. Their existing source JSON and incomplete source-PDF drafts still require separate reconciliation. A missing exact SKU is not permission to fuzzy-match or create a product; it is a concrete catalog gap to resolve through the catalog owner's normal workflow before the affected hotspot can link to a purchasable part.
