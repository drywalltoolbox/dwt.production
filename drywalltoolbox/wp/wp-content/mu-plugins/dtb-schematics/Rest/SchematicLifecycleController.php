<?php
/**
 * DTB Schematics — authenticated lifecycle operations REST transport.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

add_action( 'rest_api_init', 'dtb_register_schematic_lifecycle_routes' );

function dtb_register_schematic_lifecycle_routes(): void {
	register_rest_route(
		'dtb/v1',
		'/schematics/retire',
		[
			'methods'             => WP_REST_Server::CREATABLE,
			'callback'            => 'dtb_schematic_lifecycle_retire',
			'permission_callback' => static function (): bool {
				return is_user_logged_in() && current_user_can( 'manage_options' );
			},
			'args'                => [
				'canonical_ids' => [
					'required'          => true,
					'type'              => 'array',
					'minItems'          => 1,
					'maxItems'          => 50,
					'items'             => [ 'type' => 'string', 'pattern' => '^tapetech-[a-z0-9-]+$' ],
					'validate_callback' => 'dtb_schematic_lifecycle_validate_canonical_ids',
				],
				'confirm_canonical_ids' => [
					'required'          => true,
					'type'              => 'array',
					'minItems'          => 1,
					'maxItems'          => 50,
					'items'             => [ 'type' => 'string', 'pattern' => '^tapetech-[a-z0-9-]+$' ],
					'validate_callback' => 'dtb_schematic_lifecycle_validate_canonical_ids',
				],
			],
		]
	);
}

function dtb_schematic_lifecycle_validate_canonical_ids( $value ): bool {
	if ( ! is_array( $value ) || count( $value ) < 1 || count( $value ) > 50 ) {
		return false;
	}
	foreach ( $value as $canonical_id ) {
		if ( ! is_string( $canonical_id ) || ! preg_match( '/^tapetech-[a-z0-9-]+$/', $canonical_id ) ) {
			return false;
		}
	}
	return count( array_unique( $value ) ) === count( $value );
}

function dtb_schematic_lifecycle_retire( WP_REST_Request $request ) {
	$canonical_ids = $request->get_param( 'canonical_ids' );
	$confirmed_ids = $request->get_param( 'confirm_canonical_ids' );
	if ( $canonical_ids !== $confirmed_ids ) {
		return new WP_Error( 'dtb_schematic_confirmation_mismatch', __( 'Repeat the exact canonical ID list in confirm_canonical_ids.', 'drywall-toolbox' ), [ 'status' => 400 ] );
	}
	if ( ! function_exists( 'dtb_schematic_record_repo_find_by_canonical_id' ) || ! function_exists( 'dtb_schematic_run_operation' ) ) {
		return new WP_Error( 'dtb_schematic_lifecycle_unavailable', __( 'The DTB schematic lifecycle service is unavailable.', 'drywall-toolbox' ), [ 'status' => 503 ] );
	}

	$record_ids = [];
	foreach ( $canonical_ids as $canonical_id ) {
		$record = dtb_schematic_record_repo_find_by_canonical_id( $canonical_id );
		if ( ! $record ) {
			return new WP_Error( 'dtb_schematic_not_found', sprintf( __( 'TapeTech schematic not found: %s', 'drywall-toolbox' ), $canonical_id ), [ 'status' => 404 ] );
		}
		if ( ! $record->lifecycle->is_published() ) {
			return new WP_Error( 'dtb_schematic_not_published', sprintf( __( 'TapeTech schematic is not published: %s', 'drywall-toolbox' ), $canonical_id ), [ 'status' => 409 ] );
		}
		$record_ids[] = (int) $record->id;
	}

	$run = dtb_schematic_run_operation(
		[
			'kind'        => DTB_SCHEMATIC_OPERATION_RETIRE,
			'dry_run'     => false,
			'schematic_ids' => $record_ids,
			'operator_id' => get_current_user_id(),
		]
	);
	if ( is_wp_error( $run ) ) {
		return $run;
	}

	return rest_ensure_response( $run );
}
