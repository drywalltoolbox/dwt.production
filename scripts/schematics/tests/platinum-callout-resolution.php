<?php
/** Legacy Platinum callouts must never be promoted to SKU identities. */
define( 'ABSPATH', __DIR__ );
define( 'DTB_SCHEMATIC_PART_RESOLUTION_EXACT_SKU', 'exact_sku' );
define( 'DTB_SCHEMATIC_PART_RESOLUTION_UNRESOLVED', 'unresolved' );
define( 'DTB_SCHEMATIC_PART_STATE_RESOLVED', 'resolved' );
define( 'DTB_SCHEMATIC_PART_STATE_UNRESOLVED', 'unresolved' );
class DTB_Schematic_Record_Entity { public string $brand_name = ''; public string $brand_id = ''; }
$lookup_count = 0;
function wc_get_product_id_by_sku( $sku ) { global $lookup_count; $lookup_count++; return 999; }
require __DIR__ . '/../../../drywalltoolbox/wp/wp-content/mu-plugins/dtb-schematics/Application/ResolveSchematicPartOccurrences.php';

$record = new DTB_Schematic_Record_Entity();
$record->brand_id = 'platinum';
$record->brand_name = 'Platinum Drywall Tools';
$part = [ 'part_ref' => '57', 'display_id' => '57', 'sku' => '57' ];
$result = dtb_schematic_resolve_single_part( $record, $part, [] );
if ( 'unresolved' !== $result['state'] || 0 !== $result['product_id'] || 0 !== $lookup_count ) {
	fwrite( STDERR, "Platinum callout was treated as a product SKU\n" ); exit( 1 );
}
$part['sku'] = 'CP-57';
$result = dtb_schematic_resolve_single_part( $record, $part, [] );
if ( 'resolved' !== $result['state'] || 999 !== $result['product_id'] || 1 !== $lookup_count ) {
	fwrite( STDERR, "Explicit Platinum SKU lookup was not preserved\n" ); exit( 1 );
}
$record->brand_id = 'other';
$record->brand_name = 'Other';
$part['sku'] = '57';
$result = dtb_schematic_resolve_single_part( $record, $part, [] );
if ( 'resolved' !== $result['state'] || 2 !== $lookup_count ) {
	fwrite( STDERR, "Unrelated brand resolution changed\n" ); exit( 1 );
}
echo "Platinum callout resolution cases passed\n";
