# DTB multi-brand parts and schematics shell mockup

This is a standalone, review-only interface prototype. It is outside the production storefront routes and does not call DTB, WooCommerce, or retailer APIs.

## Design direction

- A shared, brand-neutral parts shell with a brand picker, focused part search, tool-family navigation, and a complete browseable product grid.
- TapeTech is the reference presentation and uses the 12 family labels from the [Great Lakes TapeTech parts page](https://greatlakestapingtools.com/parts/tapetech-parts).
- The same seven-brand shell switches among Columbia Tools, Dura-Stilts, Level5, Platinum Drywall Tools, SurPro, TapeTech, and USG Sheetrock Tools, using each catalog brand identity and local logo. Brands with no part rows show an explicit catalog-empty state instead of fabricated products.
- The TapeTech family cards use Great Lakes' 12 labels as navigation concepts. The static prototype does not claim exact part membership from category names alone; it keeps the complete TapeTech part list available and links to a schematic category only where DTB currently has one.
- Other brand family filters are derived from exact compatible-tool SKU relationships and the linked tool's official catalog category key.
- “Diagram available” links use current DTB schematic category routes. Families without a current linked diagram are labeled clearly.
- Search covers every part row in the selected brand's local official catalog. Quantity controls, layout switching, sorting, and the mock cart provide reviewable interaction behavior.
- The layout starts at narrow mobile widths, grows fluidly, keeps controls touch sized, supports keyboard focus and dialog dismissal, and honors reduced-motion preferences.

## Data boundary

The embedded snapshot contains **723 part rows across seven brand shells**: 442 Columbia, 215 TapeTech, 44 USG Sheetrock Tools, and 22 Platinum. Dura-Stilts, Level5, and SurPro have brand shells but no part rows in the current local official CSV. Part numbers, names, and listed prices come from that local CSV; product thumbnails reference its image URLs. Great Lakes contributes the 12 TapeTech family labels only. Great Lakes retailer SKUs, prices, descriptions, images, and stock data are not used.

The prototype does not claim that DTB currently carries every part from the Great Lakes assortment. Completing that broader coverage requires a separate manufacturer-MPN crosswalk against the official catalog. No catalog records or production pages were changed for this mockup.

## Review

Open `index.html` in a browser. Try switching brands, searching a part number, selecting a tool family, switching grid/list view, changing sort order, adjusting quantity, using the mock Add button, and viewing at mobile widths.

