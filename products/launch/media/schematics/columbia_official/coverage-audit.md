# Columbia official schematic library cleanup

Audit and cleanup date: 2026-12-07
Sources: https://www.columbiatools.com/dealer-resources/schematics/ and https://www.columbiatools.co.nz/pages/downloads

## Result

- 55 schematic PDFs remain in the active Columbia folder: 54 selections from the reviewed current-version audit and one NZ body drawing that is missing/mislabeled on the US page.
- 36 superseded versions, one identical-source duplicate, and five non-schematic manuals/guides were removed from the active library.
- A total of 143 original source paths were recorded in [cleanup-history-2026-12-07.csv](cleanup-history-2026-12-07.csv), including source URL, title, SHA-256, size, disposition, and replacement/provenance. The unique NZ body PDF was moved into the active folder.
- The NZ source capture remains as HTML, table rows, link evidence, manifests, and summary metadata; it contains no active PDF copies.
- `official-resource-manifest.csv`, `source_page_resources.json`, and the root PDF directory each contain 55 retained resources.

## Selection boundary

The current set follows the Columbia entries marked `SELECTED_CURRENT_PRINT` in `products/launch/media/schematics/partner_review_print_library/schematic-version-audit.csv`. A dated drawing remains when it is the latest verified official drawing for a distinct model/component and no newer correct replacement was found. The NZ 180 Grip Extendable Box Handle body drawing is such an exception (2014 PDF metadata); the US source page's similarly titled PDF is an extension schematic, not a body schematic.

The active title for `180_Grip_Extendable_Box_Handle_Extension.pdf` was corrected to “180 Grip Extendable Box Handle Extension.” The original ambiguous US page label and all source hashes remain in the cleanup record.

## Existing DTB records

This source-library cleanup did not change live DTB schematic API records, catalog records, local schematic image assets, frontend data, hotspot mappings, or print-library outputs. Those are separate authorities and require their own source/fitment audit before changing.
