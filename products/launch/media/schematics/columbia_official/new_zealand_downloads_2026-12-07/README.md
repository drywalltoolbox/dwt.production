# Columbia Tools NZ Downloads Source Capture

Source page: https://www.columbiatools.co.nz/pages/downloads  
Captured 2026-12-07. The original extraction found 50 PDF-bearing table rows and 47 unique PDF URLs.

The PDFs were compared against the current Columbia source selection. Redundant, older, and non-schematic PDFs were pruned from this subdirectory. The unique valid “180 Grip Extendable Box Handle” body drawing was moved to the parent active library as `180_Grip_Extendable_Box_Handle.pdf`. The 47-row manifest remains as source evidence; rows are marked `archived_metadata_only` and contain original titles, URLs, hashes, and sizes.

- `source-page.html` and `source-page-table-rows.json` preserve the captured source page and its repeated table rows.
- `source-page-links.json` preserves the Firecrawl link extraction.
- `official-resource-manifest.csv` and `archive-summary.json` describe the source capture and cleanup disposition.
- Parent [cleanup history](../cleanup-history-2026-12-07.csv) records every original PDF path and its disposition.

The local `cloudscraper` script now captures source evidence by default. It downloads PDFs only when explicitly invoked with `--download-pdfs`; downloads are not part of the active curated library.
