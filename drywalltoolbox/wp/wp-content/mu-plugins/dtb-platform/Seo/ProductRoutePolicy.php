<?php
/**
 * Shared product canonical policy for public HTML and sitemap projections.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

final class DTB_ProductRoutePolicy {
	public static function variation_slug( WC_Product_Variation $variation ): string {
		$sku = trim( (string) $variation->get_sku() );
		if ( '' === $sku ) {
			return '';
		}
		$slug = preg_replace( '/[^a-z0-9]+/', '-', strtolower( $sku ) );
		return is_string( $slug ) ? trim( $slug, '-' ) : '';
	}

	public static function variation_url( string $product_slug, WC_Product_Variation $variation ): string {
		$variation_slug = self::variation_slug( $variation );
		return '' === $variation_slug ? '' : home_url( '/products/' . rawurlencode( $product_slug ) . '/' . rawurlencode( $variation_slug ) );
	}

	public static function canonical_url( string $slug, string $override = '' ): string {
		$path     = '/products/' . rawurlencode( $slug );
		$override = trim( $override );
		if ( '' !== $override ) {
			$parsed = wp_parse_url( $override );
			if (
				is_array( $parsed )
				&& 'https' === strtolower( (string) ( $parsed['scheme'] ?? '' ) )
				&& strtolower( (string) ( $parsed['host'] ?? '' ) ) === strtolower( (string) wp_parse_url( home_url( '/' ), PHP_URL_HOST ) )
				&& empty( $parsed['user'] ) && empty( $parsed['pass'] )
				&& ! isset( $parsed['port'] )
			) {
				$path = (string) ( $parsed['path'] ?? '/' );
				if ( isset( $parsed['query'] ) ) {
					$path .= '?' . $parsed['query'];
				}
			}
		}
		return home_url( $path );
	}
}
