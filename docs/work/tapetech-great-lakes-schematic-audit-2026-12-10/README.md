# TapeTech Great Lakes Schematic Asset Library

Captured from Great Lakes Taping Tools on 2026-12-10. This package pairs each in-scope TapeTech model drawing with its matching parts-list pages from the same source PDF.

## Model asset library and DTB fit

[enhanced-tapetech-library](enhanced-tapetech-library/) contains a folder for each of the **22 unique in-scope models**. Each model folder contains:

- `diagram-pages/`: every schematic drawing page from that model's PDF, rendered full-page at 300 DPI as lossless WebP.
- `parts-legend-pages/`: every separate parts list or legend page from the same PDF, rendered with its original page boundary and content.
- `source/`: the exact source PDF, with its SHA-256 recorded in the model README and master register.
- `README.md`: Great Lakes source title and URL, source PDF hash, page-role inventory, and the linked diagram/list source page numbers.

Across the library, all **56 pages** of the 22 PDFs are represented: **33 drawing pages** and **23 separate parts-list pages**. Ten drawing pages across nine models have no separate legend page in the Great Lakes PDF; their original part-number callouts remain on the drawing, and the model README states that no separate list page exists. The 07TT and 07TT-C taper PDFs each contain six parts-list pages linked to their four drawing pages.

The two Great Lakes index entries for 07TT point to the same PDF, so there are 23 in-scope index rows but 22 unique source PDFs/models. Six listed Power Assist/MaxxBox diagrams are excluded per scope. No compound-tube schematic was present in the discovered Great Lakes TapeTech listings.

The [architecture fit audit](tapetech-dtb-architecture-fit-audit.md) binds all source pages and existing model data to the current `dtb-schematics` architecture. The [record integration config](tapetech-dtb-record-integration-config.csv), [page integration map](tapetech-dtb-page-integration-map.csv), and [record audit](tapetech-dtb-record-audit.csv) preserve canonical DTB identities, source page roles, checksums, existing JSON/page counts, and production media overlaps. The active `enhanced-tapetech-library` now contains only the 22 in-scope TapeTech model folders; unrelated TapePro files were removed from that scoped directory.

Each model folder contains a `{canonical-record-id}-complete-review-assets.zip` package. The rebuilt 22 ZIPs contain all 56 source PDF pages and all 22 PDFs, the existing DTB source JSON snapshot where available, preserved prior candidate assets, restored generated package folders/original ZIPs, and DTB v2 staging conversions where available. The [model bundle register](tapetech-model-bundle-register.csv), [candidate register](tapetech-review-candidate-register.csv), and [bundle summary](tapetech-model-bundle-summary.json) enumerate their contents and review state. All 22 ZIPs passed archive-integrity checks; these are complete migration review bundles, not production approvals.

## Registers and reproducibility

- [great-lakes-source-pdfs](great-lakes-source-pdfs/) contains only the 22 unique in-scope source PDFs.
- [great-lakes-tapetech-schematic-manifest.csv](great-lakes-tapetech-schematic-manifest.csv) records Great Lakes listing titles, model codes, URLs, inclusion/exclusion, source filenames, page counts, and hashes.
- [great-lakes-enhanced-page-manifest.csv](great-lakes-enhanced-page-manifest.csv) is the page-level register for all 56 WebPs. It records PDF page number, page role, reciprocal diagram/list page links, dimensions, encoding, and SHA-256.
- [great-lakes-enhanced-library-summary.json](great-lakes-enhanced-library-summary.json) records aggregate model and page totals.
- [scrape_great_lakes_tapetech_schematics.py](scrape_great_lakes_tapetech_schematics.py), [render_great_lakes_schematic_pages.py](render_great_lakes_schematic_pages.py), [compile_tapetech_model_assets.py](compile_tapetech_model_assets.py), and [audit_tapetech_dtb_fit.py](audit_tapetech_dtb_fit.py) document the source capture, page compilation, and architecture fit audit.
- [build_tapetech_model_zip_bundles.py](build_tapetech_model_zip_bundles.py) reproducibly assembles the per-model ZIP packages from the source register, architecture crosswalk, and preserved candidate assets.
- [great-lakes-vs-local-before-download.csv](great-lakes-vs-local-before-download.csv) preserves the pre-capture comparison baseline.

## Rendering and mapping boundary

The WebPs are source-faithful renders of Great Lakes PDF pages. They preserve original page boundaries, orientation, artwork, labels, colors, and callouts; no drawing was reconstructed or altered. Every diagram page links to all parts-list pages in that model's source PDF, and each list page links back to the diagram pages. These are source-document relationships. The architecture-fit registers now connect each page to its canonical DTB record and existing data/media evidence; no production JSON or media has been changed. Callout and product mapping remains pending direct visual verification, approved isolated artwork, and exact catalog evidence.

The pre-reset directory remains intact as a source archive. Its generated packages and original ZIPs have also been copied into the active `enhanced-tapetech-library/` under each model folder; see the package merge register.




The prior 88TTE review draft was found during the architecture audit. It is preserved outside the source page folders in [prior-review-candidates/88TTE](prior-review-candidates/88TTE/) and included as a review candidate in the 88TTE ZIP. Its recorded QA reports geometry and leader failures, so it is excluded from DTB production configuration.

## Consolidated staging and later production migration

The `enhanced-tapetech-library/` directory is now the main source package directory for later migration into the existing DTB production architecture. It includes the recovered prior generated packages, retained original ZIPs, per-model `dtb-config/` conversion drafts for the 11 models with available extracted hotspot JSON, source/legend pages, and rebuilt model review bundles. See [the library README](enhanced-tapetech-library/README.md), [package merge register](tapetech-generated-package-merge-register.csv), and [DTB conversion register](enhanced-tapetech-library/dtb-conversion-register.csv). All 11 converted JSON drafts pass the repository's v2 schema. Package QA gaps remain recorded; conversion/schema validity does not establish correct callout association or production readiness. No production source files, product media, WordPress records, or live server state were modified. The later migration must reconcile exact parts against the linked legend pages and resolve package QA before publishing through the existing `dtb-schematics` architecture.


The pre-reset generated-package migration was verified file-by-file: all 78 package-folder, ZIP, and loose generated files (including the previously separated 88TTE package) match the active library by SHA-256. The 22 rebuilt model bundles contain their active package/staging files byte-for-byte. See the [migration audit CSV](tapetech-pre-reset-migration-audit.csv), [summary](tapetech-pre-reset-migration-audit.json), and [audit script](audit_tapetech_pre_reset_package_migration.py). Package contents and their original QA reports are preserved; migration does not alter the QA evidence.
