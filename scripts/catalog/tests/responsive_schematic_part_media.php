<?php
/** Responsive media stays attached to exact catalog products and missing sizes are backfilled idempotently. */

define( 'ABSPATH', __DIR__ . DIRECTORY_SEPARATOR );

$root = dirname( __DIR__, 3 );
$attachments = [];
$generated = [];
$logs = [];

class WC_Product {
	public function __construct( private int $id, private string $sku ) {}
	public function get_image_id(): int { return 35709; }
	public function get_id(): int { return $this->id; }
	public function get_sku(): string { return $this->sku; }
	public function get_type(): string { return 'simple'; }
	public function get_name(): string { return 'TapeTech part'; }
	public function get_status(): string { return 'publish'; }
	public function is_visible(): bool { return true; }
}

class DTB_CatalogProductNormalizer {
	public static function normalize( array $product, ?array $parent = null ): array {
		unset( $parent );
		return $product;
	}
}

function dtb_catalog_product_finalize( array $dto ): array { return $dto; }
function dtb_catalog_wc_fetch_products_by_ids( array $ids ): array {
	return [ [
		'id' => $ids[0], 'type' => 'simple', 'name' => 'TapeTech part', 'sku' => '052404B',
		'media' => [ 'images' => [ 'https://example.test/original.webp' ] ],
		'inventory' => [ 'stockStatus' => 'instock', 'purchasable' => true ],
	] ];
}
function absint( $value ): int { return abs( (int) $value ); }
function wc_get_product( int $id ) { return 35709 === $id ? new WC_Product( $id, '052404B' ) : false; }
function wp_get_attachment_image_url( int $id, string $size ): string|false {
	return 35709 === $id && 'medium_large' === $size ? 'https://example.test/part-768x768.webp' : false;
}
function wp_get_attachment_image_srcset( int $id, string $size ): string|false {
	return 35709 === $id && 'medium_large' === $size
		? 'https://example.test/part-300x300.webp 300w, https://example.test/part-768x768.webp 768w'
		: false;
}
function esc_url_raw( string $url ): string { return $url; }
function sanitize_title( string $value ): string { return strtolower( $value ); }
function sanitize_key( string $value ): string { return strtolower( $value ); }
function sanitize_text_field( string $value ): string { return trim( $value ); }
function get_post_field( string $field, int $id ): string { unset( $field, $id ); return ''; }
function wp_get_attachment_metadata( int $id ): array { global $attachments; return $attachments[ $id ] ?? []; }
function wp_get_registered_image_subsizes(): array { return [ 'woocommerce_thumbnail' => [ 'width' => 300 ], 'medium' => [ 'width' => 768 ] ]; }
function wp_update_image_subsizes( int $id ): true {
	global $attachments, $generated;
	$generated[] = $id;
	$attachments[ $id ]['sizes'] = [ 'woocommerce_thumbnail' => [ 'file' => 'part-300x300.webp' ], 'medium' => [ 'file' => 'part-768x768.webp' ] ];
	return true;
}
function is_wp_error( $value ): bool { return false; }
function dtb_image_sync_log( string $message ): void { global $logs; $logs[] = $message; }

require $root . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Services/ProductLookupService.php';
require $root . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-media/Application/SyncRemoteImage.php';

$projection = dtb_catalog_lookup_storefront_projections_by_ids( [ 35709 ] )[35709] ?? null;
if ( ! is_array( $projection ) || 'https://example.test/part-768x768.webp' !== $projection['card_image'] ) {
	throw new RuntimeException( 'The exact source-proportional card image URL must remain in the compact product projection.' );
}
	if ( 'https://example.test/part-300x300.webp 300w, https://example.test/part-768x768.webp 768w' !== $projection['image_srcset'] ) {
	throw new RuntimeException( 'The exact product responsive image candidates must remain in the compact product projection.' );
}

$attachments[35709] = [ 'file' => '2026/media/part.webp', 'sizes' => [] ];
dtb_image_sync_backfill_subsizes( 35709, 'part.webp' );
dtb_image_sync_backfill_subsizes( 35709, 'part.webp' );
if ( [ 35709 ] !== $generated ) {
	throw new RuntimeException( 'Missing registered sizes must be generated once and repeated syncs must be idempotent.' );
}

$attachments[35709]['sizes'] = [ 'woocommerce_thumbnail' => [ 'file' => 'part-300x300.webp' ], 'medium' => [ 'file' => 'part-768x768.webp' ] ];
dtb_image_sync_backfill_subsizes( 35709, 'part.webp' );
if ( [ 35709 ] !== $generated ) {
	throw new RuntimeException( 'Complete registered sizes must not be regenerated.' );
}

echo "Responsive schematic part media contract passed.\n";
