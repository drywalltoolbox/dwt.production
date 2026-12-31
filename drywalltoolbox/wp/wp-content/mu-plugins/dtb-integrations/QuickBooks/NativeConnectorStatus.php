<?php
/**
 * QuickBooks — native connector status (read-only).
 *
 * Single-integration architecture (2026-12-30): QuickBooks Online's native
 * "Connect to WooCommerce" connector is the ONLY QuickBooks integration.
 * It owns all order/invoice/payment/refund/item/customer sync. DTB custom
 * code must never write to QuickBooks, run a competing OAuth flow, or queue
 * QuickBooks jobs. This file is the entire remaining DTB QuickBooks surface:
 * a fail-closed guard for legacy callers plus a read-only status descriptor
 * for admin display. Historical order/repair meta is preserved untouched.
 *
 * See docs/integrations/quickbooks-single-integration-architecture.md.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'dtb_qbo_exports_paused' ) ) {
	/**
	 * Legacy guard retained for existing callers. Always true: DTB custom
	 * QuickBooks writes are permanently disabled under the single-integration
	 * architecture; the Intuit native connector owns WooCommerce sales sync.
	 */
	function dtb_qbo_exports_paused(): bool {
		return true;
	}
}

if ( ! function_exists( 'dtb_qbo_native_connector_status' ) ) {
	/**
	 * Read-only descriptor of the native-connector arrangement for admin
	 * display. Performs no API calls and reads no credentials.
	 *
	 * @return array{integration:string,owner:string,custom_writes_enabled:bool,label:string}
	 */
	function dtb_qbo_native_connector_status(): array {
		return [
			'integration'           => 'quickbooks_native_woocommerce_connector',
			'owner'                 => 'intuit_connect_to_woocommerce',
			'custom_writes_enabled' => false,
			'label'                 => __( 'QuickBooks (Intuit native connector)', 'drywall-toolbox' ),
		];
	}
}
