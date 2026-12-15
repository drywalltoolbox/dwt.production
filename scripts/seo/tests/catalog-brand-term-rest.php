<?php
// Verify the REST boundary forwards the exact taxonomy filter to the catalog.
define( 'ABSPATH', __DIR__ );
function absint( $value ) { return abs( (int) $value ); }
function dtb_check_origin() { return true; }
function dtb_rate_limit_get( $key ) { return false; }
class WP_REST_Request {
	public function __construct( private array $params ) {}
	public function get_param( $key ) { return $this->params[ $key ] ?? null; }
	public function has_param( $key ) { return array_key_exists( $key, $this->params ); }
}
class WP_REST_Response {
	public function __construct( public array $data, public int $status ) {}
}
class DTB_CatalogProductRepository {
	public static array $filters = [];
	public static function find_ids( array $filters ): array {
		self::$filters = $filters;
		return [ 'ids' => [], 'page' => $filters['page'], 'perPage' => $filters['per_page'], 'total' => 0, 'totalPages' => 1 ];
	}
}
require dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Rest/CatalogProductsController.php';
foreach ( [ 'columbia-tools', 'tapetech', 'missing-brand' ] as $brand ) {
	$response = DTB_CatalogProductsController::handle( new WP_REST_Request( [ 'brand_term' => $brand, 'category' => 'flat-boxes', 'page' => 2 ] ) );
	if ( 200 !== $response->status || DTB_CatalogProductRepository::$filters['brand_term'] !== $brand
		|| 'flat-boxes' !== DTB_CatalogProductRepository::$filters['category'] || 2 !== DTB_CatalogProductRepository::$filters['page'] ) {
		throw new RuntimeException( 'REST brand filter was not forwarded.' );
	}
}
echo "Catalog REST brand filter checks passed.\n";
