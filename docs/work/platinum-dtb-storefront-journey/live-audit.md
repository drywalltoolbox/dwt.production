# Platinum × Drywall Toolbox: Live Storefront Audit

Observed December 29, 2026. Read-only review; no storefront, catalog, analytics, or integration settings were changed.

## Public storefront behavior

- Platinum's homepage links to its own shop and schematics, promotes replacement parts, and directs parts customers to call with a diagram part number. It also states a “5-Year USA Warranty”; confirm the authoritative warranty terms and owner before repeating that claim in DTB copy. Its shop page reports 65 results and exposes a cart and checkout.
- Drywall Toolbox's homepage presents a multi-brand tools, parts, and repair journey.
- Current HTTP behavior for the sampled legacy brand URLs is `301`: `/products/brands/platinum` redirects to `/products/brands/platinum-drywall-tools`, and `/products/brands/columbia-taping-tools` redirects to `/products/brands/columbia-tools`. Both final URLs return `200`.
- `/parts/platinum-drywall-tools-parts` returns `200`. Platinum's `/schematics/` returns `200`.
- Platinum's schematic page's fetched HTML describes an interactive parts library and lists Platinum tools/sizes, but the sampled static response does not provide a clear Drywall Toolbox destination. Firecrawl's rendered fetch produced only the page heading/search prompt, so a direct human-reviewed interactive/mobile session is still needed to verify the post-JavaScript behavior.

## Journey routes and Platinum-side catalog

- A fresh public URL map surfaced Platinum's `/shop`, `/schematics`, parts category routes, product pages, standalone schematic PDFs, `/contact`, and `/refund_returns`. The sampled public map did not surface a dedicated repair-service route; the current contact page asks visitors to contact Platinum about tool purchases and gives phone/email contact. This is a discoverability observation, not proof that no private or unindexed repair workflow exists.
- **Fresh storefront re-check (December 29, 2026):** the public Platinum homepage and `/shop/` still expose the shop and cart/checkout journey. The shop reports 65 results. The public Compound Pump Parts category now renders **four** results and add-to-cart actions. Earlier on this audit date, the public Store API returned five products for the category, while the connected PLATMCP product-query ability returned permission denied. Treat the four-versus-five count as an unresolved live-listing/API discrepancy; the four visible page results are the current browser-readable evidence. Either count confirms Platinum still has a retail path, but neither establishes coverage of the 46 DTB pump callouts.
- **Fresh schematic-page observation (December 29, 2026):** the public Platinum `/schematics/` page still renders an interactive schematic library, but its extracted live state shows `All parts 0` and `No matching parts.` This is a direct customer-path dead end for part discovery, even though the diagrams themselves are listed. A full hands-on mobile interaction review remains outstanding.
- **Fresh DTB operational read (December 29, 2026):** the connected integration-health ability again reports Veeqo disabled, inventory stale since October 23, 2026, 108 unmapped items, and webhooks disabled. It is a current health projection, not proof of provider-side inventory or end-to-end order fulfillment.
- A fresh DTB exact-SKU query returned 11 published Platinum replacement-part records with `CP` in their SKU, all carrying WooCommerce `instock` projections. The 46-row [callout candidate review](compound-pump-callout-candidate-review.csv) joins by numeric suffix only; it found 11 same-number candidates, but every row remains `UNVERIFIED`. Current product text increases the evidence gap for CP-20: the DTB item titled “Platinum Compound Pump Discharge Tube” describes itself as an aftermarket alternative for a TapeTech 704040 filler tube assembly, not as a PT-CP pump part. CP-11's DTB description now says it is callout 11, matching the drawing label “Pump Latch,” but this is still DTB product copy rather than independently verified manufacturer source evidence. These specific conflicts and claims should guide source review; neither authorizes schematic links. WooCommerce stock projection is not proof of Veeqo inventory or fulfillment readiness.
- The source Compound Pump PDF is an exploded drawing with numbered callouts and no visible SKU legend. Its visual #11 leader points to the pump latch assembly, while DTB's same-suffix CP-11 product is titled Quick-Release Cylinder Clamp. The PDF supports the drawing label and geometry, but it does not resolve the CP-11 SKU mapping by itself.
- A broad exact-substring comparison of all 145 API callout labels against the current public Platinum product-search results produced 15 text candidate pairs for 14 callouts. It also produced obvious cross-tool collisions: for example, a pump Screen Wing Nut title matches generic `Wing Nut` labels on handle diagrams, and CP-7's “Handle Pin” title matches the generic “Pump Handle” phrase. This confirms that title similarity is useful only for review triage; it cannot establish fitment. The public schematic API still marks every Platinum row unresolved.
- Product counts also vary by endpoint semantics: the authenticated WooCommerce product search returned 63 records including parent and variation records, while the public Store API's `search=Platinum` returned 39 storefront product results. Neither figure should be compared directly to Platinum's shop result count or called a count of unique sellable SKUs.
- Firecrawl's rendered fetch of the DTB compound-pump route `/parts/platinum-drywall-tools-parts/pumps/compound-pump-parts` says “Showing 0 parts” and “No purchasable parts are linked to this schematic yet.” A direct HTTP fetch of the route's HTML fallback (including the legacy `/categories/pumps/platinum-compound-pump-parts` path) contains the 46 numbered callout rows, all labelled “Catalog match not verified.” These are two different presentation states for the same unresolved mapping problem: the rendered route offers zero orderable links; the fallback still describes all callouts. Test both states in a real mobile browser before preview approval.
- The public DTB brand page presents the Platinum catalog and its product categories, while Platinum keeps its own catalog and add-to-cart flow. This supports a two-storefront integration design: preserve Platinum's independent storefront and add specific DTB routes where they serve the customer. It does not by itself justify replacing Platinum's purchase journey.
- The local frontend source includes `PRODUCT_SCHEMATIC_LINKS` entries for Platinum tool SKUs such as `PT-CP`, which route a tool product back to its schematic. That is product-to-diagram navigation; it does not establish callout-to-replacement-part fitment. The November 7 local compatibility export contains 46 Compound Pump callout rows and labels each `part_identifier_not_in_catalog`. Combined with the live API's 46 unresolved rows, this is strong evidence that the existing local “linking” work should not be described as complete part mapping.

### Current cross-store product identity

A public Platinum WooCommerce Store API query returned 68 product records: 67 simple and 1 variable. Forty-seven have non-empty SKUs; 21 do not. The public Platinum shop reports 65 results, and the sitemap has 82 product URLs plus a `/shop/` URL duplicated in the page sitemap, so these are distinct units and not contradictory counts by themselves.

Every non-empty Platinum SKU was queried against all published DTB WooCommerce products/variations by exact SKU on December 29, 2026. The [SKU reconciliation](platinum-storefront-sku-reconciliation.csv) records the row-level result:

- 41 SKUs resolve to a DTB product whose public title identifies Platinum.
- Platinum SKU `GN` resolves on DTB to a Columbia Gooseneck variation. This is a cross-brand identity collision; do not route by this SKU without manufacturer identity review.
- Five Platinum SKUs have no exact published DTB match: `PT-TT-13-F42`, `PT-FB1012-EBH`, `CF3`, `CP7`, and `PT-FB12`.
- Twenty-one Platinum product records have no SKU, so exact-SKU reconciliation cannot establish identity for them.

This does not prove that the 41 matched listings are fully equivalent in copy, options, policy, availability, or customer experience, and it does not prove the 21 blank-SKU products are absent from DTB. It does identify a strong exact-identity foundation and a finite review list. Do not normalize SKU punctuation or substitute nearby SKUs; SKU is protected identity.

PLATMCP's WooCommerce product-query ability returned a permission denial during this audit. The product comparison therefore uses Platinum's public Store API and DTB's connected published-product read APIs; it does not include private Platinum drafts or operator-only state.

The 82 unique product URLs in Platinum's sitemap do not all appear in the 68-record public Store API response. Fourteen sitemap product pages are absent from that API collection, yet all 14 return HTTP 200. Thirteen expose `OutOfStock` in their product JSON-LD; one first-generation flat-box hinge-pin page has no SKU or availability value in its product JSON-LD. Of the 13 pages with SKUs, 10 have an exact published DTB SKU match, including pump items, a 42-inch compound tube, a 3-inch nail spotter, and two nail-spotter parts. Three (`NS-43`, `NS-41`, and `32458`) have no exact published DTB SKU match. The ten DTB records currently report WooCommerce `instock`; that projection does not establish Veeqo inventory or fulfillment readiness. Row-level details are in [sitemap-only product page review](platinum-sitemap-only-product-pages.csv).

Across the 82 Platinum product sitemap URLs, the current evidence therefore yields 51 exact-SKU DTB product matches (41 from the public API collection plus 10 from sitemap-only pages), one `GN` cross-brand collision, eight product SKUs with no exact published DTB match, and 22 URLs without an available Platinum SKU for exact comparison. These are identity-coverage counts only; they do not prove full catalog completeness, diagram fitment, or an approved redirect.

The current public sitemap index contains nine child sitemaps and 274 rows (273 unique URLs; `/shop/` appears in two sitemap families). The full captured rows are in [Platinum sitemap URL inventory](platinum-sitemap-url-inventory.csv), grouped as 83 product-sitemap rows, 11 pages, 6 posts, 19 product categories, 150 product tags, and the remaining brand, author, category, and geo entries. Sitemap presence does not establish current HTTP status, search traffic, or a valid DTB redirect target.

## Drywall Toolbox Platinum catalog and schematic evidence

### WooCommerce catalog

- A live published-product search returned 63 Platinum-named records under that endpoint's search semantics, including parent products and variations. Platinum's own shop reports 65 results. These are unlike units and must be reconciled by exact SKU and parent/variation relationship before reporting a gap.
- Eleven Platinum compound-pump part SKUs are published in WooCommerce. CP-1 and CP-48 exist as drafts and are not public purchasable products. Published catalog presence does not prove a schematic link exists.

### Public schematic API

The public `GET /wp-json/dtb/v1/schematics` response returned 58 public records at catalog version 10371, including eight Platinum records. Detail responses for those eight records exposed 145 part rows in total. Each row's public detail reported `resolution_state=unresolved`, an empty `product_url`, and `orderable=false`.

The live Compound Pump parts route, `/parts/platinum-drywall-tools-parts/categories/pumps/platinum-compound-pump-parts`, returns `200`. Its direct HTML fallback lists all 46 callouts and labels every row `Catalog match not verified`; it contains zero product URLs. A fresh rendered fetch on the current route also returns `200` but says `Showing 0 parts` and `No purchasable parts are linked to this schematic yet.` Both states confirm the customer dead end. The static fallback and rendered experience must be separately captured in a real mobile-browser preview because their visible copy differs.

| Published Platinum schematic | Part rows | Unresolved | Product URL / orderable rows |
| --- | ---: | ---: | ---: |
| Outside Corner Roller | 9 | 9 | 0 |
| Flat Box | 40 | 40 | 0 |
| Corner Finisher | 16 | 16 | 0 |
| Compound Pump | 46 | 46 | 0 |
| Corner Finisher Handle | 5 | 5 | 0 |
| Corner Roller Handle | 4 | 4 | 0 |
| Flat Box Handle | 21 | 21 | 0 |
| Corner Applicator Handle | 4 | 4 | 0 |
| **Total** | **145** | **145** | **0** |

For example, the Compound Pump detail contains 46 reference rows. Their `mpn`/`sku` values are numeric callouts such as `17`, `16`, and `11`, which do not equal published product SKUs such as `CP-11`. Do not prefix or infer these mappings automatically: each requires authoritative drawing and manufacturer catalog evidence. This confirms a linkage gap in the current public projection, not an absence of the 11 published pump-part products from WooCommerce.

The supplied brief cites 132 references. The eight matching local Platinum `schematic_data.json` files and the eight current public API details each contain 145 unique part rows. Summing the local source `quantity` fields gives 188 physical units across those rows; the public API's `occurrence_count` totals 145 (one for each row), so it is a callout-row measure, not the source quantity measure. The brief's 132 cannot be reproduced as either current count and its unit/revision remains unspecified.

The local November 27 supplier packet contains 20 PDFs and product-level exceptions. Its [product cross-reference](../../../products/launch/media/schematics/Platinum_Schematic_Diagrams/Product%20cross-reference.csv) maps whole drawings to tool SKUs; it does not verify every internal part-callout mapping. The packet's [exceptions list](../../../products/launch/media/schematics/Platinum_Schematic_Diagrams/Missing%20and%20unverified.csv) explicitly leaves compound-pump individual replacement-part mappings unverified. Reconcile which 8 public records and which source revisions the 132 count intended to cover before setting a completeness target.

## Analytics and operational readiness

- Site Kit reports Drywall Toolbox GA4 and Search Console connected. For September 14–December 13, GA4 returned 4 sessions, 6 page views, 0 transactions, and 0 key events. Platinum-path filtered reporting returned no rows. WooCommerce aggregate reporting returned December orders, including one within the GA4 window. The reporting gap needs reconciliation before campaign conversion can be trusted.
- DTB's Veeqo integration-health check reported the integration disabled, inventory stale since October 23, 2026, 108 unmapped items in the last recorded run, and webhooks disabled. Its readiness flags do not prove current stock or end-to-end fulfillment.
- DTB Site Health reported one plugin update as critical and a late IndexNow retry event. Platinum Site Health flagged `WP_DEBUG_LOG` as potentially publicly accessible. No log contents were fetched.

## Planning consequence

Catalog and schematic identity reconciliation must precede any claim that every Platinum diagram part is buyable. Extend DTB schematic and repair journeys as strategically linked destinations while preserving Platinum's independent storefront. Do not publish new products, resolve part links, change either checkout, or redirect Platinum URLs without the relevant review and approval gates.
