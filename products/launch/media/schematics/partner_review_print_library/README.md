# Partner Schematic and Part Legend Print Library

This directory contains schematic diagrams and part legends only, organized by brand. Each brand folder keeps individual PDFs; the three `*-Complete-Print-Binder.pdf` files combine only those diagrams for one-step printing.

## Library counts

| Brand | Individual documents | PDF pages |
| --- | ---: | ---: |
| Columbia | 90 | 90 |
| TapeTech | 66 | 155 |
| Platinum | 20 | 20 |
| **Total** | **176** | **265** |

## Coverage notes

- **Columbia:** 91 official schematic resource records, consolidated to 90 unique printable PDFs where the official bytes are identical. Manuals and guides remain in the separate official source archive and are omitted here.
- **TapeTech:** 75 current-listed schematic resource records, consolidated to 66 unique printable PDFs where official bytes are identical. The 90T revision variants remain separate. The 48 manufacturer-marked discontinued/retired entries and the unmatched 13TT entry are excluded. Operation and maintenance guides remain in the separate source archive and are omitted here.
- The TapeTech CTPMP sheet is an 8-page print selection from official source pages 2-9: parts diagrams, part legends, and wiring diagrams. Its front matter and technical data page are omitted from the print binder; the complete source remains archived separately.
- **Platinum:** 20 supplier-original, one-page PDFs copied byte-for-byte from `Platinum_Schematic_Diagrams/` and checked against `File manifest.csv`. This local supplier package supersedes the earlier generic viewer-image renditions in this print library.
- Platinum verification limits are recorded in `Platinum_Schematic_Diagrams/Missing and unverified.csv`. The included flat-box sheet is specifically the verified 10-inch second-generation drawing; other widths need separate size-specific confirmation. The source package contains no angle-head schematic. The 2.5- and 3.5-inch corner-flusher PDFs are not angle-head/corner-finisher PDFs. Do not map unverified generation, width, or parts fitment from a shared family drawing.
- Read `Platinum_Schematic_Diagrams/Read first.txt` and the source package's `Missing and unverified.csv` before assigning a Platinum drawing or hotspot to a product.
- `print-library-index.csv` records every included diagram, source URL, model/size scope, page count, file size, SHA-256, and source format.
- This is a source review package only; no WooCommerce, storefront schematic, or hotspot mappings were changed.

## Official sources

- Columbia: https://www.columbiatools.com/dealer-resources/schematics/
- TapeTech schematics: https://tapetech.com/parts-and-schematics/
- TapeTech operation guides: https://tapetech.com/operation-guides/
- Platinum schematics: https://platinumdrywalltools.com/schematics/
- Platinum supplier source package: `products/launch/media/schematics/Platinum_Schematic_Diagrams/` (original PDFs, source email references, manifest, and unresolved-scope audit).
