<?php
defined( 'ABSPATH' ) || exit;

/**
 * Return canonical DTB schematic brands.
 *
 * @return string[]
 */
function dtb_schematic_supported_brands(): array {
	if ( defined( 'DTB_BRANDS' ) && is_array( DTB_BRANDS ) ) {
		$brands = array_values(
			array_map(
				static function ( $brand ): string {
					$brand      = sanitize_text_field( (string) $brand );
					$normalized = strtolower( preg_replace( '/[^a-z0-9]+/i', '', $brand ) ?: '' );
					return in_array( $normalized, [ 'columbia', 'columbiatools', 'columbiatapingtools' ], true )
						? 'Columbia Tools'
						: $brand;
				},
				DTB_BRANDS
			)
		);
		$brands[] = 'Asgard';
		return array_values( array_unique( array_filter( $brands ) ) );
	}

	return [
		'Asgard',
		'Columbia Tools',
		'Platinum Drywall Tools',
		'SurPro',
		'TapeTech',
	];
}

/**
 * Normalize and canonicalize a schematic brand.
 */
function dtb_schematic_normalize_brand( string $brand ): string {
	$brand = sanitize_text_field( $brand );
	if ( '' === $brand ) {
		return '';
	}

	$normalized = strtolower( preg_replace( '/[^a-z0-9]+/i', '', $brand ) ?: '' );
	if ( in_array( $normalized, [ 'columbia', 'columbiatools', 'columbiatapingtools' ], true ) ) {
		return 'Columbia Tools';
	}

	foreach ( dtb_schematic_supported_brands() as $supported_brand ) {
		if ( 0 === strcasecmp( $brand, $supported_brand ) ) {
			return $supported_brand;
		}
	}

	return $brand;
}
