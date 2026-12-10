# TapeTech DTB Architecture Fit Audit

## Scope and result

The Great Lakes scope is mapped to the existing DTB schematic contract: 22 model identities, 33 drawing pages, and 23 parts-list pages. Every page points to its source PDF/hash, canonical DTB record ID, source JSON path, source-page relationships, and any existing production media filename/hash.

This is a source-to-architecture integration configuration. The established owner remains `dtb-schematics`; API brand ID remains `tape-tech`; existing record IDs/categories are preserved. No schema, runtime code, WordPress record, or production media was changed.

## Architecture fit decisions

- Keep one DTB schematic record per canonical tool/model family, not per Great Lakes listing label or page.
- Use the current v2 `diagram.pages`, `parts_catalog`, and occurrence-level `hotspots` contract; do not add a parallel source format or domain.
- Keep source PDFs and full-page lossless reference renders in this task package. They are evidence/source assets, not yet approved production diagram images.
- Keep each list/legend page related to its model's drawing pages through the page integration map; do not turn BOM rows into hotspot occurrences unless the drawing itself provides a callout.
- Preserve current record identities for 08TT→CA08TT, 80TT→80XXTT, 81TT→81XXTT, 85TT→85T, and 90TT→90T; keep 15TTE distinct from 17TT.
- Group 76TT pump, 85T gooseneck, and 90T filler adapter under the existing `Pumps` category group.
- Product references must be exact authoritative catalog matches. No product URL, SKU, or relationship is inferred here.

## Audit counts

- Existing DTB records: 15 of 22; new record candidates: 7.
- Existing record files with legacy schema shape: 6.
- Existing in-scope v2 records failing `schematic_data.schema.json`: 9 records / 79 validation errors.
- Source PDF hashes verified against captured manifest: 22 of 22.
- Per-model source PDF copies hash-verified: 22 of 22; work page renders hash-verified: 56 of 56.
- Records with existing production media assets requiring coordinate-safe replacement: 11.
- Every current hotspot map must be rebuilt or remeasured against the approved isolated artwork; this audit does not assert any source callout/leader as visually verified.

The v2 schema findings are source-data defects to resolve in the mapped records: keep exact printed callout and quantity separate from the canonical `part_id`/`part_ref`, use a stable permitted identifier for each part identity, and preserve duplicate printed occurrences as separate hotspot IDs. Do not silently rewrite these existing files or normalize identity from proximity/OCR alone.

## Files

- `tapetech-model-bundle-register.csv`: per-record ZIP path, SHA-256, byte size, page counts, candidate count, and schema status.
- `tapetech-review-candidate-register.csv`: every prior generated review artifact and its recorded coverage, geometry, leader, and approval state.
- `tapetech-model-bundle-summary.json`: aggregate count of all per-model packages and included source pages.
- `tapetech-dtb-record-integration-config.csv`: canonical identity and page-role configuration for each model.
- `tapetech-dtb-page-integration-map.csv`: all source PDF pages, work assets, source hashes, current source JSON/image references, and production filename collision evidence.
- `tapetech-dtb-record-audit.csv`: current source JSON schema/page/parts/hotspot counts and structural findings.
- `enhanced-tapetech-library/`: source PDFs and complete lossless page renders, not approved isolated/redrawn production artwork.

## Per-model ZIP packages

The active model directories contain 22 complete ZIP bundles, covering all 56 source PDF pages. 22 of 22 passed ZIP integrity checks after rebuilding. The bundles preserve 13 distinct prior candidate identities across 19 package representations, plus the restored original package folders/ZIPs and `dtb-config/` conversion drafts where available. Each bundle carries its own canonical record/page/source manifest and snapshots current DTB JSON when present. The 11 staging JSON conversions passed the repository v2 schema, with 432 package callout occurrences represented. Schema validity does not certify image geometry, leader association, part identity, quantity, or production approval; see each model's conversion report and original QA files.

## Existing 88TTE review candidate

A prior review bundle was found nested in 88TTE. Its original remains preserved in `prior-review-candidates/88TTE/` and a copy is restored under the active model's `generated-packages/` and `generated-package-zips/`. It contains 43 occurrence rows, 0 verified mappings, and is marked `review_draft`. Its validation reports geometry and leader-target failures: generative contour drift, a missing 880028 spring leader, and estimated endpoints. It consolidates the two source pages into one 1536×1024 image, so its coordinates are not transferable to the authoritative two-page source renders. The conversion is preserved in `dtb-config/` as staging evidence only, with those defects recorded; it is not production-ready.

The prior candidate inventory also found a 90T review ZIP incorrectly stored under the old 80TT directory. Its internal model metadata identifies 90T, so the 90T candidate was packaged with Great Lakes 90TT / canonical `tapetech-90t`; the old archive remains evidence of the original misplacement. Two review manifests (88TTE and 90T) claim `user_approved_image: true` while leaving `approved_at` null, and their READMEs describe approval as inferred or not implied. The candidate register marks those approval claims unsupported; no candidate is treated as approved.

## Remaining gates

1. Transcribe and visually verify each distinct printed callout occurrence and trace each leader against the original PDF; machine text extraction alone cannot set verification status.
2. Produce isolated diagram-only review artwork that retains all technical content and removes page title blocks/context; review each page for clipping and geometry fidelity.
3. Obtain user approval of the review artwork. Then measure hotspots on the approved image, bind maps to its hash, validate exact part references/catalog evidence, and stage architecture-shaped v2 JSON.
4. Before any production asset replacement, reconcile expected filenames/checksums with the source manifest and rebuild every affected coordinate map. Runtime record mutation/publication remains a separate operator-controlled process.
