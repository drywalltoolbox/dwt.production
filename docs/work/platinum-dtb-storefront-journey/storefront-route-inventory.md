# Platinum × Drywall Toolbox: Public Journey Route Inventory

Read-only HTTP and page-content review, December 29, 2026. Route status is current observation, not an approval to change the route.

## Sampled customer entry points

| Store | Current route | HTTP | Observed customer path | Design consequence |
| --- | --- | ---: | --- | --- |
| Platinum | `/` | 200 | Brand homepage links into Platinum's shop and schematics, promotes parts/repair kits, and states a “5-Year USA Warranty.” | Keep the brand story and storefront on Platinum; add selective DTB routes where useful. Verify authoritative warranty terms before repeating the claim on DTB. |
| Platinum | `/shop/` | 200 | Platinum's own product catalog exposes cart and checkout. The page reports 65 results. | Preserve this independent storefront in the preview. Any purchase-channel change requires an explicit, separately approved decision. |
| Platinum | `/schematics/` | 200 | Page describes an interactive parts library. Static page content does not make a clear DTB destination visible; the rendered interaction still needs human mobile-browser review. | Keep the entry point useful until DTB diagrams and exact destinations are ready; no redirect yet. |
| Platinum | `/product-category/parts/compound-pump-parts/` | 200 | Fresh page extraction reports four results with add-to-cart. An earlier same-day Store API query returned five products; PLATMCP product-query access was denied, so count parity is unresolved. | Neither count proves coverage of 46 DTB callouts. Keep Platinum's storefront; add a targeted DTB parts route only after exact identity and operating-handoff review. |
| Platinum | `/contact/` | 200 | Public contact page offers phone, email, and a form for purchase questions. | Confirm repair and warranty handoff owners before linking this page into a service journey. |
| Platinum | `/refund_returns/` | 200 | Public return and refund policy page. | Review policy alignment and retailer responsibility before any cross-store language changes. |
| Drywall Toolbox | `/products/brands/platinum-drywall-tools` | 200 | Platinum brand catalog page with product-category navigation. | Use as a complementary DTB discovery and cross-shopping destination; keep other brands prominent in the broader storefront. |
| Drywall Toolbox | `/products/brands/platinum` | 301 → canonical brand route | Redirects to `/products/brands/platinum-drywall-tools`, which returns 200. | The supplied brief's sampled DTB brand-URL issue is already fixed. Do not repeat or replace this redirect as part of Platinum migration. |
| Drywall Toolbox | `/parts/platinum-drywall-tools-parts/pumps/compound-pump-parts` | 200 | Rendered fetch says zero purchasable parts; direct HTML fallback includes 46 unverified callouts. | Repair data relationships and verify both rendered/fallback states before routing Platinum users here as a complete parts solution. |
| Drywall Toolbox | `/repairs` | 200 | Repair landing page links to intake and packages and describes a shared intake/shipping/approval/tracking flow. | Verify live operational ownership/capacity before Platinum promotes repair intake. |

## Coverage limits

- The full Platinum sitemap baseline is now captured in [platinum-sitemap-url-inventory.csv](platinum-sitemap-url-inventory.csv): 274 sitemap rows and 273 unique URLs across nine child sitemaps. It includes 82 unique product URLs; the product sitemap also repeats `/shop/`, which is separately listed in the page sitemap. The file keeps every URL unmapped until an exact destination and approval exist.
- The 82 product URLs are reconciled against the public Store API in [platinum-product-page-reconciliation.csv](platinum-product-page-reconciliation.csv). Fourteen routes are missing from the 68-record Store API collection; each still returns 200. A further [14-row page review](platinum-sitemap-only-product-pages.csv) captures each page's product JSON-LD SKU/availability and exact DTB SKU result. Ten have an exact published DTB SKU match; three have no exact DTB match; one has no SKU.
- The sitemap baseline is not yet a complete off-site URL/asset inventory: linked PDF files and other media may not appear as sitemap URLs, and inbound link/Search Console data is unavailable through the connected Platinum account. Review those sources before retiring or redirecting any Platinum route.
- This remains a journey-focused status table, not a full redirect inventory. The CSV is a complete sitemap URL inventory; a redirect plan still requires exact DTB destination evidence for every route.
- Public URL discovery surfaced standalone Platinum schematic PDFs and the return-policy route. It did not surface a dedicated Platinum repair page; that does not rule out private or unindexed workflows.
- HTTP 200 proves route response only. It does not establish the full mobile interaction, product availability, fitment, checkout correctness, fulfillment readiness, or content approval.
- The inventory contains no customer data and makes no live changes.
