# QuickBooks Single-Integration Architecture

Date: 2026-12-30. Decision: Elliott — one QuickBooks integration/connection only.

## Architecture

QuickBooks Online's native **Connect to WooCommerce** connector is the sole
QuickBooks integration. It owns all WooCommerce → QuickBooks sync: orders,
invoices, payments, refunds, items (matched by SKU, non-inventoried), and
customers. Configured 2026-12-30: orders from 2026-01-01; statuses
Processing/Shipped/Completed/Refunded; Sales invoice + sync payments;
deposit to Undeposited funds; fees to Payment processing fees; inventory
sync to WooCommerce OFF.

DTB custom code is **not** a QuickBooks integration. It holds no QuickBooks
API client, OAuth flow, credentials, webhook receiver, queue, cron, admin
page, or manual-push/retry action. The only remaining DTB QuickBooks code is
`dtb-integrations/QuickBooks/NativeConnectorStatus.php`: a fail-closed
`dtb_qbo_exports_paused()` guard for legacy callers and a read-only status
descriptor. Legacy already-scheduled `dtb_order_sync_quickbooks` /
`dtb_repair_sync_quickbooks` jobs drain as no-ops; enqueue/retry of those
job types is refused. Historical order/repair meta and event history are
preserved read-only; admin labels read "QuickBooks (native)" /
"QuickBooks (Intuit native connector)".

## Source-of-truth matrix

| Concern | Owner |
|---|---|
| Products, prices, cart, checkout, orders, payments, refunds | WooCommerce |
| Fulfilment, pick/pack/ship, inventory quantities | Veeqo |
| Books: invoices, payments, fees, tax liability, P&L, reconciliation | QuickBooks Online |
| WooCommerce → QuickBooks sync (all of it) | Intuit native connector |
| Order events, notifications, Veeqo jobs | DTB order platform |

Never add a second QuickBooks writer. Gaps (fee posting, tax split, COGS)
are solved inside the native connector's configuration and WooCommerce data
(SKU, cost, tax class), not with a parallel DTB sync.

## What was disabled/removed (2026-12-30)

- Deleted custom QuickBooks client/OAuth/admin/REST/webhook/accounting/
  item-mapping/sync code and assets under `dtb-integrations/QuickBooks/`
  (git history preserves them) and the OperationalPipeline QuickBooks
  pipeline/job-override/queue controller.
- Bootstrap loads only `NativeConnectorStatus.php` for QuickBooks.
- Removed QuickBooks enqueue from order processing, refunds, marketplace
  materialization, repair workflow, and the daily QBO cron.
- Removed Retry QuickBooks Sync actions (bulk, metabox, REST), the
  QuickBooks admin nav item/page, and the Integration Settings QuickBooks
  credential card/save handler (replaced with a read-only native notice).
- Veeqo and all other integrations untouched. No DB/meta deletion.

## Deployment & verification (Elliott, manual WordPress deploy)

Code commit/push does not deploy WordPress. After Elliott deploys:

1. WP Admin loads with no QuickBooks menu/settings card; Integration
   Settings shows the read-only native-connector notice.
2. Order list/detail shows QuickBooks (native) status; no Retry QuickBooks
   action anywhere.
3. Place/observe a real order: it appears in QuickBooks via the native
   connector only (Integration transactions), with no DTB queue job.
4. Verify invoice anatomy in QuickBooks (merchandise, tax to Sales tax
   payable, shipping income, WooPayments fee to Payment processing fees,
   payment to Undeposited funds) and reconcile payouts against Undeposited
   funds once the bank account is connected.
5. Confirm no duplicate invoice for orders already imported by the
   connector (e.g. DTB-37697).

Former `DTB_QBO_*` wp-config constants and `dtb_qbo_*` options are unused;
removing them is optional cleanup at Elliott's discretion.
