# Schematics synchronization and convergence

## Authority

DTB Schematics owns schematic records, page relationships, normalized hotspot projections, part relationships, lifecycle, and the public schematic API. WooCommerce remains product identity authority. Source image binaries under `wp-content/uploads/{year}/schematics` are reconciliation inputs; `frontend/public/brands/**/schematic_data*.json` is hotspot-source truth. Neither source tree is a second runtime schematic catalog.

## Operator workflow

The supported wp-admin workflow is:

1. Preview schematic synchronization.
2. Apply schematic synchronization in bounded resumable batches.
3. Preview hotspot JSON synchronization.
4. Apply hotspot JSON synchronization.
5. Resolve any deterministic product-link gaps through the existing resolver/optimizer workflow.
6. Publish only the exact schematic IDs the operator has approved; completeness and part-resolution findings remain diagnostics.

All commits go through `Application/RunSchematicOperation.php` and the process-wide schematic commit lease.

## Post-operation convergence

`Application/ConvergeSchematicProjection.php` runs after committed reconciliation, hotspot migration, product-link refresh, and hotspot optimization while the commit lease is still held.

For every touched canonical schematic it:

- refreshes the linked-product projection from the authoritative part relationships;
- re-evaluates canonical source-page requirements when the source package is available;
- re-evaluates completeness findings for operator diagnostics without changing lifecycle;
- never publishes a draft as a side effect of reconciliation or hotspot synchronization; and
- refreshes an already-published public projection when the committing operation changed projection inputs.

Only the exact-ID publish operation is an approval decision. Completeness findings and unresolved product links do not block that explicit decision. Published membership is controlled by lifecycle, and synchronization never publishes an unapproved record.

The source manifest is parsed and identity-resolved once per request during convergence. All-record hotspot synchronization therefore does not repeatedly rescan the complete source package for each schematic.

Completeness findings are surfaced as diagnostics and do not fail convergence or suppress an explicitly published record.

## Failure behavior

Convergence never fabricates identifiers, fuzzy-matches products, retires records, or publishes a draft. Retired records remain retired. Legacy `incomplete` lifecycle values are read as drafts and are not an available workflow state. An unavailable operational source package does not unpublish an already-published record.

## Idempotency

All convergence steps reuse existing idempotent application services. Re-running reconciliation, hotspot synchronization, or product linking is expected to converge on the same authoritative state without duplicate records, duplicate page relationships, or duplicate public side effects.
