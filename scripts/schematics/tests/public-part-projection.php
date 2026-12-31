<?php
/** Regression: a stale product ID cannot resolve another schematic row. */
define( 'ABSPATH', __DIR__ );
define( 'DTB_SCHEMATIC_PART_STATE_RESOLVED', 'resolved' );
require __DIR__ . '/../../../drywalltoolbox/wp/wp-content/mu-plugins/dtb-schematics/Application/GenerateSchematicResponse.php';

$projections = [ 42 => [ 'id' => 42, 'name' => 'Example product' ] ];
$cases = [
	[ [ 'product_id' => 42, 'resolution_state' => 'resolved' ], $projections[42] ],
	[ [ 'product_id' => 42, 'resolution_state' => 'unresolved' ], null ],
	[ [ 'product_id' => 42, 'resolution_state' => 'not_sold' ], null ],
	[ [ 'product_id' => 42 ], null ],
	[ [ 'product_id' => 0, 'resolution_state' => 'resolved' ], null ],
	[ [ 'product_id' => 99, 'resolution_state' => 'resolved' ], null ],
];
foreach ( $cases as $index => [ $part, $expected ] ) {
	if ( dtb_schematic_public_part_projection( $part, $projections ) !== $expected ) {
		fwrite( STDERR, "Projection case {$index} failed\n" );
		exit( 1 );
	}
}
echo "Public part projection cases passed\n";
