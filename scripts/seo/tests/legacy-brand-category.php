<?php
/** Check legacy brand/category redirects without a WordPress runtime. */
define( 'ABSPATH', __DIR__ );
function add_action( ...$args ) {}
function add_filter( ...$args ) {}
function wp_unslash( $value ) { return stripslashes( $value ); }
function sanitize_text_field( $value ) { return trim( strip_tags( $value ) ); }
function is_admin() { return false; }
function wp_doing_ajax() { return false; }
function wp_is_json_request() { return false; }
function wp_parse_url( $url, $component ) { return parse_url( $url, $component ); }
function home_url( $path ) { return 'https://drywalltoolbox.com' . $path; }
function add_query_arg( $query, $url ) {
	$pairs = [];
	foreach ( $query as $key => $value ) { $pairs[] = $key . '=' . $value; }
	return $url . '?' . implode( '&', $pairs );
}
function nocache_headers() {}
class TestRedirect extends RuntimeException {
	public $status;
	public function __construct( $url, $status ) { parent::__construct( $url ); $this->status = $status; }
}
function wp_safe_redirect( $url, $status, $source ) { throw new TestRedirect( $url, $status ); }
require dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php';

$map = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'legacy_product_brand_category_query' );
$cases = [
	[ '/products/brands/columbia-tools/categories/flat-boxes', [], [ 'brand' => 'columbia-tools', 'display_category' => 'flat-boxes' ] ],
	[ '/products/brands/columbia-tools/categories/flat-boxes', [ 'brand' => 'other', 'display_category' => 'other', 'page' => '2', 'search' => 'box', 'dtb_storefront' => '1' ], [ 'brand' => 'columbia-tools', 'display_category' => 'flat-boxes', 'search' => 'box', 'page' => '2' ] ],
	[ '/products/brands/columbia-tools/categories/flat-boxes', [ 'page' => [ '2' ] ], [ 'brand' => 'columbia-tools', 'display_category' => 'flat-boxes' ] ],
	[ '/category/flat-boxes', [], null ],
	[ '/products/brands/columbia-tools/categories/../extra', [], null ],
];
foreach ( $cases as [ $path, $query, $expected ] ) {
	if ( $map->invoke( null, $path, $query ) !== $expected ) {
		throw new RuntimeException( 'Legacy brand/category mapping failed for ' . $path );
	}
}
foreach ( [ 'GET', 'HEAD' ] as $method ) {
	$_SERVER['REQUEST_METHOD'] = $method;
	$_SERVER['REQUEST_URI'] = '/products/brands/columbia-tools/categories/flat-boxes/?page=2';
	$_GET = [ 'dtb_storefront' => '1', 'page' => '2' ];
	try {
		DTB_StorefrontRouteRenderer::maybe_render();
		throw new RuntimeException( 'Expected a redirect.' );
	} catch ( TestRedirect $redirect ) {
		if ( 301 !== $redirect->status || 'https://drywalltoolbox.com/products?brand=columbia-tools&display_category=flat-boxes&page=2' !== $redirect->getMessage() ) {
			throw new RuntimeException( 'Unexpected redirect response.' );
		}
	}
}
$_SERVER['REQUEST_METHOD'] = 'GET';
$_SERVER['REQUEST_URI'] = '/products/brands/columbia-tools/categories/flat-boxes?search=A%26B';
$_GET = [ 'dtb_storefront' => '1', 'search' => 'A&B + C' ];
try {
	DTB_StorefrontRouteRenderer::maybe_render();
	throw new RuntimeException( 'Expected an encoded redirect.' );
} catch ( TestRedirect $redirect ) {
	if ( ! str_contains( $redirect->getMessage(), 'search=A%26B%20%2B%20C' ) ) {
		throw new RuntimeException( 'Redirect query values must be encoded.' );
	}
}
$rules = file_get_contents( dirname( __DIR__, 3 ) . '/frontend/.htaccess' );
if ( ! str_contains( $rules, 'RewriteRule ^products/brands/([a-z0-9_-]+)/categories/([a-z0-9_-]+)/?$ wp/index.php?dtb_storefront=1 [QSA,L]' ) ) {
	throw new RuntimeException( 'Legacy routes must reach the WordPress redirect handler.' );
}
echo count( $cases ) . " legacy route cases and Apache contract passed.\n";
