# TapeTech 07TT schematic assets

Great Lakes listing: TapeTech® Automatic Taper Body Schematic (07TT)
Source PDF: [`source/07TT__07TT_SCH_v11.pdf`](source/07TT__07TT_SCH_v11.pdf)
Source URL: https://greatlakestapingtools.com/sites/default/files/schematics/pdf/07TT_SCH_v11.pdf
Source SHA-256: `95f76200cb394f1ce7ecba71ad370ee917c382310ffe189db17c8518b7b0e65b`

Each PDF page is retained as a full-page 300 DPI lossless WebP. Every diagram page links to all parts-list pages in this model's source PDF, and every parts-list page links back to all diagram pages in that PDF. These are source-page relationships; no callout identifiers or product mappings are extracted here.
A diagram with no separate list page retains its source callout labels; no separate parts legend is present in the Great Lakes PDF.

| PDF page | Role | Render | Linked drawing / parts-list pages |
|---:|---|---|---|
| 1 | diagram | `diagram-pages/tapetech_07tt_source-page-001.webp` | 5; 6; 7; 8; 9; 10 |
| 2 | diagram | `diagram-pages/tapetech_07tt_source-page-002.webp` | 5; 6; 7; 8; 9; 10 |
| 3 | diagram | `diagram-pages/tapetech_07tt_source-page-003.webp` | 5; 6; 7; 8; 9; 10 |
| 4 | diagram | `diagram-pages/tapetech_07tt_source-page-004.webp` | 5; 6; 7; 8; 9; 10 |
| 5 | parts_legend | `parts-legend-pages/tapetech_07tt_source-page-005.webp` | 1; 2; 3; 4 |
| 6 | parts_legend | `parts-legend-pages/tapetech_07tt_source-page-006.webp` | 1; 2; 3; 4 |
| 7 | parts_legend | `parts-legend-pages/tapetech_07tt_source-page-007.webp` | 1; 2; 3; 4 |
| 8 | parts_legend | `parts-legend-pages/tapetech_07tt_source-page-008.webp` | 1; 2; 3; 4 |
| 9 | parts_legend | `parts-legend-pages/tapetech_07tt_source-page-009.webp` | 1; 2; 3; 4 |
| 10 | parts_legend | `parts-legend-pages/tapetech_07tt_source-page-010.webp` | 1; 2; 3; 4 |

## Unified pages 1–3 review draft

The saved unified pages 1–3 package is being reconciled separately in `dtb-config/manual-source-visual-review/`. The current review draft uses the unified 1448×1086 image and contains 70 tightly traced label boxes across 63 exact Great Lakes legend identities. Seven labels were visually traced after OCR missed or misread them: `050041F`, `050080F`, `050090F`, `052149`, `054116F`, `056248G`, and `059164`. Their bounds are measured against the unified image and the MPN/name/quantity references come from legend pages 5–10.

This is still an incomplete review draft. The recovered package contains 147 hotspot occurrences and 67 package identities without an exact Great Lakes legend match. Source-page OCR review found 95 source-supported callout identities across 144 occurrences. The unified draft currently covers 52 of those identities with 59 hotspot occurrences; 43 identities have no hotspot, and the occurrence comparison estimates 87 untraced occurrences. These are OCR-derived audit counts and must be confirmed against each callout visually. Eleven untraced identities are also present in the recovered package identity set: `050023F`, `050027`, `050073`, `052055`, `054028`, `054075`, `054104`, `059044`, `059085`, `059264`, and `209042`. Five confirmed artwork mismatches are tracked: `059073` instead of source `050073` (“Creaser Wheel”), `059034F` instead of `050034F` (“Disengaging Rod”), `059017` instead of `050017` (“Collar Bushing”), and `059266` instead of `059264` (“4-40 X 7/16 Binding Head Screw”). The source page 3 leader for `051001` terminates at the curved outlet-valve handle represented by the unified image callout. One candidate text mismatch (`054115F` vs `050115F`) remains pending target confirmation. The five corrected identities now have tight label rectangles in a separate review-only dataset; their unified-image leader endpoints, exact product links, and fitment remain unverified. See `unified-artwork-discrepancies.csv`, `source-to-unified-callout-coverage.csv`, `unified-package-identity-audit.csv`, `unified-review-report.json`, and `manual-unified-label-traces.csv`. Leader endpoints, exact storefront products, fitment, independent review, and production approval remain unverified. The source-page 3 trace at `dtb-config/source-pdf-derived/schematic_data.json` is preserved unchanged and is not projected onto the different unified-image geometry. No production files or live records were changed.

## Corrected-label review copy

`assets/07TT-page1-3-unified-corrected-label-review.png` is a separate review-only copy. A deterministic script corrects five labels against the Great Lakes source: `05100L` -> `051001`, `059017` -> `050017`, `059034F` -> `050034F`, `059266` -> `059264`, and `059073` -> `050073`. The original package image remains unchanged. Its alternate DTB v2 review dataset contains 75 tight label boxes across 68 exact legend identities, including the five corrected labels; 38 source-supported identities and an estimated 82 callout occurrences remain untraced. The estimate is OCR-derived. Leader targets, exact product links, fitment, independent review, and production approval remain incomplete. Rebuild with `python build_tapetech_07tt_unified_review.py --corrected-review`; outputs use `*-corrected-review*` filenames. This copy is not production-ready.

The exact catalog readback found a published WooCommerce product only for `050034F` (product ID `37165`, exact SKU, compatibility metadata includes `07TT`). Exact-SKU product lookup returned no published products for `051001`, `050017`, `059264`, or `050073`; those references stay unlinked. Per-callout source, bounds, and catalog evidence are in `corrected-label-source-catalog-evidence.csv`.
