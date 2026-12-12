<?php
/**
 * Register the bounded WooCommerce check for canonical storefront product URLs.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

require_once dirname( __DIR__ ) . '/Infrastructure/WooProductRepository.php';

add_action( 'template_redirect', 'dtb_catalog_serve_storefront_product_route', 2 );

/**
 * Serve the React shell for an existing product at its canonical storefront path.
 * WordPress may resolve the same slug using WooCommerce's retired permalink base;
 * intercept the explicit public route before redirect_canonical runs.
 */
function dtb_catalog_serve_storefront_product_route(): void {
	if ( is_admin() || wp_doing_ajax() || wp_is_json_request() ) {
		return;
	}
	$method = strtoupper( (string) ( $_SERVER['REQUEST_METHOD'] ?? 'GET' ) );
	if ( ! in_array( $method, [ 'GET', 'HEAD' ], true ) ) {
		return;
	}

	$path       = (string) wp_parse_url( (string) ( $_SERVER['REQUEST_URI'] ?? '/' ), PHP_URL_PATH );
	$path       = '/' . trim( rawurldecode( $path ), '/' );
	$is_staging = str_starts_with( $path, '/staging/' );
	if ( $is_staging ) {
		$path = '/' . ltrim( substr( $path, strlen( '/staging' ) ), '/' );
	}

	$variation_id = 0;
	if ( preg_match( '~^/products/(?!brands(?:/|$))([a-zA-Z0-9_-]+)/variations/([0-9]+)$~D', $path, $matches ) ) {
		$slug         = sanitize_title( $matches[1] );
		$variation_id = absint( $matches[2] );
	} elseif ( preg_match( '~^/products/(?!brands(?:/|$))([a-zA-Z0-9_-]+)$~D', $path, $matches ) ) {
		$slug = sanitize_title( $matches[1] );
	} else {
		return;
	}
	$legacy_alias = $is_staging ? null : dtb_catalog_legacy_product_route_alias( $slug );
	$lookup_slug  = is_array( $legacy_alias ) ? (string) $legacy_alias['slug'] : $slug;
	$response = dtb_catalog_wc_get_response( 'wc/v3/products', [
		'slug'    => $lookup_slug,
		'status'  => 'publish',
		'_fields' => 'id,slug,status,name,type,short_description,description,sku,price,regular_price,sale_price,on_sale,date_on_sale_to,stock_status,images,categories,brands,meta_data',
	] );

	if ( ! $response instanceof WP_REST_Response || 200 !== $response->get_status() ) {
		status_header( 503 );
		header( 'Cache-Control: no-store, max-age=0' );
		header( 'Retry-After: 60' );
		exit;
	}

	$products = $response->get_data();
	if ( ! is_array( $products ) || empty( $products[0]['id'] ) || $lookup_slug !== (string) ( $products[0]['slug'] ?? '' ) ) {
		status_header( 404 );
		header( 'Cache-Control: public, max-age=60' );
		header( 'X-Robots-Tag: noindex, nofollow' );
		exit;
	}
	if ( is_array( $legacy_alias ) && ! dtb_catalog_product_route_has_identifier( $products[0], (string) $legacy_alias['identifier'] ) ) {
		status_header( 404 );
		header( 'Cache-Control: public, max-age=60' );
		header( 'X-Robots-Tag: noindex, nofollow' );
		exit;
	}
	if ( $variation_id > 0 ) {
		$variation = function_exists( 'wc_get_product' ) ? wc_get_product( $variation_id ) : null;
		if (
			! $variation instanceof WC_Product_Variation
			|| (int) $products[0]['id'] !== (int) $variation->get_parent_id()
			|| 'publish' !== $variation->get_status()
		) {
			status_header( 404 );
			header( 'Cache-Control: public, max-age=60' );
			header( 'X-Robots-Tag: noindex, nofollow' );
			exit;
		}
		$prefix = $is_staging ? '/staging' : '';
		$target = add_query_arg( 'variant', $variation_id, home_url( $prefix . '/products/' . rawurlencode( $lookup_slug ) ) );
		wp_safe_redirect( $target, 301, 'DTB canonical product variation route' );
		exit;
	}
	if ( is_array( $legacy_alias ) ) {
		wp_safe_redirect( home_url( '/products/' . rawurlencode( $lookup_slug ) ), 301, 'DTB legacy product slug route' );
		exit;
	}
	if ( ! $is_staging ) {
		if ( ! class_exists( 'DTB_StorefrontRouteRenderer' ) ) {
			status_header( 503 );
			header( 'Cache-Control: no-store, max-age=0' );
			header( 'Retry-After: 60' );
			exit;
		}
		DTB_StorefrontRouteRenderer::render_product( $products[0], $slug );
	}

	$shell = dirname( ABSPATH ) . ( $is_staging ? '/staging/index.html' : '/index.html' );
	if ( ! is_readable( $shell ) ) {
		status_header( 503 );
		header( 'Cache-Control: no-store, max-age=0' );
		header( 'Retry-After: 60' );
		exit;
	}

	status_header( 200 );
	header( 'Content-Type: text/html; charset=' . get_option( 'blog_charset' ) );
	if ( 'HEAD' !== $method ) {
		readfile( $shell );
	}
	exit;
}

/**
 * Explicit historical product paths verified against a current SKU or MPN.
 *
 * @return array{slug:string,identifier:string}|null
 */
function dtb_catalog_legacy_product_route_alias( string $slug ): ?array {
	$aliases = [
		'columbia-tools-cfb3-side-plate' => [ 'slug' => 'side-plate', 'identifier' => 'CFB3' ],
		'columbia-tools-door-spring' => [ 'slug' => 'door-spring', 'identifier' => 'FFB17' ],
		'columbia-tools-door-stop-cfb11a' => [ 'slug' => 'door-stop', 'identifier' => 'CFB11A' ],
		'columbia-tools-ffb9-flat-finishing-box-blade' => [ 'slug' => 'flat-finishing-box-blade', 'identifier' => 'FFB9' ],
		'columbia-tools-hns7-hinged-nailspotter-blade' => [ 'slug' => 'hinged-nailspotter-blade', 'identifier' => 'HNS7' ],
		'columbia-tools-nylatron-bushing-hffb4d' => [ 'slug' => 'nylatron-bushing', 'identifier' => 'HFFB4D' ],
		'columbia-tools-o-ring-ct121a' => [ 'slug' => 'o-ring', 'identifier' => 'CT121A' ],
		'columbia-tools-return-spring-ah1b' => [ 'slug' => 'return-spring', 'identifier' => 'AH1B' ],
		'taper-piston-cup-also-cmt7' => [ 'slug' => 'taper-piston-cup', 'identifier' => 'CT111' ],
		'platinum-10-flat-box-door-rubber-wiper-gasket-2nd-generation-fb-26-10' => [ 'slug' => 'platinum-10-flat-box-door-rubber-wiper-gasket-2nd-generation', 'identifier' => 'FB-26-10' ],
		'platinum-2-inch-3-inch-nail-spotter-domed-hex-cap-nut-ns-34' => [ 'slug' => 'platinum-2-inch-3-inch-nail-spotter-domed-hex-cap-nut', 'identifier' => 'NS-34' ],
		'platinum-2-inch-3-inch-nail-spotter-linkage-arm-assembly-ns-33' => [ 'slug' => 'platinum-2-inch-3-inch-nail-spotter-linkage-arm-assembly', 'identifier' => 'NS-33' ],
		'platinum-2-inch-3-inch-nail-spotter-pivot-spacer-sleeve-ns-30' => [ 'slug' => 'platinum-2-inch-3-inch-nail-spotter-pivot-spacer-sleeve', 'identifier' => 'NS-30' ],
		'platinum-2-inch-3-inch-nail-spotter-split-nylon-flange-bushing-ns-31' => [ 'slug' => 'platinum-2-inch-3-inch-nail-spotter-split-nylon-flange-bushing', 'identifier' => 'NS-31' ],
		'platinum-compound-pump-discharge-tube-cp-20' => [ 'slug' => 'platinum-compound-pump-discharge-tube', 'identifier' => 'CP-20' ],
		'platinum-compound-pump-foot-bracket-cp-2' => [ 'slug' => 'platinum-compound-pump-foot-bracket', 'identifier' => 'CP-2' ],
		'platinum-compound-pump-handle-pin-cp-7' => [ 'slug' => 'platinum-compound-pump-handle-pin', 'identifier' => 'CP-7' ],
		'platinum-compound-pump-handle-with-ball-knob-cp-39' => [ 'slug' => 'platinum-compound-pump-handle-with-ball-knob', 'identifier' => 'CP-39' ],
		'platinum-compound-pump-intake-screen-cp-56' => [ 'slug' => 'platinum-compound-pump-intake-screen', 'identifier' => 'CP-56' ],
		'platinum-compound-pump-large-nut-cp-32' => [ 'slug' => 'platinum-compound-pump-large-nut', 'identifier' => 'CP-32' ],
		'platinum-compound-pump-nylon-insert-lock-nut-cp-50' => [ 'slug' => 'platinum-compound-pump-nylon-insert-lock-nut', 'identifier' => 'CP-50' ],
		'platinum-compound-pump-quick-release-cylinder-clamp-cp-11' => [ 'slug' => 'platinum-compound-pump-quick-release-cylinder-clamp', 'identifier' => 'CP-11' ],
		'platinum-compound-pump-screen-wing-nut-cp-59' => [ 'slug' => 'platinum-compound-pump-screen-wing-nut', 'identifier' => 'CP-59' ],
		'platinum-compound-pump-u-cup-seal-cp-26' => [ 'slug' => 'platinum-compound-pump-u-cup-seal', 'identifier' => 'CP-26' ],
		'platinum-compound-pump-valve-disc-cp-45' => [ 'slug' => 'platinum-compound-pump-valve-disc', 'identifier' => 'CP-45' ],
	];
	return $aliases[ $slug ] ?? null;
}

/** Confirm a historical route still points at the same authoritative catalog item. */
function dtb_catalog_product_route_has_identifier( array $product, string $expected ): bool {
	if ( $expected === trim( (string) ( $product['sku'] ?? '' ) ) ) {
		return true;
	}
	foreach ( (array) ( $product['meta_data'] ?? [] ) as $entry ) {
		if ( is_array( $entry ) && '_dtb_mpn' === (string) ( $entry['key'] ?? '' ) && $expected === trim( (string) ( $entry['value'] ?? '' ) ) ) {
			return true;
		}
	}
	return false;
}
