# DTB WordPress Operations Bridge

An installable WordPress plugin that adds reusable, named MCP abilities for WordPress work delegated to Drywall Toolbox's existing services. It is designed to be installed beside the DTB MU plugins; it does not replace them or create a second persistence layer.

## What it enables

- Authenticated administrator access to bounded WordPress operations through the Abilities API.
- Full-page cache purge through the existing DTB cache control plane (the SiteGround page-cache target only).
- Verified upload of one TapeTech schematic page image (WebP, PNG, or JPEG, maximum 15 MB) into the Media Library with a canonical filename and SHA-256 check.
- Validated and digest-checked staging of the complete DTB v2 hotspot JSON into a bridge-owned source root that the existing DTB reader can resolve.
- Bounded TapeTech record readback, hotspot migration preview/apply, and schematic publishing through the existing DTB Schematics repository and application service.
- A reusable ability category where additional named DTB WordPress service operations can be added without granting raw database, filesystem, user-management, or arbitrary PHP access.

The connected WordPress MCP client continues to provide its existing WordPress content, catalog, media, and operator tools. This plugin adds only the missing DTB operations needed for the migration; it does not duplicate core WordPress CRUD or elevate the MCP user's role.

## Install

1. In WordPress Admin, open **Plugins → Add New Plugin → Upload Plugin**.
2. Upload `dtb-wordpress-operations-bridge.zip`, install, then activate it.
3. Refresh/reconnect the MCP WordPress tools so they discover the `dtb-wordpress-operations/*` abilities.
4. Run `status` first. The bridge requires WordPress 6.9+ Abilities API and the existing DTB MU-plugin services.

All abilities require an authenticated user with `manage_options`. Mutations are limited to TapeTech canonical IDs, at most 50 records per request; apply/publish operations require the caller to repeat the exact selected ID list. No sitewide capability grants are added.

## Operations

| Ability | Effect |
|---|---|
| `dtb-wordpress-operations/status` | Read bridge and dependency availability. |
| `dtb-wordpress-operations/cache-full-page-purge` | Purge the full-page cache through DTB's existing cache control plane. |
| `dtb-wordpress-operations/media-upload` | Store an approved page image; does not change schematic records. |
| `dtb-wordpress-operations/hotspot-dataset-stage` | Validate and stage enhanced schematic data JSON; does not change schematic records. |
| `dtb-wordpress-operations/schematic-records` | Read a bounded TapeTech record summary. |
| `dtb-wordpress-operations/schematic-hotspots-preview` | Preview hotspot data migration for selected existing records. |
| `dtb-wordpress-operations/schematic-hotspots-apply` | Apply selected hotspot migration after exact ID confirmation. |
| `dtb-wordpress-operations/schematic-publish` | Publish selected records after exact ID confirmation. |
| `dtb-wordpress-operations/schematic-retire` | Retire selected records after exact ID confirmation while preserving their records and source provenance. |

The standard DTB Schematics Workspace remains the authority for source reconciliation and its preview/commit workflow. After image upload, use that workspace to review reconciliation before changing domain records.
