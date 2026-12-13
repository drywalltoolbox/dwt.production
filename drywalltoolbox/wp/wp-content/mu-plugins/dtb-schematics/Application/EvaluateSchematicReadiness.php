<?php
/**
 * Runtime completeness diagnostics for schematic records.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

/**
 * Return runtime findings that remain unmet for a schematic record. These
 * findings inform operator visibility; they never change lifecycle or block
 * an explicitly approved publication.
 *
 * Publication readiness is intentionally limited to the data required to
 * render a truthful schematic projection. Exact WooCommerce part/product
 * resolution is a separate catalog-completeness concern: unresolved parts
 * remain visible to operators and are projected without a commerce target,
 * but they do not prevent an otherwise valid diagram/hotspot projection from
 * reaching the storefront.
 */
function dtb_schematic_runtime_publication_requirements( DTB_Schematic_Record_Entity $record ): array {
	$unmet = dtb_schematic_publication_requirements( $record->to_array() );

	if ( '' === trim( $record->brand_name ) ) {
		$unmet[] = 'brand_name_required';
	}
	if ( '' === trim( $record->category_name ) ) {
		$unmet[] = 'category_name_required';
	}

	foreach ( $record->pages as $page ) {
		$page_id       = sanitize_key( (string) ( $page['page_id'] ?? '' ) );
		$attachment_id = (int) ( $page['attachment_id'] ?? 0 );
		$described     = $attachment_id > 0 ? dtb_schematic_attachment_repo_describe( $attachment_id ) : null;
		if ( ! $described || empty( $described['exists'] ) || '' === trim( (string) ( $described['url'] ?? '' ) ) ) {
			$unmet[] = 'page_attachment_unavailable:' . ( $page_id ?: 'unknown' );
		}
	}

	$expected_hotspot_sources = DTB_SCHEMATIC_HOTSPOT_SOURCE_MAP[ $record->canonical_id ] ?? [];
	if ( ! empty( $expected_hotspot_sources ) ) {
		$dataset = dtb_schematic_hotspot_dataset_repo_get( $record->id );
		if ( ! $dataset || '' === trim( (string) ( $dataset['checksum'] ?? '' ) ) ) {
			$unmet[] = 'normalized_hotspot_dataset_required';
		} elseif ( empty( $dataset['hotspots'] ) ) {
			// Report the missing interactive dataset. Publication is still an
			// explicit operator decision and is not blocked by this finding.
			$unmet[] = 'normalized_hotspot_occurrences_required';
		}
	}

	return array_values( array_unique( $unmet ) );
}
