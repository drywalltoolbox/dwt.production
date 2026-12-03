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
	$response = dtb_catalog_wc_get_response( 'wc/v3/products', [
		'slug'    => $slug,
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
	if ( ! is_array( $products ) || empty( $products[0]['id'] ) || $slug !== (string) ( $products[0]['slug'] ?? '' ) ) {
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
		$target = add_query_arg( 'variant', $variation_id, home_url( $prefix . '/products/' . rawurlencode( $slug ) ) );
		wp_safe_redirect( $target, 301, 'DTB canonical product variation route' );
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
