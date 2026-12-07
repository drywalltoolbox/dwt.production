# Parts & Schematics discovery prototype

An intentionally small, standalone UI concept for reviewing a simpler shared entry point to parts and schematics.

## Review

Open `index.html` in a browser. The first view focuses on one task: searching with a known part number, SKU, or tool model. The secondary tab switches to brand and tool selection for diagram-led identification. The illustrative diagram appears only after the user chooses a tool and selects **View diagram**. Callouts can be selected to demonstrate the interaction.

The prototype uses a light, restrained storefront style, a single search field, one compact path switch, and progressive disclosure. It is responsive for desktop and mobile widths, keyboard-operable, has visible focus states, and honors reduced-motion preferences.

## Data and production boundary

All diagram drawing and callout labels are illustrative. Search, support, and catalog details are not connected to live services. No SKU, price, stock, or fitment is asserted. A production experience should preserve WooCommerce catalog identity for purchasable parts and the DTB Schematics API as authority for diagrams and callout relationships. Keep `/parts` and `/schematics` as valid deep links if the storefront later adopts a consolidated discovery surface.

This prototype changes no storefront routes, APIs, WordPress records, or production settings.
