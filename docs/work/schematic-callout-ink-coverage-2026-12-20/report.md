# Schematic callout ink coverage inventory

Generated from tracked `frontend/public/brands/**/schematic_data*.json` source files, excluding schema and template files. This is a local source inventory, not a declaration that every file is a published runtime schematic.

- Source files read: 116
- Source pages inventoried: 137
- Coordinate-only page references without a matching page definition: 4
- Files that failed parsing: 0
- `label_ink_regions` is distinct metadata for raster label recoloring; hotspot geometry alone is not counted as label ink coverage.

## Live public API snapshot

The read-only MCP DTB collection listed 58 published schematic records and 73 page entries on 2026-12-20. Brand counts were TapeTech 14, Platinum Drywall Tools 8, Level5 7, Columbia Tools 28, and Dura-Stilts 1. Every listed page ID, page number, label, and route slug is in [`public-api-pages.csv`](public-api-pages.csv).

Complete detail reads were available for 54 records. Four larger records returned partial detail responses, so their callout geometry and ink coverage remain unverified in this snapshot. Among complete detail responses, three pages had no available hotspot dataset; observed available shape types included rectangles and circles. The collection read itself does not include hotspot geometry. Do not infer that all 73 pages have callout-ink mappings from the collection count.

The local source inventory (116 files, 137 declared or coordinate-referenced page rows) is not equivalent to the public API inventory (58 records, 73 declared pages). Local source presence does not establish publication, and public records may reference source data outside this local tree.

| Brand folder | Files | Page references | Hotspot/coordinate rows | Explicit label-ink regions | Formats |
| --- | ---: | ---: | ---: | ---: | --- |
| Asgard | 27 | 40 | 833 | 0 | legacy per-part coordinates, page metadata only |
| Columbia | 35 | 39 | 895 | 0 | legacy per-part coordinates, page metadata only |
| Level5 | 15 | 15 | 82 | 0 | legacy per-part coordinates, page metadata only |
| Platinum | 8 | 8 | 145 | 0 | legacy per-part coordinates |
| SurPro | 4 | 4 | 123 | 0 | v2 occurrence hotspots |
| TapeTech | 27 | 31 | 717 | 216 | legacy per-part coordinates, page metadata only, v2 occurrence hotspots |

## Page detail

See [`page-coverage.csv`](page-coverage.csv) for every declared or coordinate-referenced source page, its schema, image reference, geometry counts, and explicit ink-region coverage. Rows with `declared_page_definition=false` need source-page interpretation before they are treated as runtime pages.

Three `schematic_data2.json` files are separate build inputs: two Asgard handle datasets and a TapeTech 88TTE page-2 dataset. They must be audited as separate files and reconciled by stable schematic/page identity before any consolidating cleanup.

The four extra page-2 coordinate references occur in Columbia 4-wheel inside-corner applicator, Predator Taper Head, Mud Pump, and Tall Boy Mud Pump source files. Each file declares only page 1 in `diagramPages`; inspect the original drawings and importer semantics before treating `pageNumber=2` as a real page or stale metadata.

Local geometry groups are Asgard 833 legacy rectangle coordinate rows; Columbia 895 legacy rectangle rows; Level5 82 legacy rectangle rows; Platinum 145 legacy circle rows; SurPro 123 v2 rectangles; and TapeTech 493 v2 rectangles, 143 v2 polygons, plus 61 legacy rectangles. These are interaction or coordinate records. None should be assumed to be precise text bounds without page-level visual confirmation.

## 07TT pilot

The current 07TT source has 71 page-1 rectangle hotspots and 143 page-2 polygon hotspots. Its two page image byte hashes match the candidate source package. The importer carries independent `label_ink_regions`: body regions come from the package's label bounds, while head regions use manually positioned text-tight polygons because 23 pairs of head axis-aligned label bounds overlap. The candidate package reports two slight cross-callout polygon collisions and remains `review_draft`; all 196 source callouts retain review-level text and mapping status. The pilot validates data transport and rendering; final text and mapping sign-off remains a separate QA gate.

The renderer uses only explicit label-ink polygons and API-projected orderability, leaving interaction geometry and artwork pixels outside the ink polygons intact. Existing records without ink regions show their original artwork until page-level label regions are authored and verified.
