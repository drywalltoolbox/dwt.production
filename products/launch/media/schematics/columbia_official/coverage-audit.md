# Columbia official library audit

Audit date: 2026-12-02  
Official source: https://www.columbiatools.com/dealer-resources/schematics/

## Official library capture

- Scraped all resource links in the schematics and user manuals content area.
- Saved all 96 unique official PDF URLs locally: 91 schematic/subassembly/version drawings and 5 operating, repair, or maintenance resources.
- The saved files contain 358 PDF pages total. Original PDF bytes are preserved; each row in `official-resource-manifest.csv` records the official URL, listed title/category, page count, file size, and SHA-256.
- The page contains repeated links and historical/variant resources. Repeated links to the same PDF were saved once, with all observed labels retained in the manifest.
- The Columbia page says the first two serial-number digits identify the tool's manufacture year and serial numbers beginning with a letter are pre-2000. Use that identity/version clue when deciding which drawing applies.

## Existing DTB Columbia records

| Surface | Current count | Audit result |
|---|---:|---|
| Live DTB schematic API | 28 records | Current catalog version 9859, read 2026-12-02 |
| Tracked local source-image manifest | 33 schematic IDs / 38 page images | All 38 files exist and match their recorded SHA-256 values |
| Frontend `schematic_data.json` | 35 records | All have part entries and positioned coordinate data |
| Official Columbia PDF archive | 96 resources | All listed official PDF resources are saved locally |

These counts describe different records and are not a one-to-one mapping. The manufacturer page groups current, classic, dated, and subassembly documents; the DTB page/API and local image manifest use different identifiers. This harvest confirms complete local availability of the official linked PDFs. It does not establish that each historical drawing belongs in the current customer-facing schematic catalog or verify each part hotspot against the correct model/year.

## File integrity note

`FlatBoxhinged-2015.pdf` is preserved exactly as served by Columbia. The PDF parser reported a malformed internal object pointer but recovered its one page. This is recorded as a source-file warning; the file was not repaired or re-saved.

## Storefront changes

No WooCommerce products, live schematics, hotspot mappings, or storefront records were changed.
