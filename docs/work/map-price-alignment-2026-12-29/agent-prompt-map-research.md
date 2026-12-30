# Agent prompt: verify missing official MAP prices

## Objective

Research every row in `products-map-missing.csv` and its matching JSON file. Find the current, official manufacturer Minimum Advertised Price (MAP) for each exact product SKU when one is published. Update only the MAP Price field when authoritative evidence supports the value. Keep unsupported values unresolved.

Use `published-product-prices-and-cogs.csv` and its JSON version for product identity and catalog context. Treat the missing-MAP files as the complete work queue. A current MAP field of `$0.00` means no verified positive MAP is recorded; it does not prove that the manufacturer has no MAP.

## Required research

1. Confirm the exact brand, SKU, manufacturer part number, product name, variation, dimensions, and pack quantity. Do not apply a parent product’s MAP to a child variation or borrow a value from a similar SKU.
2. Search the manufacturer’s current official MAP policy, price list, dealer portal, product documentation, or written manufacturer confirmation first. Search authorized distributor documents only when they explicitly identify the value as manufacturer MAP and clearly cover the exact item and region.
3. Search multiple exact identifiers and source types before deciding a value is unavailable. Check document dates, effective dates, region, currency, variant, and pack basis. Prefer current sources; label dated historical evidence as stale unless its continued validity is confirmed.
4. Do not confuse MAP with MSRP, list price, wholesale cost, retail selling price, sale price, Google’s price benchmark, or a competitor’s advertised price. These are not interchangeable.
5. When sources disagree, verify the source’s authority and effective date. Do not average values or choose the most convenient price. Leave the row unresolved if the conflict cannot be resolved.

## Evidence and decisions

For every row, create an evidence record with SKU, brand, exact product or variation identity, MAP value, currency, region, unit or pack basis, source title, direct URL or internal source reference, publication or effective date, access date, and decision status. The source must explicitly support MAP, not merely show a price.

Use these statuses: `VERIFIED_MAP`, `EXPLICITLY_NO_MAP`, `UNRESOLVED_NO_AUTHORITATIVE_SOURCE`, `AMBIGUOUS_PRODUCT_MATCH`, `CONFLICTING_MAP_SOURCES`, or `STALE_SOURCE`. Set a positive MAP value only for `VERIFIED_MAP`. Keep `$0.00` for `EXPLICITLY_NO_MAP` and unresolved rows, and distinguish those statuses in the evidence file. Never turn lack of search results into proof that no MAP exists.

## Deliverables

- An updated CSV and JSON for the MAP work queue, retaining the original rows and fields and changing only MAP Price for verified products.
- A separate evidence file with one decision per input SKU and source citations.
- A short summary with counts verified, explicitly without MAP, unresolved by status, and any source or identity blockers.

Preserve row identity, order where practical, currency formatting, and all other catalog fields. Check that every input row appears exactly once in the result. Do not change current prices, regular prices, COGS, or WooCommerce records. Report completion only after every row has a recorded decision.
