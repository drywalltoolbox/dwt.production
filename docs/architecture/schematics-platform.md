# Schematics Platform

Status: active repository architecture. Runtime data and deployment state must be verified in a real WordPress environment.

## 1. Authority and ownership

`dtb-schematics` owns schematic identity, lifecycle, page relationships, hotspot datasets, product relationships, reconciliation, public projections, and the wp-admin control center.

The private `dtb_schematic` custom post type is the sole authority for whether a schematic exists and what it contains. It is persisted through `Infrastructure/SchematicRecordRepository.php` and mutated through application services. WordPress attachments, hotspot datasets, linked WooCommerce product IDs, REST responses, wp-admin views, and React screens are projections of that record.

WooCommerce remains authoritative for products and variations. On SiteGround, `wp-content/uploads/2026/schematics/` is the primary read-only runtime binary source. Other upload years are fallback candidates; the 2026 directory wins filename collisions. A local repository checkout may use `products/launch/media/schematics/` for deterministic development verification. React owns storefront presentation only.

Filesystem discovery treats only original diagram filenames as source rows. WordPress-generated responsive derivatives (`-{width}x{height}`, `-scaled`, and `-rotated`) remain attachment projections and are excluded, preventing attachment generation from changing the reconciliation manifest between batches.

## 2. Source-to-storefront flow

```text
SiteGround wp-content/uploads/2026/schematics/
  (or local products/launch/media/schematics/ verification source)
  -> SchematicSourceManifestReader
  -> RunSchematicOperation
  -> ReconcileSchematicSource / MigrateSchematicHotspotDatasets
  -> WordPress attachment projection
  -> dtb_schematic record and normalized hotspot/product relationships
  -> publication validation and catalog-version invalidation
  -> GET /dtb/v1/schematics
  -> GET /dtb/v1/schematics/{schematic_id}
  -> React SchematicsPage
```

The public API exposes only the collection and detail routes above. Collection entries include a compact ordered `pages` summary (`page_id`, `page_number`, official page `label`, and backend-normalized `route_slug`) for route, sitemap, and selector construction; the detail endpoint remains authoritative for full page media, callouts, and relationships. The private CPT is not public REST storage, and the frontend does not decide availability or publication. An authenticated operator-only `POST /dtb/v1/schematics/retire` transport delegates exact, explicitly confirmed TapeTech canonical IDs to the existing `dtb_schematic_run_operation()` lifecycle service; it requires the same selected IDs in `canonical_ids` and `confirm_canonical_ids` and accepts only currently published records. It creates no alternate persistence or lifecycle authority.

The detail response resolves exact schematic product relationships in one bounded server request. Each resolved part carries a compact read-only WooCommerce projection keyed by its stored product or variation ID: product identity, effective images, price, stock state, purchasability, and canonical destination. `dtb-catalog-platform` owns construction of that commerce projection; `dtb-schematics` owns attaching it to the stored relationship. React consumes it directly and uses SKU lookup only as backward compatibility for an older response. This prevents per-hotspot request waterfalls and keeps variation image inheritance aligned with the product-detail read model.

Schematic brand IDs use one canonical contract across API records, generated links, header navigation, and route state: `columbia`, `tape-tech`, `sur-pro`, `platinum`, `dura-stilts`, and `level5`. Customer-facing names are stored separately. Legacy route aliases such as `columbia-taping-tools`, `tapetech`, `surpro`, `platinum-drywall-tools`, `durastilts`, and `level-5` are accepted only as inbound compatibility values and are replaced with their canonical query value in the browser. Schematic record IDs retain their established immutable prefixes; in particular, TapeTech uses API brand ID `tape-tech` with record IDs prefixed `tapetech-`. Route construction and sitemap projection must use that explicit mapping rather than deriving a record ID prefix from the public brand ID.

Hotspot source JSON is read from the approved `frontend/public/brands/**/schematic_data*.json` repository source or its deployment-equivalent `/brands` root. The hotspot reader validates references against those fixed roots, enforces file/part/occurrence bounds, understands legacy and v2 source schemas, normalizes geometry, and never fabricates missing coordinates.

## 3. Schematics and Hotspots control center

The primary wp-admin interface is `Admin/Workspace/Workspace.php`. It is intentionally a small control center, not a diagram editor or hotspot-authoring studio.

Its primary surfaces are:

- Dashboard: bounded health summary and records needing attention.
- Catalog: searchable, paginated authoritative records with lifecycle and readiness.
- Record: pages/attachments, normalized hotspot state, exact product-link state, publication requirements, preview, and record-scoped operations.
- Operations and history: global reconciliation preview/commit and append-only operational results.

The `Admin/Diagnostics/HotspotResolver.php` surface supports hotspot/part diagnosis while source data is being reconciled. It does not introduce a second source of truth. `Application/DiagnoseSchematicHotspots.php` operates against authoritative schematic relationships and delegates all writes through `Application/ManageSchematicRecord.php`. Automatic repair is limited to the existing deterministic resolution contract: explicit preserved override, exact SKU, exact brand plus protected MPN, and explicit compatibility relationship. Fuzzy/title candidates are review-only and require an explicit operator decision.

The resolver also includes a read-only source-truth audit implemented by `Application/AuditSchematicHotspotSources.php`. It reads current `frontend/public/brands` hotspot files through the same approved source locator, reader, normalization, source grouping, and dataset-merge semantics used by `MigrateSchematicHotspotDatasets.php`. It compares current source interpretation to the persisted normalized projection and reports source drift, source-only/stored-only parts, dangling hotspot part references, invalid coordinates, duplicate hotspot identities, page mismatches, source read failures, and exact-resolution potential. Source audit findings never mutate the source files, WooCommerce products, protected identifiers, or schematic records.

The bounded optimizer is implemented by `Application/OptimizeSchematicHotspots.php` and `Admin/Diagnostics/HotspotOptimizerPanel.php`. It is invoked from the Hotspot Resolver and runs through `RunSchematicOperation.php` as `optimize_hotspots`. Preview mode performs no writes. Apply mode acquires the existing process-wide schematic commit lease, audits the current approved source data, runs the existing hotspot migration for every bounded authoritative record, refreshes deterministic part resolution, then classifies every remaining unresolved relationship into an operator work queue. Repeated part identities are collapsed across schematics so one catalog/source problem is shown once with its total relationship and hotspot impact.

The optimizer never creates WooCommerce products and never rewrites SKU, MPN, brand, or other protected catalog identifiers. Its commit path is restricted to the existing schematic dataset/relationship writes already owned by `MigrateSchematicHotspotDatasets.php` and `ManageSchematicRecord.php`. Exact SKU, exact brand+MPN, preserved explicit override, intentionally-not-sold state, and explicit compatibility remain the only automatic resolution mechanisms. MPN/brand conflicts, formatting similarities, title candidates, missing source identifiers, and absent catalog matches are diagnostic evidence only and are emitted with a required operator resolution.

When an expected source file is missing or unreadable, source projection is reported as `Not evaluable`, never `Aligned`. The optimizer records that source as an outstanding source-level issue and does not fabricate a part-level diagnosis from stale persisted data.

The dashboard reports whether the SiteGround 2026 directory is detected, its bounded image count, the effective source mode, and direct links to the public catalog endpoint and `/parts` storefront route. It never exposes an absolute server path.

The control center does not accept arbitrary filesystem paths, edit diagram graphics, edit hotspot coordinates, create products, or write post meta directly. It delegates mutations to application services and presents operator-scoped run results.

The Image Sync tool also exposes a fixed `Schematic diagrams — uploads/2026/schematics` pathway. It is an operator entry point only: its `Register & Link Schematics` action requires both Image Sync and Schematics permissions and delegates bounded preview/apply batches to `dtb_schematic_run_operation()`. Product-media registration and WooCommerce gallery services never process the schematic directory.

## 4. Operation contract

`Application/RunSchematicOperation.php` is the shared command boundary for wp-admin and reconciliation CLI work. Supported operation kinds are:

- `reconcile`: bounded source/attachment/record reconciliation;
- `migrate_hotspots`: normalize a selected record's source dataset and resolve its parts;
- `refresh_products`: refresh a selected record's exact WooCommerce product projection;
- `optimize_hotspots`: one-time all-record hotspot source synchronization, deterministic resolution, and unresolved-root-cause classification;
- `publish`, `retire`, and `refresh_public_projection`: lifecycle/public projection mutations serialized by the same commit lease.

Every operation has a UUID run identity, operator identity, dry-run/commit mode, bounded request and result payload, completion state, and activity record. Completed run options are non-autoloaded and retained through a bounded index. Optimizer output includes aggregate source/part/hotspot metrics, projected or applied exact repairs, source errors, root-cause counts, and a bounded resolution work queue. Run results are available only to the initiating operator.

Commit operations acquire a process-wide compare-and-swap lease. The owning run renews that lease between bounded records and stops before further writes if owner-verified renewal fails. Concurrent admin/CLI commits are rejected. WP-CLI reconciliation and hotspot migration use the same command boundary and lease. Dry runs use isolated in-memory cursor state and never read, reset, advance, or save the shared commit cursor.

Reconciliation never retires records by default. Retirement by source omission requires a separate explicitly reviewed full-pass policy; ordinary admin and CLI reconciliation pass `retire_uncovered => false`.

Reconciliation finalizes a canonical record only after its final manifest row has been processed. Finalization persists canonical brand/category IDs and customer-facing brand/category/title metadata, fills family metadata, refreshes linked WooCommerce IDs, migrates the normalized hotspot dataset, resolves parts through exact identifiers, compares expected manifest pages/checksums, and records live attachment descriptions. These completeness findings are diagnostic only. Synchronization never publishes a draft or demotes a published record. Only an explicit, authorized publish operation for exact schematic IDs makes records public; unresolved part links do not block publication and do not receive fabricated commerce destinations. Legacy `incomplete` lifecycle values are normalized to `draft` when read and are no longer a workflow state.

## 5. Security and write boundaries

- The admin page and every mutation require `dtb_schematics_can_manage()` and a WordPress nonce.
- The one-time optimizer apply action additionally requires an explicit server-validated confirmation value and the shared commit lease.
- Commit and lifecycle transitions require explicit server-validated confirmation.
- Record-scoped operations validate that the requested authoritative record exists.
- Operation names are allowlisted; selected IDs and batches are capped.
- Product relationships use exact WooCommerce identifiers. No fuzzy matching runs in public requests or automatic resolver writes.
- Review-only resolver/optimizer candidates never modify protected product SKU, MPN, brand, or other catalog identity fields.
- Public REST behavior and response shapes are unchanged by the control-center rebuild.
- Run results are readable only by the initiating operator.
- Errors and activity data are bounded; no credentials, payment data, or arbitrary browser-supplied paths are stored.
- Source manifest entries must be plain supported image filenames, attachment sources must remain inside WordPress uploads, and hotspot JSON references must resolve under approved `frontend/public/brands/` or deployment-equivalent `/brands` roots.
- Hotspot files and normalized part/hotspot counts have explicit resource limits. Failed normalized-dataset persistence compensates by restoring the prior record projection.
- The source-truth diagnostic is read-only and bounded; resolver mutations still pass through application services and the canonical schematic capability/nonce boundary.

## 6. Persistence and data impact

The rebuild introduces no new public schema and no catalog identifier migration. It adds non-autoloaded WordPress options for bounded operation-run results, a completed-run index, and the active commit lease. Existing schematic records, page definitions, hotspot datasets, activity rows, WooCommerce products, and public API shapes are preserved.

The source audit adds no persistence. It derives its report from current approved hotspot source files, persisted normalized schematic data, authoritative record page/part relationships, and read-only WooCommerce resolution lookups.

The optimizer adds no new domain persistence. Preview runs only store the existing bounded operation-run result/history. Apply runs may update normalized hotspot datasets and schematic part relationships through the established migration/application services, and record a `hotspot_one_time_optimizer` activity entry. WooCommerce product/catalog data is read-only throughout the optimizer.

No live reconciliation or migration is implied by repository changes. A commit action in wp-admin or WP-CLI is still an explicit runtime operation.

## 7. Recovery and rollback

- A failed run retains its bounded result and error for operator review.
- The commit lease expires after a bounded interval, is renewed only by its owning run, and can be replaced only through compare-and-swap logic.
- Dry-run results do not mutate the reconciliation cursor or domain data.
- Re-running attachment and record reconciliation relies on existing idempotent source identity and application services.
- The optimizer is retry-safe at the schematic layer because it delegates source synchronization to checksum/projection-aware hotspot migration and preserves explicit/not-sold decisions.
- Publication and retirement use the established lifecycle services; no direct CPT/meta rollback path is introduced.
- Code rollback restores the prior module files but does not reverse a commit already performed against a live database. Runtime data recovery must use the recorded run/activity evidence and WordPress backup procedures.

## 8. Operational limitations

This repository does not contain a live WordPress database. PHP syntax and static reconciliation checks can validate wiring and source identity, but they do not prove wp-admin rendering, database locking, attachment writes, WooCommerce resolution, or public REST responses in production. Those behaviors require a staged WordPress smoke run with real data and operator credentials.

## 9. Public storefront route and discoverability contract

Replacement-parts navigation follows a brand hub → tool group → dedicated tool-parts page workflow. Canonical brand hubs use `/parts/{brand}-parts` (for example `/parts/tapetech-parts`) and expose crawlable links grouped by the published schematic categories. A one-page schematic uses `/parts/{brand}-parts/{tool}-parts`. Once `capabilities.schematic_sheet_routes` is enabled in the deployed frontend route manifest, each distinct published page number of a multi-page schematic has one stable route at `/parts/{brand}-parts/{tool}-parts/{page-label}`. The page fragment comes from its authoritative page label, and duplicate labels receive a deterministic `-page-{number}` suffix. Duplicate records for the same page number are consolidated in the public projection; a specific sheet label takes precedence over a generic `Page N` label. Each clean sheet URL renders only that sheet diagram and callouts. Before the matching frontend route and Apache rewrite ship, multi-page families retain their family URL and `?page=` interaction state, which stays noindex. Actual WooCommerce products keep their existing `/products/{product-slug}` URLs. The two TapeTech 07TT sheets retain their established readable URLs: `/parts/tapetech-parts/tapetech-taper-body-parts` and `/parts/tapetech-parts/tapetech-taper-header-parts`.

Legacy `/parts/brands/{brand}` hub paths and `/parts/schematics/{brand}/{tool}` viewer paths permanently redirect to their corresponding canonical brand hub or tool-parts URL. Once sheet routes are enabled, legacy `?page={n}` states redirect to the matching clean sheet URL and `?page=1` is removed. Before that frontend release, page query state remains noindex and canonical to the family URL. Variant and other selector state remains non-indexable and canonical to the selected clean sheet or family URL; it does not create sitemap entries. Tool group/category selection is crawlable navigation and stays canonicalized to its brand hub. The sitemap contains published schematic-backed brand hubs and one family URL per schematic until sheet routes are enabled, then one URL per distinct public page number.

The server route renderer reads only the published DTB public projection. It emits meaningful initial HTML for the diagram, available size choices, and callout list. A callout links to a WooCommerce product only after the current product/variation object is confirmed published and has a canonical storefront destination. Unresolved or unlinked callouts remain descriptive text; no product, price, stock, or compatibility claim is inferred.

Trailing-slash requests redirect to the no-slash form, matching product route, sitemap, metadata, and structured URL conventions. Legacy `/schematics` routes and query-string links remain supported as redirects/aliases into the unified `/parts` experience.

The server renderer and sitemap inventory are guarded by `capabilities.schematic_detail_routes` in the deployed `storefront-public-routes.json` manifest. Clean multi-page sheet URLs additionally require `capabilities.schematic_sheet_routes`; keep it false until the matching React route and Apache rewrite are deployed together. Once enabled, the sitemap emits published brand hubs and exactly one canonical URL per distinct public page number. Schematic saves and public catalog version changes invalidate the sitemap generation.

The server renderer owns the first-response title, description, robots policy, canonical, and Open Graph URL. React's `SEOHead` updates the same marked head nodes during navigation and must not append a second copy of those tags. Tool page callout navigation remains within the existing schematic viewer; the full catalog below links only verified product matches to their existing product routes.