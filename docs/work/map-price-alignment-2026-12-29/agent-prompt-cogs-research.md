# Agent prompt: verify missing product COGS

## Objective

Research every row in `products-cog-missing.csv` and its matching JSON file. Find the actual, supportable Drywall Toolbox cost of goods sold (COGS) for each exact product SKU. Update only COGS when evidence establishes the value. Keep unsupported values unresolved.

Use `published-product-prices-and-cogs.csv` and its JSON version for product identity and catalog context. Treat the missing-COG files as the complete work queue. Process every row, including products that appear difficult to identify.

## Required research

1. Confirm the exact product using brand, SKU, manufacturer part number, product name, and variation or pack details. Do not transfer a cost from a parent, sibling variation, similar name, or different pack size.
2. Search authorized DTB records and connected sources first: current supplier cost files, purchase orders, invoices, ERP or accounting records, and approved vendor feeds. Then search online for corroborating supplier or manufacturer information when useful.
3. A public retail price, MSRP, advertised price, Merchant Center benchmark, or competitor price is not COGS. A publicly visible wholesale price is not DTB’s actual COGS unless an authorized record confirms that DTB pays that amount for the exact item.
4. Follow the repository’s or approved finance source’s definition of COGS. Do not add or remove freight, duties, discounts, tax, handling, or pack costs unless the documented cost policy requires it. Confirm whether costs are per each, per pack, or per case before recording a value.
5. Prefer the latest valid cost record. Record its effective or transaction date and currency. If valid records conflict, investigate the discrepancy; do not average them or choose one without evidence.

## Evidence and decisions

For every row, create an evidence record with SKU, brand, product identity, candidate COGS, currency, unit basis, source title and direct URL or internal source reference, source date, access date, and decision status. Cite evidence that directly supports DTB’s cost. Do not include credentials, private customer data, or sensitive invoice details.

Use these statuses: `VERIFIED`, `UNRESOLVED_NO_COST_SOURCE`, `AMBIGUOUS_PRODUCT_MATCH`, `CONFLICTING_COST_SOURCES`, or `STALE_SOURCE`. Set COGS only for `VERIFIED` rows. For every other status, leave the COGS field blank and retain the row in the unresolved output. Never guess, infer from margin targets, or fabricate a value to complete the file.

## Deliverables

- An updated CSV and JSON for the COGS work queue, retaining the original rows and fields and changing only COGS for verified rows.
- A separate evidence file with one decision per input SKU and source citations.
- A short summary with counts verified, unresolved by status, and any source or identity blockers.

Preserve row identity, order where practical, currency formatting, and all other catalog fields. Check that every input row appears exactly once in the result. Do not update WooCommerce, publish prices, or change MAP, current price, or regular price. Report completion only after every row has a recorded decision.
