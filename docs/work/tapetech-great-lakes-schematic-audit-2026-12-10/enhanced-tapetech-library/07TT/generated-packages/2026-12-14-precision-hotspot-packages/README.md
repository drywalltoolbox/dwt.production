# TapeTech 07TT precision hotspot update

This folder preserves the user-supplied page 1 body and page 2 head hotspot package inputs byte-for-byte. The two included WebP diagrams are copied unchanged into `products/launch/media/schematics/diagrams/` and bound to their hotspot source files by SHA-256.

`scripts/schematics/import-tapetech-07tt-precision-packages.cjs` converts the package rectangles and polygons to the DTB v2 `schematic_data.json` format. It emits each body hit region and each head polygon as its own hotspot occurrence. The head hit regions retain their supplied rotated polygons; the storefront renderer uses those points as the clickable shape.

The supplied package validation reports `review_draft`, says manufacturer fidelity and product links were not checked, and reports two intersections in the page 2 polygon set. Those limitations remain recorded here. The coordinate import preserves the supplied geometry; it does not upgrade the package's technical review state or claim manufacturer verification.
