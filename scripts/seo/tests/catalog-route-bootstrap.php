<?php
// Run once per path to verify the actual public-request bootstrap branch.
define( 'ABSPATH', __DIR__ );
function dtb_is_admin_or_rest_request() { return false; }
function wp_parse_url( $url, $component = -1 ) { return parse_url( $url, $component ); }
$_SERVER['REQUEST_URI'] = $argv[1] ?? '/';
require dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/bootstrap.php';
$expected = '1' === ( $argv[2] ?? '0' );
foreach ( [ 'DTB_CatalogProductRepository', 'DTB_BrandNormalizer', 'DTB_ProductMeta', 'DTB_CategoryNormalizer' ] as $class ) {
	if ( class_exists( $class, false ) !== $expected ) {
		throw new RuntimeException( 'Unexpected catalog dependency state for ' . $_SERVER['REQUEST_URI'] . ': ' . $class );
	}
}
echo "Catalog route bootstrap passed.\n";
