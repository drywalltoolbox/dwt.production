<?php
/**
 * Plugin Name: DTB WordPress Operations Bridge
 * Description: Exposes bounded Drywall Toolbox WordPress operations to authenticated administrator MCP clients through the WordPress Abilities API.
 * Version: 1.0.0
 * Requires at least: 6.9
 * Requires PHP: 8.1
 * Author: Drywall Toolbox
 */

defined( 'ABSPATH' ) || exit;

final class DTB_WordPress_Operations_Bridge {
	private const CATEGORY = 'dtb-wordpress-operations';
	private const MAX_UPLOAD_BYTES = 15_728_640;
	private const MAX_SELECTED = 50;

	public static function init(): void {
		add_action( 'wp_abilities_api_categories_init', [ __CLASS__, 'register_category' ] );
		add_action( 'wp_abilities_api_init', [ __CLASS__, 'register' ] );
		add_filter( 'dtb_schematics_hotspot_source_roots', [ __CLASS__, 'hotspot_source_roots' ] );
	}

	public static function allowed(): bool {
		return is_user_logged_in() && current_user_can( 'manage_options' );
	}

	public static function register_category(): void {
		if ( function_exists( 'wp_register_ability_category' ) ) {
			wp_register_ability_category( self::CATEGORY, [
				'label'       => 'DTB WordPress Operations',
				'description' => 'Authenticated, auditable WordPress operations delegated to existing DTB domain services.',
			] );
		}
	}

	private static function ability( string $name, string $label, string $description, array $input, string $callback, bool $readonly, bool $destructive = false ): void {
		wp_register_ability( self::CATEGORY . '/' . $name, [
			'label'               => $label,
			'description'         => $description,
			'category'            => self::CATEGORY,
			'input_schema'        => $input,
			'output_schema'       => [ 'type' => 'object', 'additionalProperties' => true ],
			'permission_callback' => [ __CLASS__, 'allowed' ],
			'execute_callback'    => [ __CLASS__, $callback ],
			'meta'                => [
				'public'      => true,
				'show_in_rest'=> true,
				'annotations' => [ 'readonly' => $readonly, 'destructive' => $destructive, 'idempotent' => true ],
			],
		] );
	}

	public static function register(): void {
		if ( ! function_exists( 'wp_register_ability' ) ) {
			return;
		}
		$empty = [ 'type' => 'object', 'properties' => [], 'additionalProperties' => false ];
		self::ability( 'status', 'Read WordPress Operations Bridge Status', 'Reports whether the WordPress Abilities API and required DTB services are available.', $empty, 'status', true );
		self::ability( 'cache-full-page-purge', 'Purge Full-Page Cache', 'Runs the existing DTB cache control plane for the SiteGround full-page cache target only.', [ 'type' => 'object', 'properties' => [ 'confirm_purge' => [ 'type' => 'boolean', 'enum' => [ true ] ] ], 'required' => [ 'confirm_purge' ], 'additionalProperties' => false ], 'purge_page_cache', false, true );
		self::ability( 'media-upload', 'Upload Approved Schematic Media', 'Stores one size-bounded WebP, PNG, or JPEG schematic image in the WordPress Media Library with a canonical TapeTech filename. Does not alter schematic records.', [
			'type' => 'object',
			'properties' => [
				'canonical_id' => [ 'type' => 'string', 'pattern' => '^tapetech-[a-z0-9-]+$' ],
				'page'         => [ 'type' => 'integer', 'minimum' => 1, 'maximum' => 30 ],
				'filename'     => [ 'type' => 'string', 'pattern' => '^[a-zA-Z0-9._-]{1,120}\\.(webp|png|jpe?g)$' ],
				'mime_type'    => [ 'type' => 'string', 'enum' => [ 'image/webp', 'image/png', 'image/jpeg' ] ],
				'base64_data'  => [ 'type' => 'string', 'minLength' => 16, 'maxLength' => 24000000 ],
				'sha256'       => [ 'type' => 'string', 'pattern' => '^[a-f0-9]{64}$' ],
			],
			'required' => [ 'canonical_id', 'page', 'filename', 'mime_type', 'base64_data', 'sha256' ],
			'additionalProperties' => false,
		], 'upload_media', false, true );
		self::ability( 'hotspot-dataset-stage', 'Stage TapeTech Hotspot Dataset', 'Stores a validated, digest-checked DTB v2 schematic_data JSON file in the bridge-owned approved source directory. It does not write schematic records.', [
			'type' => 'object', 'properties' => [
				'canonical_id' => [ 'type' => 'string', 'pattern' => '^tapetech-[a-z0-9-]+$' ],
				'dataset_json' => [ 'type' => 'string', 'minLength' => 2, 'maxLength' => 5242880 ],
				'sha256' => [ 'type' => 'string', 'pattern' => '^[a-f0-9]{64}$' ],
			], 'required' => [ 'canonical_id', 'dataset_json', 'sha256' ], 'additionalProperties' => false,
		], 'stage_hotspot_dataset', false, true );
		self::ability( 'schematic-hotspots-preview', 'Preview TapeTech Hotspot Migration', 'Previews the existing DTB hotspot migration service for selected TapeTech schematic records; no writes.', self::ids_schema(), 'hotspots_preview', true );
		self::ability( 'schematic-hotspots-apply', 'Apply TapeTech Hotspot Migration', 'Applies the existing DTB hotspot migration service only after exact ID confirmation; unresolved part links remain reportable.', self::confirm_ids_schema(), 'hotspots_apply', false, true );
		self::ability( 'schematic-publish', 'Publish TapeTech Schematics', 'Publishes selected existing TapeTech records through the DTB lifecycle service after exact ID confirmation.', self::confirm_ids_schema(), 'publish', false, true );
		self::ability( 'schematic-records', 'Read TapeTech Schematic Records', 'Returns a bounded public-safe summary of TapeTech schematic records from the DTB repository.', [
			'type' => 'object', 'properties' => [ 'page' => [ 'type' => 'integer', 'minimum' => 1, 'maximum' => 100 ], 'per_page' => [ 'type' => 'integer', 'minimum' => 1, 'maximum' => 100 ] ], 'additionalProperties' => false,
		], 'records', true );
	}

	private static function ids_schema(): array {
		return [ 'type' => 'object', 'properties' => [ 'canonical_ids' => [ 'type' => 'array', 'minItems' => 1, 'maxItems' => self::MAX_SELECTED, 'items' => [ 'type' => 'string', 'pattern' => '^tapetech-[a-z0-9-]+$' ] ] ], 'required' => [ 'canonical_ids' ], 'additionalProperties' => false ];
	}

	private static function confirm_ids_schema(): array {
		$schema = self::ids_schema();
		$schema['properties']['confirm_canonical_ids'] = [ 'type' => 'array', 'minItems' => 1, 'maxItems' => self::MAX_SELECTED, 'items' => [ 'type' => 'string', 'pattern' => '^tapetech-[a-z0-9-]+$' ] ];
		$schema['required'][] = 'confirm_canonical_ids';
		return $schema;
	}

	public static function status( $input ): array {
		return [ 'abilities_api' => function_exists( 'wp_register_ability' ), 'schematic_operations' => function_exists( 'dtb_schematic_run_operation' ), 'schematic_repository' => function_exists( 'dtb_schematic_record_repo_find_by_canonical_id' ), 'media_upload' => function_exists( 'wp_insert_attachment' ), 'cache_control' => class_exists( 'DTB_CacheOperationsService' ), 'authenticated_as' => get_current_user_id() ];
	}

	public static function hotspot_source_roots( $roots ): array {
		$uploads = wp_upload_dir();
		if ( is_array( $roots ) && ! is_wp_error( $uploads ) && ! empty( $uploads['basedir'] ) ) {
			$staged = untrailingslashit( (string) $uploads['basedir'] ) . '/dtb-schematics-bridge/brands';
			if ( is_dir( $staged ) ) { $roots[] = $staged; }
		}
		return array_values( array_unique( (array) $roots ) );
	}

	public static function stage_hotspot_dataset( $input ) {
		if ( ! is_array( $input ) || ! function_exists( 'dtb_schematic_hotspot_read_file' ) ) {
			return new WP_Error( 'dtb_bridge_hotspot_unavailable', 'The DTB hotspot dataset reader is unavailable.', [ 'status' => 503 ] );
		}
		$canonical_id = sanitize_key( (string) ( $input['canonical_id'] ?? '' ) );
		$json = (string) ( $input['dataset_json'] ?? '' );
		$sha256 = strtolower( (string) ( $input['sha256'] ?? '' ) );
		if ( ! preg_match( '/^tapetech-[a-z0-9-]+$/', $canonical_id ) || strlen( $json ) > 5 * 1024 * 1024 || ! hash_equals( $sha256, hash( 'sha256', $json ) ) ) {
			return new WP_Error( 'dtb_bridge_hotspot_digest_invalid', 'Dataset must be a size-bounded TapeTech JSON payload with a matching SHA-256 digest.', [ 'status' => 400 ] );
		}
		$decoded = json_decode( $json, true );
		if ( ! is_array( $decoded ) || ( $decoded['diagram']['id'] ?? '' ) !== $canonical_id || ! isset( $decoded['parts_catalog'], $decoded['hotspots'] ) || ! is_array( $decoded['parts_catalog'] ) || ! is_array( $decoded['hotspots'] ) ) {
			return new WP_Error( 'dtb_bridge_hotspot_shape_invalid', 'Dataset must be DTB v2 JSON whose diagram ID matches the selected TapeTech record.', [ 'status' => 400 ] );
		}
		$uploads = wp_upload_dir();
		if ( is_wp_error( $uploads ) || empty( $uploads['basedir'] ) ) { return new WP_Error( 'dtb_bridge_upload_dir_unavailable', 'WordPress upload storage is unavailable.', [ 'status' => 503 ] ); }
		$root = untrailingslashit( (string) $uploads['basedir'] ) . '/dtb-schematics-bridge/brands/TapeTech/' . substr( $canonical_id, strlen( 'tapetech-' ) );
		if ( ! wp_mkdir_p( $root ) ) { return new WP_Error( 'dtb_bridge_dataset_storage_failed', 'Could not create the bridge-owned dataset directory.', [ 'status' => 500 ] ); }
		$path = trailingslashit( $root ) . 'schematic_data.json';
		if ( file_exists( $path ) ) { return new WP_Error( 'dtb_bridge_dataset_exists', 'A staged dataset already exists for this model; review or remove it through an authorized operator workflow before restaging.', [ 'status' => 409 ] ); }
		if ( false === file_put_contents( $path, $json, LOCK_EX ) ) { return new WP_Error( 'dtb_bridge_dataset_storage_failed', 'Could not store the staged dataset.', [ 'status' => 500 ] ); }
		$read = dtb_schematic_hotspot_read_file( $path );
		if ( 'ok' !== ( $read['status'] ?? '' ) ) {
			wp_delete_file( $path );
			return new WP_Error( 'dtb_bridge_dataset_invalid', sanitize_text_field( (string) ( $read['error'] ?? 'Dataset reader rejected this JSON.' ) ), [ 'status' => 400 ] );
		}
		return [ 'canonical_id' => $canonical_id, 'reference' => 'brands/TapeTech/' . substr( $canonical_id, strlen( 'tapetech-' ) ) . '/schematic_data.json', 'sha256' => $sha256, 'parts_catalog_count' => count( $read['dataset']['parts_catalog'] ?? [] ), 'hotspot_count' => count( $read['dataset']['hotspots'] ?? [] ), 'next_step' => 'Preview hotspot migration for this exact canonical ID before applying.' ];
	}

	public static function purge_page_cache( $input ) {
		if ( ! is_array( $input ) || true !== ( $input['confirm_purge'] ?? null ) ) {
			return new WP_Error( 'dtb_bridge_cache_confirmation_required', 'Set confirm_purge to true to run the full-page cache purge.', [ 'status' => 400 ] );
		}
		if ( ! class_exists( 'DTB_CacheOperationsService' ) ) {
			return new WP_Error( 'dtb_bridge_cache_unavailable', 'The DTB cache control plane is unavailable.', [ 'status' => 503 ] );
		}
		return DTB_CacheOperationsService::run( [ 'page_cache' ] );
	}

	private static function normalize_ids( $input, bool $confirm = false ) {
		if ( ! is_array( $input ) || ! isset( $input['canonical_ids'] ) || ! is_array( $input['canonical_ids'] ) ) {
			return new WP_Error( 'dtb_bridge_ids_required', 'Provide selected TapeTech canonical IDs.', [ 'status' => 400 ] );
		}
		$ids = array_values( array_unique( array_map( 'sanitize_key', $input['canonical_ids'] ) ) );
		if ( empty( $ids ) || count( $ids ) > self::MAX_SELECTED ) {
			return new WP_Error( 'dtb_bridge_ids_invalid', 'Select between 1 and 50 TapeTech schematic IDs.', [ 'status' => 400 ] );
		}
		foreach ( $ids as $id ) {
			if ( ! preg_match( '/^tapetech-[a-z0-9-]+$/', $id ) ) {
				return new WP_Error( 'dtb_bridge_scope_invalid', 'This operation is limited to TapeTech schematic records.', [ 'status' => 400 ] );
			}
		}
		if ( $confirm && ( $ids !== array_values( array_unique( array_map( 'sanitize_key', (array) ( $input['confirm_canonical_ids'] ?? [] ) ) ) ) ) ) {
			return new WP_Error( 'dtb_bridge_confirmation_mismatch', 'Confirm with the exact canonical ID list supplied for this operation.', [ 'status' => 400 ] );
		}
		return $ids;
	}

	private static function record_ids( array $canonical_ids ) {
		if ( ! function_exists( 'dtb_schematic_record_repo_find_by_canonical_id' ) ) {
			return new WP_Error( 'dtb_schematic_service_unavailable', 'DTB Schematics is not loaded. Activate this bridge alongside the DTB MU plugins.', [ 'status' => 503 ] );
		}
		$ids = [];
		foreach ( $canonical_ids as $canonical_id ) {
			$record = dtb_schematic_record_repo_find_by_canonical_id( $canonical_id );
			if ( ! $record ) {
				return new WP_Error( 'dtb_schematic_not_found', 'A selected TapeTech schematic record was not found: ' . $canonical_id, [ 'status' => 404 ] );
			}
			$ids[] = (int) $record->id;
		}
		return $ids;
	}

	public static function hotspots_preview( $input ) { return self::run_selected( $input, 'migrate_hotspots', true, false ); }
	public static function hotspots_apply( $input ) { return self::run_selected( $input, 'migrate_hotspots', false, true ); }
	public static function publish( $input ) { return self::run_selected( $input, 'publish', false, true ); }

	private static function run_selected( $input, string $kind, bool $dry_run, bool $confirm ) {
		$canonical_ids = self::normalize_ids( $input, $confirm );
		if ( is_wp_error( $canonical_ids ) ) { return $canonical_ids; }
		$record_ids = self::record_ids( $canonical_ids );
		if ( is_wp_error( $record_ids ) ) { return $record_ids; }
		if ( ! function_exists( 'dtb_schematic_run_operation' ) ) {
			return new WP_Error( 'dtb_schematic_service_unavailable', 'DTB schematic operation service is unavailable.', [ 'status' => 503 ] );
		}
		return dtb_schematic_run_operation( [ 'kind' => $kind, 'dry_run' => $dry_run, 'schematic_ids' => $record_ids, 'operator_id' => get_current_user_id() ] );
	}

	public static function records( $input ): array {
		$page = max( 1, min( 100, (int) ( $input['page'] ?? 1 ) ) );
		$per_page = max( 1, min( 100, (int) ( $input['per_page'] ?? 50 ) ) );
		if ( ! function_exists( 'dtb_schematic_record_repo_query' ) ) { return [ 'error' => 'DTB Schematics service unavailable.' ]; }
		$result = dtb_schematic_record_repo_query( [ 'brand_id' => 'tape-tech', 'page' => $page, 'per_page' => $per_page ] );
		$items = [];
		foreach ( $result['items'] ?? [] as $record ) {
			if ( 0 !== strpos( $record->canonical_id, 'tapetech-' ) ) { continue; }
			$items[] = [ 'canonical_id' => $record->canonical_id, 'brand_id' => $record->brand_id, 'title' => $record->title, 'lifecycle' => $record->lifecycle->value(), 'page_count' => count( $record->pages ) ];
		}
		return [ 'items' => $items, 'total' => count( $items ), 'page' => $page, 'per_page' => $per_page ];
	}

	public static function upload_media( $input ) {
		if ( ! is_array( $input ) || ! function_exists( 'wp_upload_bits' ) ) { return new WP_Error( 'dtb_bridge_upload_unavailable', 'WordPress media upload service is unavailable.', [ 'status' => 503 ] ); }
		$canonical_id = sanitize_key( (string) ( $input['canonical_id'] ?? '' ) );
		$page = absint( $input['page'] ?? 0 );
		$filename = sanitize_file_name( (string) ( $input['filename'] ?? '' ) );
		$mime = (string) ( $input['mime_type'] ?? '' );
		$allowed = [ 'image/webp' => 'webp', 'image/png' => 'png', 'image/jpeg' => 'jpg' ];
		if ( ! preg_match( '/^tapetech-[a-z0-9-]+$/', $canonical_id ) || $page < 1 || $page > 30 || ! isset( $allowed[ $mime ] ) || strtolower( pathinfo( $filename, PATHINFO_EXTENSION ) ) !== $allowed[ $mime ] ) {
			return new WP_Error( 'dtb_bridge_upload_invalid', 'Upload must be a supported image with matching TapeTech ID, page, extension, and MIME type.', [ 'status' => 400 ] );
		}
		$encoded = (string) ( $input['base64_data'] ?? '' );
		if ( strlen( $encoded ) > 4 * ( self::MAX_UPLOAD_BYTES + 2 ) / 3 ) { return new WP_Error( 'dtb_bridge_upload_too_large', 'Image exceeds the 15 MB limit.', [ 'status' => 413 ] ); }
		$bytes = base64_decode( $encoded, true );
		if ( false === $bytes || strlen( $bytes ) < 16 || strlen( $bytes ) > self::MAX_UPLOAD_BYTES || ! hash_equals( strtolower( (string) ( $input['sha256'] ?? '' ) ), hash( 'sha256', $bytes ) ) ) {
			return new WP_Error( 'dtb_bridge_upload_digest_invalid', 'Upload bytes failed size or SHA-256 verification.', [ 'status' => 400 ] );
		}
		$canonical_filename = $canonical_id . '--page-' . $page . '.' . $allowed[ $mime ];
		if ( $filename !== $canonical_filename ) { return new WP_Error( 'dtb_bridge_upload_filename_mismatch', 'Filename must exactly match the canonical TapeTech schematic ID and page.', [ 'status' => 400 ] ); }
		$finfo = function_exists( 'finfo_open' ) ? finfo_open( FILEINFO_MIME_TYPE ) : false;
		$actual_mime = $finfo ? finfo_buffer( $finfo, $bytes ) : false;
		if ( $finfo ) { finfo_close( $finfo ); }
		if ( ! $actual_mime || $actual_mime !== $mime ) { return new WP_Error( 'dtb_bridge_upload_mime_mismatch', 'Image contents do not match the declared MIME type.', [ 'status' => 400 ] ); }
		$uploads = wp_upload_dir();
		if ( is_wp_error( $uploads ) || empty( $uploads['basedir'] ) || empty( $uploads['baseurl'] ) ) { return new WP_Error( 'dtb_bridge_upload_dir_unavailable', 'WordPress upload storage is unavailable.', [ 'status' => 503 ] ); }
		$relative_dir = gmdate( 'Y' ) . '/schematics';
		$directory = trailingslashit( untrailingslashit( (string) $uploads['basedir'] ) ) . $relative_dir;
		if ( ! wp_mkdir_p( $directory ) ) { return new WP_Error( 'dtb_bridge_upload_failed', 'Could not create the canonical schematic uploads directory.', [ 'status' => 500 ] ); }
		$path = trailingslashit( $directory ) . $canonical_filename;
		if ( file_exists( $path ) ) { return new WP_Error( 'dtb_bridge_upload_exists', 'A source image already exists for this schematic page. Review it before replacing.', [ 'status' => 409 ] ); }
		if ( false === file_put_contents( $path, $bytes, LOCK_EX ) ) { return new WP_Error( 'dtb_bridge_upload_failed', 'Could not store the schematic source image.', [ 'status' => 500 ] ); }
		require_once ABSPATH . 'wp-admin/includes/image.php';
		$attachment_id = wp_insert_attachment( [ 'post_mime_type' => $mime, 'post_title' => $canonical_id . ' page ' . $page, 'post_status' => 'inherit' ], $path );
		if ( is_wp_error( $attachment_id ) || ! $attachment_id ) {
			wp_delete_file( $path );
			return new WP_Error( 'dtb_bridge_attachment_failed', 'WordPress could not register the uploaded schematic image in the Media Library.', [ 'status' => 500 ] );
		}
		$metadata = wp_generate_attachment_metadata( (int) $attachment_id, $path );
		if ( is_array( $metadata ) ) { wp_update_attachment_metadata( (int) $attachment_id, $metadata ); }
		$url = trailingslashit( (string) $uploads['baseurl'] ) . $relative_dir . '/' . rawurlencode( $canonical_filename );
		return [ 'canonical_id' => $canonical_id, 'page' => $page, 'attachment_id' => (int) $attachment_id, 'filename' => $canonical_filename, 'url' => esc_url_raw( $url ), 'sha256' => hash( 'sha256', $bytes ), 'next_step' => 'Run the DTB Schematics Workspace reconciliation preview before applying record changes.' ];
	}
}

add_action( 'plugins_loaded', [ 'DTB_WordPress_Operations_Bridge', 'init' ], 20 );
