# TapeTech Current-Tool Schematics

Official schematic library: [https://tapetech.com/parts-and-schematics/](https://tapetech.com/parts-and-schematics/)
Official product status cross-check: [https://tapetech.com/wp-json/wc/store/v1/products](https://tapetech.com/wp-json/wc/store/v1/products)
Audit captured 2026-12-03T02:10:34Z; reviewed all 124 schematic entries and 1700 published TapeTech product records.

Saved 75 schematic PDFs (186 total pages), retaining original manufacturer PDF bytes.
Only entries whose model tags map to published TapeTech products without an official discontinued/retired marker were downloaded.
Also saved 45 unique current-tool operation and maintenance guide PDFs (200 pages) from TapeTech's official guides page.

## Entry counts by official product status

- CURRENT_LISTED_SAVED: 75
- DISCONTINUED_OR_RETIRED_NOT_SAVED: 48
- UNVERIFIED_NOT_SAVED: 1

## Exclusions and uncertainty

Discontinued/retired models and unmatched model tags are listed in the manifest with the official evidence and were not downloaded. An unmatched model is excluded because the official source did not establish current status; it is not treated as current by default.

## Version note

TapeTech lists three 90T drawings (current/revision, and historical pre-2014). The official product record for 90T is currently published and not marked discontinued, so all three official variants are saved. Confirm tool generation before using a revision-specific parts list.

## Integrity and index

[official-resource-manifest.csv](official-resource-manifest.csv) inventories every schematic page entry and its status decision. [operation_guides/operation-guide-manifest.csv](operation_guides/operation-guide-manifest.csv) inventories the current-tool reference guides. Both record source URL, local path, page count, size, and SHA-256. [source_page_resources.json](source_page_resources.json) stores the schematic/product audit inputs and status evidence.

No DTB storefront, product, schematic record, or hotspot data was changed by this archival audit.
