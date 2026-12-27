# Drywall Toolbox — repository and system map

This is an orientation map, not an inventory or independent architecture contract. Inspect the active execution path and owning documentation for the task.

## Repository

| Location | Purpose |
| --- | --- |
| [frontend/](../../frontend/) | React storefront, routes, UI, client state and API presentation. |
| [drywalltoolbox/wp/wp-content/mu-plugins/](../../drywalltoolbox/wp/wp-content/mu-plugins/) | DTB backend modules. [00-dtb-loader.php](../../drywalltoolbox/wp/wp-content/mu-plugins/00-dtb-loader.php) is their composition root. |
| [drywalltoolbox/wp/wp-content/themes/drywall-toolbox/](../../drywalltoolbox/wp/wp-content/themes/drywall-toolbox/) | Tracked theme integration, including native storefront integration where applicable. |
| [products/](../) | Catalog source materials, including `catalog/`, `launch/`, `logos/`, `dev/` and `archive/`; assess a file's role before using it as current input. |
| [scripts/](../../scripts/) | Deterministic operational and development tooling. |
| [docs/](../../docs/) | Durable architecture, interface and operational documentation. |
| [.agents/](../../.agents/) | Repository-owned task routing, roles, skills and workflows; [registry.json](../../.agents/registry.json) is the routing registry. |
| [.github/workflows/](../../.github/workflows/) | Repository automation; inspect the relevant workflow for actual triggers and targets. |

## Runtime responsibilities

React presents the customer experience. WooCommerce owns runtime products, cart/session, checkout, orders, refunds, totals and payment state. DTB MU plugins provide backend domain behavior and integration orchestration. Action Scheduler executes asynchronous work. Veeqo owns inventory and fulfillment; QuickBooks owns accounting projection. Payment providers own their payment collection, authentication and capture semantics.

The checkout path is Store API cart/session → full-document native WooCommerce checkout and Checkout Block → provider payment → WooCommerce order → DTB event ledger → `dtb-orders` queue → downstream integrations. React is not a second order-creation or checkout authority.

## Backend navigation

The loader currently composes `dtb-platform`, `dtb-catalog-platform`, `dtb-commerce`, `dtb-order-platform`, `dtb-schematics`, `dtb-media`, `dtb-marketing`, `dtb-repair-service`, `dtb-integrations`, `dtb-support`, `dtb-returns`, `dtb-deployment` and `dtb-visual-designer`. Consult each module's bootstrap and active implementation for actual components and dependencies; do not assume identical directory layers or that a loaded module is configured in production.

## Sources and review

Derived from [AGENTS.md](../../AGENTS.md), [the loader](../../drywalltoolbox/wp/wp-content/mu-plugins/00-dtb-loader.php) and repository directory listings at `f9e054e0756f9d8743f16fcb47974542a9542e1f`, reviewed 2026-12-27. Update when ownership, composition or major repository layout changes; active source and owning documents take precedence.
