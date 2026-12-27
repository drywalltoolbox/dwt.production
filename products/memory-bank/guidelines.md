# Drywall Toolbox — practical engineering context

Use this document for orientation. The [root engineering contract](../../AGENTS.md), current implementation, enforced tests and relevant owning documentation govern actual work. Resolve task-specific roles and methods through [.agents/registry.json](../../.agents/registry.json); do not treat this summary as a second policy.

## Work from the active path

Identify the customer or operator outcome, affected owner and actual route from UI to backend or provider. Trace existing behavior before editing; use the smallest complete change and focused verification appropriate to its consequences. Follow established conventions in the code being changed rather than assuming every module uses the same class structure, HTTP client, hook pattern, CSS organization or REST envelope.

## Customer experience and frontend

Build responsive, semantic interfaces with usable keyboard focus and clear loading, empty and error states. Keep server-owned commerce facts authoritative. Reuse existing API/session handling and interaction patterns where applicable; account for asynchronous requests and unmounts. Inspect the current routing and build setup rather than assuming all pages use one lazy-loading helper or all requests use a particular library.

## WordPress and commerce

Follow existing WordPress and WooCommerce conventions, respect capability and ownership checks, use supported APIs and preserve existing security boundaries. Do not edit WordPress core or third-party plugin internals as the DTB implementation mechanism. WooCommerce owns cart, checkout, storefront orders and refunds; preserve the full-document native Checkout Block handoff and provider-owned payment lifecycle. Keep payment-sensitive data out of DTB frontend code.

## Catalog, schematics and integrations

Preserve SKU, MPN, GTIN, part numbers, brand, compatibility and external IDs. Use manufacturer evidence and exact identities for parts and diagram resolution; avoid treating matching names as sufficient. WooCommerce determines current purchasability. Keep provider operations in their owning adapters and preserve ledger/event identity, captured-payment gating, retry behavior and `order_id + refund_id` for individual refunds.

## Verify and document

Use relevant tests and inspect runtime only when appropriate and accessible. Do not use real charges, shipments or refunds for tests; staging can share live commerce. Update owning documentation for durable contract changes and report what was actually checked, committed, deployed and observed. Avoid copying mutable settings or temporary task status into this directory.

## Sources and review

Summarized from [AGENTS.md](../../AGENTS.md) and the [registry](../../.agents/registry.json), reviewed against repository `main` at `f9e054e0756f9d8743f16fcb47974542a9542e1f` on 2026-12-27. Revisit when engineering contracts or task routing change.
