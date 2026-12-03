# Partner Schematic and Part Legend Print Library

This directory contains schematic diagrams and part legends only, organized by brand. Each brand folder keeps individual PDFs; the three `*-Complete-Print-Binder.pdf` files combine only those diagrams for one-step printing.

## Library counts

| Brand | Individual documents | PDF pages |
| --- | ---: | ---: |
| Columbia | 90 | 90 |
| TapeTech | 66 | 156 |
| Platinum | 13 | 13 |
| **Total** | **169** | **259** |

## Coverage notes

- **Columbia:** 91 official schematic resource records, consolidated to 90 unique printable PDFs where the official bytes are identical. Manuals and guides remain in the separate official source archive and are omitted here.
- **TapeTech:** 75 current-listed schematic resource records, consolidated to 66 unique printable PDFs where official bytes are identical. The 90T revision variants remain separate. The 48 manufacturer-marked discontinued/retired entries and the unmatched 13TT entry are excluded. Operation and maintenance guides remain in the separate source archive and are omitted here.
- The TapeTech CTPMP sheet is an 8-page print selection from official source pages 2-9: parts diagrams, part legends, and wiring diagrams. Its front matter and technical data page are omitted from the print binder; the complete source remains archived separately. The Mobile Wash Station sheet omits its field-installation instruction page from the print copy; the full source remains archived separately.
- **Platinum:** 13 diagrams returned by the current official schematic viewer, preserved as source images and print-ready PDF renditions. The official page advertises Nail Spotters (2 sizes) and Inside 90 Degree Applicator, but neither had an image record in the current viewer response, so no diagram was fabricated. The official viewer does not state generation for the angle-head diagrams; those pages are marked for partner verification before mapping.
- Platinum's viewer supplies diagram images rather than linked PDFs. Its PDF copies are print renditions of the unchanged source image, not manufacturer-supplied PDF files. The image source files are kept in `Platinum/source_images/`.
- `print-library-index.csv` records every included diagram, source URL, model/size scope, page count, file size, SHA-256, and source format.
- This is a source review package only; no WooCommerce, storefront schematic, or hotspot mappings were changed.

## Official sources

- Columbia: https://www.columbiatools.com/dealer-resources/schematics/
- TapeTech schematics: https://tapetech.com/parts-and-schematics/
- TapeTech operation guides: https://tapetech.com/operation-guides/
- Platinum schematics: https://platinumdrywalltools.com/schematics/
- Platinum viewer data: https://platinumdrywalltools.com/wp-json/platinum-schematics/v1/viewer
