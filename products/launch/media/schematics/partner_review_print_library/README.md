# Partner Schematic and Part Legend Print Library

This directory contains selected, nonredundant schematic diagrams and part legends only, organized by brand. Superseded and legacy versions remain in their official source archives and are documented in `schematic-version-audit.csv`; they are not in the print binders. Each printable page uses a slim, single-line brand/title header with supported product name and SKU details where useful. Full catalog match status, unresolved correlations, and source traceability are kept in the index. Each brand folder keeps the individual printable PDFs; the three `*-Complete-Print-Binder.pdf` files combine them for one-step printing.

## Library counts

| Brand | Individual documents | PDF pages |
| --- | ---: | ---: |
| Columbia | 54 | 54 |
| TapeTech | 64 | 151 |
| Platinum | 20 | 20 |
| **Total** | **138** | **225** |

## Coverage notes

- **Columbia:** 91 official schematic resource records were version-reviewed and consolidated to 54 selected printable PDFs. Newer dated schematics replace older versions of the same named tool; distinct model/size and component sheets remain when they are not superseded. Classic/legacy versions listed in `schematic-version-audit.csv` remain preserved in the official source archive. Manuals and guides are omitted.
- **TapeTech:** 75 current-listed schematic resource records were version-reviewed and consolidated to 64 selected printable PDFs. 90T uses the official Rev D 2026 schematic; older 90T files are excluded from print but preserved in the source archive. The 48 manufacturer-marked discontinued/retired entries and unmatched 13TT entry remain excluded. Operation and maintenance guides are omitted.
- The TapeTech CTPMP sheet is an 8-page print selection from official source pages 2-9: parts diagrams, part legends, and wiring diagrams. Its front matter and technical data page are omitted from the print binder; the complete source remains archived separately.
- **Platinum:** 20 supplier-original, one-page diagrams copied byte-for-byte from `Platinum_Schematic_Diagrams/`. Each printable page has a compact, single-line header with the brand, official drawing title, and supported product name/SKU. Product IDs, MPNs, match details, and source hashes remain in the index; the official artwork is not covered and its source PDF is kept separately.
- Platinum verification limits are recorded in `Platinum_Schematic_Diagrams/Missing and unverified.csv`. The included flat-box sheet is specifically the verified 10-inch second-generation drawing; other widths need separate size-specific confirmation. The source package contains no angle-head schematic. The 2.5- and 3.5-inch corner-flusher PDFs are not angle-head/corner-finisher PDFs. Do not map unverified generation, width, or parts fitment from a shared family drawing.
- Read `Platinum_Schematic_Diagrams/Read first.txt` and the source package's `Missing and unverified.csv` before assigning a Platinum drawing or hotspot to a product.
- `print-library-index.csv` records the print PDF and untouched source PDF paths, source and print hashes, model/size scope, linked catalog product names/IDs/SKUs/MPNs where applicable, and match status. Columbia family links do not independently assert exact drawing revision or fitment.
- `schematic-version-audit.csv` records every manufacturer schematic candidate, including excluded superseded/legacy and discontinued/retired resources, the selection rationale, and the retained replacement where applicable.
- `TapeTech-diagram-consolidation-audit.md` and `.csv` assess all 64 selected TapeTech diagram documents across the 151-page binder, map the page ranges, and document safe family-consolidation candidates and cautions. The audit does not alter or replace the official drawings.
- `TapeTech-Family-Merge-Review/` groups copies of the 38 candidate print-ready diagrams into six priority and eight conditional family folders, with a separate 07TT reference folder for the pages 11-13 example. Each folder includes its own review note; `family-consolidation-index.csv` maps every copy to its canonical PDF and hash.
- This is a source review package only; no WooCommerce, storefront schematic, or hotspot mappings were changed.

## Official sources

- Columbia: https://www.columbiatools.com/dealer-resources/schematics/
- TapeTech schematics: https://tapetech.com/parts-and-schematics/
- TapeTech operation guides: https://tapetech.com/operation-guides/
- Platinum schematics: https://platinumdrywalltools.com/schematics/
- Platinum supplier source package: `products/launch/media/schematics/Platinum_Schematic_Diagrams/` (original PDFs, source email references, manifest, and unresolved-scope audit).
