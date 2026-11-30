<?php
/**
 * DTB deployment safety bootstrap.
 *
 * Backend WordPress source is maintained in Git and deployed through the
 * connected MCP DTB managed-file tools. This module deliberately exposes no
 * GitHub workflow dispatch, webhook, release, or rollback endpoints.
 *
 * Keep the runtime theme guard active; it protects WordPress startup when a
 * configured theme directory is missing without mutating stored settings.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

require_once __DIR__ . '/Infrastructure/ThemeRuntimeGuard.php';
