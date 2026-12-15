<?php
// Exercise the shared brand listing query without a WordPress database.
define( 'ABSPATH', __DIR__ );
class WP_Term {
	public function __construct( public int $term_id, public string $slug, public string $taxonomy ) {}
}
class WP_Query {
	public static array $queries = [];
	public array $posts = [ 11, 12 ];
	public int $found_posts = 30;
	public int $max_num_pages = 2;
	public function __construct( array $args ) { self::$queries[] = $args; }
}
function absint( $value ) { return abs( (int) $value ); }
function taxonomy_exists( $taxonomy ) { return 'product_brand' === $taxonomy; }
function sanitize_title( $value ) { return strtolower( str_replace( ' ', '-', $value ) ); }
function get_term_by( $field, $slug, $taxonomy ) {
	if ( 'product_brand' === $taxonomy && 'columbia-tools' === $slug ) {
		return new WP_Term( 7, $slug, $taxonomy );
	}
	return false;
}
function add_filter( ...$args ) {}
function remove_filter( ...$args ) {}
$wpdb = new stdClass();
$base = dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/';
require $base . 'dtb-catalog-platform/Services/BrandNormalizer.php';
require $base . 'dtb-catalog-platform/Infrastructure/CatalogProductRepository.php';

foreach ( [ 1, 2 ] as $page ) {
	$result = DTB_CatalogProductRepository::find_ids( [ 'brand_term' => 'columbia-tools', 'brand' => 'columbia-taping-tools', 'page' => $page, 'per_page' => 25 ] );
	$args = end( WP_Query::$queries );
	if ( $result['totalPages'] !== 2 || $args['paged'] !== $page || $args['posts_per_page'] !== 25
		|| $args['orderby'] !== [ 'menu_order' => 'ASC', 'ID' => 'ASC' ]
		|| $args['tax_query'][0]['taxonomy'] !== 'product_brand'
		|| $args['tax_query'][0]['terms'] !== [ 7 ] || isset( $args['dtb_parts_first'] ) ) {
		throw new RuntimeException( 'Brand listing query failed for page ' . $page );
	}
}
if ( ! DTB_BrandNormalizer::resolve_term( 'columbia-taping-tools' ) instanceof WP_Term ) {
	throw new RuntimeException( 'Canonical brand aliases must resolve to the existing taxonomy term.' );
}
$before = count( WP_Query::$queries );
$missing = DTB_CatalogProductRepository::find_ids( [ 'brand_term' => 'missing-brand' ] );
if ( $missing['ids'] !== [] || count( WP_Query::$queries ) !== $before ) {
	throw new RuntimeException( 'Unknown brand must not query the full catalog.' );
}
echo "Brand listing query checks passed.\n";
