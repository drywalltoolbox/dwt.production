# TapeTech schematic assets — consolidated staging library

This is the **main working and production-migration source directory** for the Great Lakes TapeTech starting library. It contains 22 in-scope model folders, all 22 original Great Lakes source PDFs, and all 56 full-page lossless WebP source renders (33 drawing pages and 23 parts-list pages). The page manifest binds each render to its original PDF page and SHA-256. The source renders document the manufacturer drawings; they are not isolated production artwork.

## Consolidated generated packages

Recovered/generated package folders and original package ZIPs from both `enhanced-tapetech-library-pre-reset-2026-12-10` and `prior-review-candidates/` are copied into the matching model folder under `generated-packages/` and `generated-package-zips/`. The source directories remain intact. The 90T package was associated by its embedded model manifest with the canonical 90T record, despite its former folder location. The merge register at the parent task directory records each copied item and provenance.

## DTB migration staging conversions

Eleven models with extracted hotspot-package JSON now have a `dtb-config/` folder containing:

- `schematic_data.json`: a DTB v2 schema-compatible conversion draft using existing canonical DTB record IDs and the package's own image/label bounds;
- `conversion-report.json`: source package and image hashes, dimensions, schema result, candidate QA state, and unresolved conversion notes;
- `callout-occurrence-evidence.csv`: original label text, MPN, quantity annotations, label bounds, leader/anchor evidence, and source verification state;
- `assets/`: byte-preserved copies of the exact package images used by that draft.

The conversion registers 432 package occurrences across 11 model records. JSON schema validation passes for all 11 drafts. These are migration inputs assembled from prior candidate data, not independently verified callout maps. Recorded package-level geometry, leader, source-association, missing-callout, and approval issues remain attached and must be resolved before production publication. Where the current DTB record contains an exact matching part identity and quantity, that quantity is reused; otherwise quantity `0` means it still needs reconciliation to the linked Great Lakes parts-list page.

Seven of the 22 models do not yet have an extracted hotspot-package JSON, so no `dtb-config/schematic_data.json` draft is fabricated for them. Their complete source PDFs, diagram pages, and linked parts-list pages are present and ready for the next extraction/review pass.

## Production migration boundary

DTB's existing `dtb-schematics` architecture remains the target and authority. The staging configs are stored here for review and later migration. No production JSON, product media, WordPress record, or live server was changed. The per-model `{canonical-record-id}-complete-review-assets.zip` files include source pages, restored generated packages, staging conversions where available, and the prior DTB data snapshot. Bundle and conversion registers are in the parent task directory.

## Canonical identity decisions

- Great Lakes `08TT` maps to the existing `tapetech-ca08tt` / `CA08TT` record.
- Great Lakes `80TT` and `81TT` map to `tapetech-80xxtt` / `80XXTT` and `tapetech-81xxtt` / `81XXTT`.
- Great Lakes `85TT` and `90TT` retain the established `85T` and `90T` record identities.
- 15TTE remains distinct from 17TT.
- 76TT, 85T, and 90T remain in the existing Pumps group.

See parent registers for source-to-record identity, page/legend relationships, package recovery, candidate QA, and bundle checksums.


## Pre-reset migration completeness audit

All 78 files inside the saved/generated package folders, original ZIPs, and loose generated assets in the pre-reset directory are now present byte-identically in this active library; the 88TTE package previously separated for review is included as well. This includes 10 original package ZIP archives and 12 extracted hotspot JSON files across 11 model configs. All 22 rebuilt model bundles were checked against their active generated package, package ZIP, loose asset, and DTB staging files; bundle contents match the active library byte-for-byte. See the [per-file migration audit](../tapetech-pre-reset-migration-audit.csv), [audit summary](../tapetech-pre-reset-migration-audit.json), and [reproducible audit script](../audit_tapetech_pre_reset_package_migration.py).

The migration preserves package contents as supplied. It does not upgrade a package's source QA status: each package's own validation remains the evidence for callout coverage, geometry and leader accuracy. Those QA states are included with the DTB conversion drafts for later production review.
