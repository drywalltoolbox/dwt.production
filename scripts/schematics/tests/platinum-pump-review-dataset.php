<?php
/** Verify the review package against the actual DTB dataset reader. */
define( 'ABSPATH', __DIR__ );
function sanitize_text_field( $value ) { return trim( (string) $value ); }
$base = __DIR__ . '/../../../drywalltoolbox/wp/wp-content/mu-plugins/dtb-schematics/';
require $base . 'Domain/SchematicHotspotDataset.php';
require $base . 'Infrastructure/SchematicHotspotDatasetReader.php';
$path = __DIR__ . '/../../../docs/work/platinum-dtb-storefront-journey/pump-hotspot-review/schematic_data.json';
$result = dtb_schematic_hotspot_read_file( $path );
if ( 'ok' !== $result['status'] || 'v2' !== $result['source_schema'] ) {
	fwrite( STDERR, "Candidate could not be normalized\n" ); exit( 1 );
}
$data = $result['dataset'];
$issues = dtb_schematic_hotspot_dataset_integrity_issues( $data, [ 1 ] );
if ( $issues || 46 !== count( $data['parts_catalog'] ) || 58 !== count( $data['hotspots'] ) ) {
	fwrite( STDERR, 'Candidate integrity failed: ' . implode( ', ', $issues ) . "\n" ); exit( 1 );
}
foreach ( [ '4' => 2, '11' => 2, '16' => 4, '17' => 3, '29' => 2, '30' => 4, '45' => 2, '57' => 1 ] as $ref => $expected ) {
	if ( $expected !== dtb_schematic_hotspot_dataset_occurrence_count_for_part( $data, (string) $ref ) ) {
		fwrite( STDERR, "Unexpected occurrence count for {$ref}\n" ); exit( 1 );
	}
}
foreach ( $data['parts_catalog'] as $part ) {
	if ( $part['sku'] !== $part['part_ref'] ) {
		fwrite( STDERR, "A product SKU was introduced into the review data\n" ); exit( 1 );
	}
}
echo "Pump review dataset normalized: 46 references and 58 occurrences\n";
