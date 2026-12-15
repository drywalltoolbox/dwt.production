<?php
/**
 * Canonical rules for keeping identity duplicates out of PDP specification rows.
 */
defined( 'ABSPATH' ) || exit;

final class DTB_CatalogSpecificationPolicy {
	private const EXCLUDED_LABELS = [
		'manufacturer sku',
		'official product name',
		'display category',
		'display category key',
	];

	/** Normalize markup/entities and spacing before comparing a spec label. */
	public static function normalize_label( $label ): string {
		if ( ! is_scalar( $label ) ) {
			return '';
		}
		$label = html_entity_decode( wp_strip_all_tags( (string) $label ), ENT_QUOTES | ENT_HTML5, 'UTF-8' );
		$label = strtolower( preg_replace( '/[^a-z0-9]+/i', ' ', $label ) );

		return trim( preg_replace( '/\s+/', ' ', $label ) );
	}

	/** Whether this field duplicates product identity already owned elsewhere. */
	public static function is_excluded_label( $label ): bool {
		return in_array( self::normalize_label( $label ), self::EXCLUDED_LABELS, true );
	}

	/** Filter a canonical list while retaining all other specification records. */
	public static function filter_rows( array $rows ): array {
		return array_values( array_filter( $rows, static function ( $spec ): bool {
			return ! is_array( $spec ) || ! isset( $spec['label'] ) || ! self::is_excluded_label( $spec['label'] );
		} ) );
	}

	/**
	 * Read customer-facing specification rows from the same metadata used by
	 * the product detail view. Canonical rows take precedence over indexed rows.
	 *
	 * @return array<int,array{label:string,value:string}>
	 */
	public static function public_rows_from_meta( array $meta_data ): array {
		$canonical = null;
		$indexed   = [];
		foreach ( $meta_data as $entry ) {
			if ( ! is_array( $entry ) || ! is_string( $entry['key'] ?? null ) ) {
				continue;
			}
			$key   = $entry['key'];
			$value = $entry['value'] ?? null;
			if ( '_dtb_specs_json' === $key && null === $canonical ) {
				$decoded = is_string( $value ) ? json_decode( $value, true ) : $value;
				$canonical = is_array( $decoded ) ? $decoded : null;
			} elseif ( preg_match( '/^_specs_(\d+)_(label|value)$/', $key, $matches ) ) {
				$indexed[ $matches[1] ][ $matches[2] ] = $value;
			}
		}

		$rows = self::filter_rows( $canonical ?: array_values( $indexed ) );
		$public = [];
		$seen = [];
		$internal = [ 'brand', 'parent sku', 'product type', 'commerce mode', 'category key', 'display category key', 'variation axis', 'variation value', 'variation label' ];
		foreach ( array_slice( $rows, 0, 100 ) as $row ) {
			if ( ! is_array( $row ) || ! is_scalar( $row['label'] ?? null ) ) {
				continue;
			}
			$label = trim( (string) $row['label'] );
			$key   = self::normalize_label( $label );
			if ( '' === $key || isset( $seen[ $key ] ) || in_array( $key, $internal, true ) ) {
				continue;
			}
			$value = $row['value'] ?? '';
			if ( is_array( $value ) ) {
				$value = implode( ', ', array_map( 'strval', array_filter( $value, 'is_scalar' ) ) );
			}
			$value = is_scalar( $value ) ? trim( (string) $value ) : '';
			if ( '' === $value && ! empty( $row['items'] ) && is_array( $row['items'] ) ) {
				$items = [];
				foreach ( array_slice( $row['items'], 0, 100 ) as $item ) {
					if ( is_array( $item ) && is_scalar( $item['name'] ?? null ) && '' !== trim( (string) $item['name'] ) ) {
						$items[] = trim( (string) $item['name'] ) . ( ! empty( $item['sku'] ) && is_scalar( $item['sku'] ) ? ' (' . trim( (string) $item['sku'] ) . ')' : '' );
					}
				}
				$value = implode( ', ', $items );
			}
			if ( '' !== $value ) {
				$public[] = [ 'label' => $label, 'value' => $value ];
				$seen[ $key ] = true;
			}
		}
		return $public;
	}
}
