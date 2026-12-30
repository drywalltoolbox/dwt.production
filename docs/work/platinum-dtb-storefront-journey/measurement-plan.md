# Platinum × Drywall Toolbox: Measurement Plan

Status: proposed measurement design, based on read-only audit evidence collected December 29, 2026. No analytics or tag settings have been changed.

## Current evidence and limitation

- Drywall Toolbox Site Kit reports connected GA4 and Search Console access.
- For September 14–December 13, 2026, the connected GA4 report returned 4 sessions, 6 page views, 0 transactions, and 0 key events. A report filtered to Platinum page paths returned no rows.
- The GA4 property has `purchase`, `close_convert_lead`, and `qualify_lead` marked as key events. The repository contains data-layer emitters for `view_item`, `select_item`, `select_variant`, `add_to_cart`, `remove_from_cart`, and `begin_checkout`; purchase is intentionally left to the native WooCommerce receipt lifecycle.
- WooCommerce aggregate reporting returned orders in December, including one inside the GA4 window. Reconcile this gap before using GA4 conversion reports as a business baseline.
- No Platinum analytics data was available through the exposed read-only connector. Capture Platinum-side aggregate source traffic only after its reporting access and property are confirmed.

## Attribution design

Use a governed link registry for approved touchpoints. Use consistent campaign parameters, for example:

| Touchpoint | `utm_source` | `utm_medium` | `utm_campaign` |
| --- | --- | --- | --- |
| Platinum website | `platinum` | `site` | `parts_service_journey` |
| Package insert | `platinum` | `package` | `parts_service_journey` |
| Repair return material | `platinum` | `repair_return` | `parts_service_journey` |
| Approved email | `platinum` | `email` | `parts_service_journey` |

The values above are a naming proposal, not live links or authorization to print or send. Preserve these parameters through the destination route and verify campaign attribution in Drywall Toolbox analytics. Do not add cross-domain identity stitching, upload either company's customer list, or pass customer identifiers between properties. Keep reporting aggregate. Obtain the relevant consent and channel approvals before any marketing touchpoint.

## Proposed events

| Event | Fire when | Safe parameters |
| --- | --- | --- |
| `view_schematic` | A published schematic is rendered | brand ID, schematic ID, category ID, source campaign |
| `select_schematic_part` | A user selects a callout with a resolved canonical product | brand ID, schematic ID, callout ID, exact SKU, resolution state |
| `view_item` | Existing product-detail view emitter runs | Existing ecommerce item schema |
| `add_to_cart` | Existing cart mutation succeeds | Existing ecommerce item schema |
| `begin_checkout` | Existing checkout handoff starts | Existing ecommerce item schema; do not duplicate checkout or payment state |
| `repair_start` | Repair intake is opened from a source-tagged route | source campaign, selected package key if present; no repair ID or customer data |
| `repair_submit_success` | Authoritative repair intake confirms creation | source campaign, package key, outcome only; no repair ID, email, token, or free-text |
| `purchase` | Native WooCommerce order receipt confirms purchase | Existing authoritative ecommerce integration only; never emit a parallel SPA purchase |

These event names are proposed. Before implementation, compare them with deployed GTM and GA4 definitions, confirm consent behavior, and remove or map overlapping lead events. Client-side events must not claim server-owned success before the authoritative response.

## Monthly flywheel measures

1. **Platinum-sourced DTB demand:** sessions and product/parts/repair landings by approved campaign source, with landing-to-product, landing-to-repair, and purchase conversion.
2. **Platinum sales through DTB:** order count and revenue by Platinum line items, sourced from WooCommerce reporting, with a date and unit definition.
3. **Parts attach:** report same-order part attachment separately from 30/60/90-day follow-on part purchase after a Platinum tool purchase. Calculate within DTB's own commerce records; report aggregates only.
4. **Repeat purchasing:** 30/60/90-day repeat rate using DTB's own order data and a documented cohort definition. Do not export customer-level rows to Platinum.
5. **Schematic performance:** published schematic views, resolved callout selections, product detail visits, add-to-cart events, and conversion. Exclude unresolved callouts from purchase-rate denominators or show them as a separate coverage gap.
6. **Repair funnel:** repair landing visits, intake starts, successful submissions, quotes, customer approvals, completions, and repair-sourced parts orders. Use repair-system aggregates and avoid sharing identifiers.
7. **Multi-brand credibility:** mixed-brand order share and units by brand, measured from WooCommerce line items. Report the category mix alongside Platinum promotions so growth does not obscure the multi-brand proposition.
8. **Operational guardrails:** inventory freshness, unmapped SKU count, fulfillment-sync success, cancellation/stockout rate, and order-to-shipment timing. Do not interpret marketing conversion without this context.

## Baseline and validation sequence

1. Confirm each analytics property, owner access, timezone, consent configuration, and active GTM container on both domains.
2. Reconcile GA4 transaction counts with aggregate WooCommerce orders for matching dates; do not use customer-level exports in the report.
3. Record current source traffic, published Platinum tool and part coverage, schematic coverage, repair inquiries, and stock/fulfillment health with definitions and snapshot dates.
4. Validate proposed data-layer events in a non-customer preview. Do not create production customers, redeem coupons, or generate test orders. Do not send email or print inserts as part of measurement validation.
5. After a preview is approved, publish tracking only at the separately approved release gate. Recheck real rendered events, WooCommerce order totals, duplicate suppression, and privacy-safe aggregate reports before declaring the baseline live.
