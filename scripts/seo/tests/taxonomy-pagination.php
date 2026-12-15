<?php
// Standalone regression checks for the storefront's public pagination policy.
define( 'ABSPATH', __DIR__ );
function add_action( ...$args ) {}
function add_filter( ...$args ) {}
require dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php';

$policy = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'taxonomy_pagination_policy' );
$cases = [
	[ [], false, true, false, 1, false ],
	[ [ 'page' => '2' ], false, true, false, 2, false ],
	[ [ 'page' => '100' ], false, true, false, 100, false ],
	[ [ 'page' => '1' ], false, true, false, 1, true ],
	[ [ 'page' => '0' ], false, true, false, 1, true ],
	[ [ 'page' => '101' ], false, true, false, 1, true ],
	[ [ 'page' => [ '2' ] ], false, true, false, 1, true ],
	[ [ 'page' => '2', 'per_page' => '50' ], false, true, false, 2, true ],
	[ [ 'page' => '2' ], false, true, true, 2, true ],
	[ [ 'page' => '2' ], true, false, false, 2, true ],
	[ [ 'page' => '2' ], false, false, false, 2, true ],
];
foreach ( $cases as $index => $case ) {
	[ $query, $parts, $category, $filtered, $page, $noindex ] = $case;
	$result = $policy->invoke( null, $query, $parts, $category, $filtered );
	if ( $result !== [ 'page' => $page, 'noindex' => $noindex ] ) {
		throw new RuntimeException( 'Pagination policy case failed: ' . $index );
	}
}
$parts_brand_cases = [
	[ [], false, false ],
	[ [ 'page' => '2' ], false, true ],
	[ [ 'page' => '1' ], false, true ],
	[ [ 'per_page' => '25' ], false, true ],
	[ [ 'search' => 'spring' ], true, true ],
];
foreach ( $parts_brand_cases as $case ) {
	[ $query, $filtered, $noindex ] = $case;
	$result = $policy->invoke( null, $query, true, false, $filtered, true );
	if ( $result['noindex'] !== $noindex ) {
		throw new RuntimeException( 'Parts brand indexing policy failed.' );
	}
}
if ( ! $policy->invoke( null, [], true, false, false )['noindex'] ) {
	throw new RuntimeException( 'Parts category exclusion failed.' );
}
echo count( $cases ) . " pagination cases passed.\n";
