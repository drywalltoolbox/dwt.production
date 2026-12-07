# Columbia Tools NZ Downloads Archive

Source page: https://www.columbiatools.co.nz/pages/downloads  
Capture timestamp: see [archive-summary.json](archive-summary.json).

The local scraper found 50 PDF-bearing table rows and 47 unique PDF URLs in
the page's **Product Catalogues** table. All 47 unique documents are saved
here. The separate Columbia product catalogue link above that table is not
included because it is a general catalogue, not a schematic-table resource.

Forty-six files downloaded from the exact New Zealand page links. The
**Extendable Box Handle Repair Manual** link returned a 553-byte HTML 404
response despite the PDF content type. The same titled document was recovered
from Columbia's official schematics library; the recovered bytes have the
same SHA-256 as the existing Columbia source archive copy.

The source table repeats three PDF links. It also labels one row “180 Grip
Box Handle” while its link points to `180_Grip_Bent_Box_Handle.pdf`; the
original row label and link are both retained in the row inventory.

## Files

- `*.pdf` — original PDF bytes, without conversion.
- [official-resource-manifest.csv](official-resource-manifest.csv) — one row
  per unique PDF URL, including page-table row, title, source and retrieval
  URLs, local path, page count, byte size, SHA-256, and retrieval note.
- [source-page-table-rows.json](source-page-table-rows.json) — all 50 PDF
  table rows, including repeated links and displayed labels.
- `source-page-links.json` — the Firecrawl link extraction retained as an
  independent cross-check of the local `cloudscraper` discovery.
- `source-page.html` — locally fetched source-page HTML used for extraction.
- [archive-summary.json](archive-summary.json) — source, timestamp, and
  coverage counts.

The script is
[scrape_columbia_nz_downloads.py](../../../../../../scripts/schematics/scrape_columbia_nz_downloads.py).
Run it from the repository root with:

```powershell
python scripts/schematics/scrape_columbia_nz_downloads.py
```

It requires `cloudscraper` and `beautifulsoup4`; PyMuPDF is optional for page
counts. No catalog records, storefront data, or live schematic mappings were
changed.
