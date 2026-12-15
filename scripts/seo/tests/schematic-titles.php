<?php
define( 'ABSPATH', __DIR__ );
function add_action( ...$args ) {}
function add_filter( ...$args ) {}
require dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php';
$builder = new ReflectionMethod( DTB_StorefrontRouteRenderer::class, 'schematic_seo_title' );
$cases = json_decode( file_get_contents( __DIR__ . '/schematic-titles.json' ), true, 512, JSON_THROW_ON_ERROR );
foreach ( $cases as $index => $case ) {
	[ $brand, $tool, $variant, $expected ] = $case;
	if ( $builder->invoke( null, $brand, $tool, $variant ) !== $expected ) {
		throw new RuntimeException( 'Schematic title case failed: ' . $index );
	}
}
echo count( $cases ) . " PHP schematic title cases passed.\n";
