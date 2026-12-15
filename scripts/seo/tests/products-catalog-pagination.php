<?php
// Standalone checks for bounded public catalog pagination and ordered hydration.
define( 'ABSPATH', __DIR__ );
function add_action( ...$args ) {}
function add_filter( ...$args ) {}
function esc_html( $value ) { return htmlspecialchars( (string) $value, ENT_QUOTES ); }
function esc_attr( $value ) { return esc_html( $value ); }
function esc_url( $value ) { return esc_html( $value ); }
function home_url( $path ) { return 'https://drywalltoolbox.com' . $path; }
function add_query_arg( $args, $url ) { return $url . '?' . http_build_query( $args ); }
function sanitize_key( $value ) { return strtolower( $value ); }
function absint( $value ) { return abs( (int) $value ); }
class WC_Product {
    public function __construct( private int $id ) {}
    public function get_id() { return $this->id; }
    public function get_slug() { return 'product-' . $this->id; }
    public function get_name() { return 'Product ' . $this->id; }
}
class DTB_CatalogProductRepository {
    public static array $last = [];
    public static function find_ids( array $filters ) {
        self::$last = $filters;
        return [ 'ids' => [ 12, 11 ], 'totalPages' => 3 ];
    }
}
function wc_get_products( $args ) {
    if ( 2 !== $args['limit'] || [ 12, 11 ] !== $args['include'] ) {
        throw new RuntimeException( 'Unbounded hydration.' );
    }
    return [ new WC_Product( 11 ), new WC_Product( 12 ) ];
}
require dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php';
$policy = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'products_pagination_policy' );
foreach ( [
    [ [], 1, false ], [ [ 'page' => '1' ], 1, true ], [ [ 'page' => '2' ], 2, false ],
    [ [ 'page' => '100' ], 100, false ], [ [ 'page' => '101' ], 1, true ],
    [ [ 'page' => '0' ], 1, true ], [ [ 'page' => [ '2' ] ], 1, true ],
] as [ $query, $page, $noindex ] ) {
    if ( $policy->invoke( null, $query ) !== [ 'page' => $page, 'noindex' => $noindex ] ) {
        throw new RuntimeException( 'Catalog pagination policy failed.' );
    }
}
$read = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'products_catalog_page' );
$result = $read->invoke( null, 2 );
if ( DTB_CatalogProductRepository::$last !== [ 'page' => 2, 'per_page' => 25, 'sort' => 'popular', 'include_total' => true ]
    || $result['max_pages'] !== 3 || array_map( fn( $p ) => $p->get_id(), $result['products'] ) !== [ 12, 11 ] ) {
    throw new RuntimeException( 'Catalog page query or order failed.' );
}
$_GET = [];
$render = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'render_content' );
$html = $render->invoke( null, [ 'heading' => 'Products', 'intro' => 'Browse', 'sections' => [], 'links' => [] ], '/products', $result );
foreach ( [ '/products/product-12', '/products/product-11', '/products', '/products?page=3' ] as $url ) {
    if ( ! str_contains( $html, $url ) ) {
        throw new RuntimeException( 'Missing crawlable link: ' . $url );
    }
}
if ( ! str_contains( $html, 'rel="next"' ) || ! str_contains( $html, 'rel="prev"' ) ) {
    throw new RuntimeException( 'Missing pagination anchors.' );
}
echo "Public catalog pagination checks passed.\n";
