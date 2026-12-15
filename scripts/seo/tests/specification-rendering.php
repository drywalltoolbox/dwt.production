<?php
define( 'ABSPATH', __DIR__ );
function wp_strip_all_tags( $value ) { return strip_tags( $value ); }
require dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Domain/CatalogSpecificationPolicy.php';

$canonical = [
	[ 'label' => 'Brand', 'value' => 'Example' ],
	[ 'label' => 'Manufacturer SKU', 'value' => 'hidden' ],
	[ 'label' => 'Available Sizes', 'value' => [ '10 in', '12 in' ] ],
	[ 'label' => 'Available Sizes', 'value' => 'duplicate' ],
	[ 'label' => 'Includes', 'items' => [ [ 'name' => 'Box', 'sku' => 'B1' ] ] ],
	[ 'label' => 'Parent SKU', 'value' => 'internal' ],
	[ 'label' => 'Empty', 'value' => [] ],
];
$result = DTB_CatalogSpecificationPolicy::public_rows_from_meta( [
	[ 'key' => '_dtb_specs_json', 'value' => json_encode( $canonical ) ],
	[ 'key' => '_specs_0_label', 'value' => 'Ignored fallback' ],
	[ 'key' => '_specs_0_value', 'value' => 'fallback' ],
] );
$expected = [
	[ 'label' => 'Available Sizes', 'value' => '10 in, 12 in' ],
	[ 'label' => 'Includes', 'value' => 'Box (B1)' ],
];
if ( $expected !== $result ) {
	throw new RuntimeException( 'Canonical specification filtering failed.' );
}
$fallback = DTB_CatalogSpecificationPolicy::public_rows_from_meta( [
	[ 'key' => '_dtb_specs_json', 'value' => '{invalid' ],
	[ 'key' => '_specs_2_label', 'value' => 'Length' ],
	[ 'key' => '_specs_2_value', 'value' => '53 in' ],
] );
if ( [ [ 'label' => 'Length', 'value' => '53 in' ] ] !== $fallback ) {
	throw new RuntimeException( 'Indexed specification fallback failed.' );
}
echo "Specification rendering cases passed.\n";
