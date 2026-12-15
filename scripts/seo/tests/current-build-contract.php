<?php
/** Standalone contract checks for public route and sitemap projections. */
define( 'ABSPATH', __DIR__ . '/' );
function home_url( $path ) { return 'https://example.test' . $path; }
function wp_parse_url( $url, $component = -1 ) { return parse_url( $url, $component ); }
function wp_unslash( $value ) { return $value; }
function sanitize_text_field( $value ) { return trim( strip_tags( $value ) ); }
function sanitize_title( $value ) { return strtolower( str_replace( ' ', '-', $value ) ); }
function sanitize_key( $value ) { return strtolower( $value ); }
function absint( $value ) { return abs( (int) $value ); }
function update_meta_cache( ...$args ) {}
function add_action( ...$args ) {}
function add_filter( ...$args ) {}
function add_query_arg( $args, $url ) { return $url . '?' . http_build_query( $args ); }
function taxonomy_exists( $name ) { return 'product_brand' === $name; }
function get_term_by( $field, $value, $taxonomy ) {
	if ( 'product_visibility' === $taxonomy && 'exclude-from-catalog' === $value ) {
		return new WP_Term();
	}
	return 'product_brand' === $taxonomy && in_array( $value, [ 'columbia-tools', 'Columbia Tools' ], true )
		? new WP_Term() : false;
}
function get_post_meta( $id, $key, $single ) { return 2 === $id ? 'https://example.test/products/other' : ''; }
function get_post( $id ) { return new WP_Post( $id, 1 === $id ? 'first' : 'second' ); }
function get_post_modified_time( ...$args ) { return '2026-12-15T00:00:00Z'; }
class WP_Term { public int $term_id = 7; public int $term_taxonomy_id = 7; public string $slug = 'columbia-tools'; public string $name = 'Columbia Tools'; public string $taxonomy = 'product_brand'; }
class WP_Post { public function __construct( public int $ID, public string $post_name ) {} }
class WC_Product { public function __construct( private int $id ) {} public function get_id() { return $this->id; } }
class WP_Query {
	public static array $last = [];
	public array $posts = [ 1, 2 ];
	public function __construct( $args ) { self::$last = $args; }
}
class DTB_CatalogProductRepository {
	public static array $last = [];
	public static function find_ids( $filters ) { self::$last = $filters; return [ 'ids' => [ 1 ], 'totalPages' => 2 ]; }
}
function wc_get_products( $args ) { return [ new WC_Product( 1 ) ]; }

$base = dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/';
require $base . 'dtb-catalog-platform/Services/BrandNormalizer.php';
require $base . 'dtb-platform/Seo/ProductRoutePolicy.php';
require $base . 'dtb-platform/Seo/SitemapUrlRepository.php';
require $base . 'dtb-platform/Seo/StorefrontRouteRenderer.php';
function check_contract( $condition, $message ) { if ( ! $condition ) { throw new RuntimeException( $message ); } }

check_contract( DTB_ProductRoutePolicy::canonical_url( 'first', 'https://other.test/products/x' ) === home_url( '/products/first' ), 'Reject external canonical' );
check_contract( DTB_ProductRoutePolicy::canonical_url( 'first', 'https://example.test/products/other' ) === home_url( '/products/other' ), 'Honor same-origin canonical' );
$urls = DTB_SitemapUrlRepository::product_urls( 1 );
check_contract( count( $urls ) === 1 && $urls[0]['loc'] === home_url( '/products/first' ), 'Exclude noncanonical product URLs' );
check_contract( WP_Query::$last['tax_query'][0]['terms'] === [ 7 ], 'Visibility taxonomy must use term taxonomy ID' );

$route = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'taxonomy_route' );
check_contract( $route->invoke( null, '/parts/brands/columbia-tools/categories/flat-boxes' )['parts_category'] === 'flat-boxes', 'Parts category route' );
$query = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'taxonomy_products' );
$_GET = [ 'brand' => 'columbia-tools', 'page' => '2' ];
$query->invoke( null, 'product_cat', new WP_Term(), true, 2 );
check_contract( DTB_CatalogProductRepository::$last['brand_term'] === 'columbia-tools'
	&& DTB_CatalogProductRepository::$last['category'] === 'columbia-tools'
	&& DTB_CatalogProductRepository::$last['page'] === 2, 'Filtered category query' );
$page_url = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'catalog_page_url' );
check_contract( str_contains( $page_url->invoke( null, '/category/boxes', 2 ), 'brand=columbia-tools&page=2' ), 'Preserve filter in pagination' );
$_GET = [];
$query->invoke( null, 'product_brand', new WP_Term(), false, 1, true, 'flat-boxes' );
check_contract( DTB_CatalogProductRepository::$last['is_parts'] === 1
	&& DTB_CatalogProductRepository::$last['display_category'] === 'flat-boxes', 'Parts category query' );
echo "Current build route contracts passed.\n";
