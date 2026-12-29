<?php
/**
 * Render the registered public storefront route shell with useful HTML before
 * React loads. Route copy remains in the versioned frontend build manifest.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

final class DTB_StorefrontRouteRenderer {
	private const MANIFEST_FILE = 'storefront-public-routes.json';
	private const MAX_MANIFEST_BYTES = 262144;
	private const MAX_SHELL_BYTES = 2097152;

	public static function register(): void {
		add_action( 'template_redirect', [ self::class, 'maybe_render' ], 0 );
		add_filter( 'woocommerce_product_data_store_cpt_get_products_query', [ self::class, 'filter_taxonomy_product_query' ], 10, 2 );
	}

	/**
	 * Add the requested brand term to a bounded WooCommerce product query.
	 *
	 * @param array<string,mixed> $query_args WordPress query arguments.
	 * @param array<string,mixed> $query_vars WooCommerce product query variables.
	 * @return array<string,mixed>
	 */
	public static function filter_taxonomy_product_query( array $query_args, array $query_vars ): array {
		$filter = $query_vars['dtb_taxonomy_filter'] ?? null;
		if ( ! is_array( $filter ) ) {
			return $query_args;
		}

		$taxonomy       = sanitize_key( (string) ( $filter['taxonomy'] ?? '' ) );
		$term_id        = absint( $filter['term_id'] ?? 0 );
		$brand_taxonomy = class_exists( 'DTB_SitemapUrlRepository' ) ? DTB_SitemapUrlRepository::brand_taxonomy() : '';
		$allowed        = array_filter( [ 'product_cat', $brand_taxonomy ] );
		if ( '' === $taxonomy || 0 === $term_id || ! in_array( $taxonomy, $allowed, true ) || ! is_object_in_taxonomy( 'product', $taxonomy ) ) {
			$query_args['post__in'] = [ 0 ];
			return $query_args;
		}

		$tax_query   = is_array( $query_args['tax_query'] ?? null ) ? $query_args['tax_query'] : [];
		$tax_query[] = [
			'taxonomy' => $taxonomy,
			'field'    => 'term_id',
			'terms'    => [ $term_id ],
			'include_children' => false,
		];
		$query_args['tax_query'] = $tax_query;
		return $query_args;
	}

	/**
	 * Render a published WooCommerce product after the catalog route has
	 * authoritatively confirmed its identity and availability.
	 *
	 * @param array<string,mixed> $product WooCommerce REST-shaped product.
	 * @param string              $slug    Canonical storefront slug.
	 */
	public static function render_product( array $product, string $slug, ?WC_Product_Variation $selected_variation = null ): void {
		$document_root = dirname( ABSPATH );
		$shell_path    = $document_root . '/index.html';
		$shell_size    = is_file( $shell_path ) ? filesize( $shell_path ) : false;
		if ( false === $shell_size || $shell_size < 1 || $shell_size > self::MAX_SHELL_BYTES || ! is_readable( $shell_path ) ) {
			self::unavailable();
		}

		$name = is_string( $product['name'] ?? null ) ? trim( $product['name'] ) : '';
		if ( '' === $name || $slug !== (string) ( $product['slug'] ?? '' ) ) {
			self::unavailable();
		}
		if ( $selected_variation instanceof WC_Product_Variation ) {
			$attributes = trim( (string) $selected_variation->get_attribute_summary() );
			$name      .= '' !== $attributes ? ' - ' . wp_strip_all_tags( $attributes ) : '';
			$product['name'] = $name;
			$product['sku']  = (string) $selected_variation->get_sku();
			$product['price'] = (string) $selected_variation->get_price();
			$product['stock_status'] = (string) $selected_variation->get_stock_status();
			$variation_description = (string) $selected_variation->get_description();
			if ( '' !== trim( $variation_description ) ) {
				$product['description'] = $variation_description;
			}
			$image_id = absint( $selected_variation->get_image_id() );
			$image_url = $image_id > 0 ? wp_get_attachment_image_url( $image_id, 'full' ) : false;
			if ( is_string( $image_url ) && '' !== $image_url ) {
				$product['images'] = [ [ 'src' => $image_url ] ];
			}
		}

		$meta        = self::product_meta( $product['meta_data'] ?? [] );
		$seo_title   = trim( (string) ( $meta['_dtb_seo_title'] ?? '' ) );
		$seo_desc    = $selected_variation instanceof WC_Product_Variation
			? trim( (string) $selected_variation->get_meta( '_dtb_seo_description', true ) )
			: trim( (string) ( $meta['_dtb_seo_description'] ?? '' ) );
		$metadata_product = $selected_variation instanceof WC_Product_Variation ? $selected_variation : null;
		if ( ! ( $metadata_product instanceof WC_Product ) && ( '' === $seo_title || '' === $seo_desc ) && function_exists( 'wc_get_product' ) ) {
			$metadata_product = wc_get_product( absint( $product['id'] ?? 0 ) );
		}
		if ( $metadata_product instanceof WC_Product ) {
			$wc_seo_title = trim( (string) $metadata_product->get_meta( '_dtb_seo_title', true ) );
			$wc_seo_desc  = trim( (string) $metadata_product->get_meta( '_dtb_seo_description', true ) );
			$seo_title    = '' !== $wc_seo_title ? $wc_seo_title : $seo_title;
			$seo_desc     = '' !== $wc_seo_desc ? $wc_seo_desc : $seo_desc;
		}
		$seo_desc = self::plain_text( $seo_desc );
		$description = '' !== $seo_desc ? $seo_desc : self::plain_text( $product['short_description'] ?? $product['description'] ?? '' );
		if ( '' === $description ) {
			$description = 'View product details and catalog information from Drywall Toolbox.';
		}
		if ( function_exists( 'mb_strlen' ) && mb_strlen( $description ) > 160 ) {
			$description = rtrim( mb_substr( $description, 0, 159 ) ) . '…';
		} elseif ( strlen( $description ) > 160 ) {
			$description = rtrim( substr( $description, 0, 159 ) ) . '…';
		}

		$custom_canonical = trim( (string) ( $meta['_dtb_seo_canonical'] ?? '' ) );
		$canonical = $selected_variation instanceof WC_Product_Variation
			? DTB_ProductRoutePolicy::variation_url( $slug, $selected_variation )
			: DTB_ProductRoutePolicy::canonical_url( $slug, $custom_canonical );
		$title     = $selected_variation instanceof WC_Product_Variation
			? self::selected_variation_seo_title( $name )
			: self::compact_seo_title( '' !== $seo_title ? $seo_title : $name . ' | Drywall Toolbox' );
		$noindex   = '1' === (string) ( $meta['_dtb_seo_noindex'] ?? '' );
		$image     = '';
		if ( isset( $product['images'][0]['src'] ) && is_string( $product['images'][0]['src'] ) ) {
			$image = esc_url( $product['images'][0]['src'] );
		}

		$content  = '<main class="dtb-home-static-fallback dtb-route-static-content dtb-product-static-content">';
		$content .= '<h1>' . esc_html( $name ) . '</h1>';
		if ( '' !== $image ) {
			$content .= '<img src="' . $image . '" alt="' . esc_attr( $name ) . '" width="640" height="640" loading="eager" />';
		}
		$short_description      = wp_kses_post( (string) ( $product['short_description'] ?? '' ) );
		$full_description       = wp_kses_post( (string) ( $product['description'] ?? '' ) );
		$short_description_text = self::plain_text( $short_description );
		$full_description_text  = self::plain_text( $full_description );
		if ( '' !== $short_description_text ) {
			$content .= '<section><h2>Product overview</h2>' . $short_description . '</section>';
		}
		if ( '' !== $full_description_text && $full_description_text !== $short_description_text ) {
			$content .= '<section><h2>Product details</h2>' . $full_description . '</section>';
		}
		if ( '' === $short_description_text && '' === $full_description_text ) {
			$content .= '<p>' . esc_html( $description ) . '</p>';
		}
		if ( ! empty( $product['sku'] ) && is_string( $product['sku'] ) ) {
			$content .= '<p>SKU: ' . esc_html( $product['sku'] ) . '</p>';
		}
		if ( ! $selected_variation instanceof WC_Product_Variation && function_exists( 'wc_get_product' ) ) {
			$parent_product = $metadata_product instanceof WC_Product ? $metadata_product : wc_get_product( absint( $product['id'] ?? 0 ) );
			if ( $parent_product instanceof WC_Product_Variable ) {
				$variant_links = [];
				$children = $parent_product->get_children();
				$slug_counts = [];
				if ( count( $children ) <= 1000 ) {
					foreach ( $children as $child_id ) {
						$child = wc_get_product( absint( $child_id ) );
						if ( $child instanceof WC_Product_Variation && 'publish' === $child->get_status() ) {
							$child_slug = DTB_ProductRoutePolicy::variation_slug( $child );
							if ( '' !== $child_slug ) { $slug_counts[ $child_slug ] = ( $slug_counts[ $child_slug ] ?? 0 ) + 1; }
						}
					}
				}
			foreach ( count( $children ) <= 1000 ? $children : [] as $child_id ) {
					$child = wc_get_product( absint( $child_id ) );
					if ( ! $child instanceof WC_Product_Variation || 'publish' !== $child->get_status() ) { continue; }
					$variant_slug = DTB_ProductRoutePolicy::variation_slug( $child );
					if ( '' === $variant_slug || 1 !== ( $slug_counts[ $variant_slug ] ?? 0 ) ) { continue; }
					$variant_label = trim( (string) $child->get_attribute_summary() );
					$variant_label = '' !== $variant_label ? $variant_label : (string) $child->get_sku();
					$variant_href = DTB_ProductRoutePolicy::variation_url( $slug, $child );
					$variant_links[] = '<li><a href="' . esc_url( $variant_href ) . '">' . esc_html( $variant_label ) . ' <span>SKU ' . esc_html( (string) $child->get_sku() ) . '</span></a></li>';
				}
				if ( $variant_links ) { $content .= '<nav aria-label="Available product options"><h2>Available options</h2><ul>' . implode( '', $variant_links ) . '</ul></nav>'; }
			}
		}
		if ( class_exists( 'DTB_CatalogSpecificationPolicy' ) && is_array( $product['meta_data'] ?? null ) ) {
			$specs = DTB_CatalogSpecificationPolicy::public_rows_from_meta( $product['meta_data'] );
			$rows  = '';
			foreach ( $specs as $spec ) {
				$label = self::plain_text( $spec['label'] );
				$value = self::plain_text( $spec['value'] );
				if ( '' !== $label && '' !== $value ) {
					$rows .= '<dt>' . esc_html( $label ) . '</dt><dd>' . esc_html( $value ) . '</dd>';
				}
			}
			if ( '' !== $rows ) {
				$content .= '<section><h2>Technical specifications</h2><dl>' . $rows . '</dl></section>';
			}
		}
		$content .= self::render_product_relationship_links( $product );
		$content .= '</main>';

		$shell = file_get_contents( $shell_path );
		if ( ! is_string( $shell ) ) {
			self::unavailable();
		}
		if ( ! self::has_route_markers( $shell ) ) {
			self::unavailable();
		}
		$html = self::replace_seo_tag( $shell, 'title', $title, 'text' );
		$html = self::replace_seo_tag( $html, 'description', $description, 'content' );
		$html = self::replace_seo_tag( $html, 'robots', $noindex ? 'noindex, follow' : 'index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1', 'content' );
		$html = self::replace_seo_tag( $html, 'canonical', $canonical, 'href' );
		$html = self::replace_seo_tag( $html, 'og-type', 'product', 'content' );
		$html = self::replace_seo_tag( $html, 'og-title', $title, 'content' );
		$html = self::replace_seo_tag( $html, 'og-description', $description, 'content' );
		$html = self::replace_seo_tag( $html, 'og-url', $canonical, 'content' );
		if ( '' !== $image ) {
			// Product image for social previews. The markers are optional:
			// shells built before they exist simply keep the default logo,
			// so this stays safe across separate frontend/backend deploys.
			$html = self::replace_seo_tag( $html, 'og-image', $image, 'content' );
			$html = self::replace_seo_tag( $html, 'twitter-image', $image, 'content' );
		}
		$html = self::replace_seo_tag( $html, 'twitter-title', $title, 'content' );
		$html = self::replace_seo_tag( $html, 'twitter-description', $description, 'content' );
		$html = self::replace_route_content( $html, $content );
		if ( ! is_string( $html ) ) {
			self::unavailable();
		}
		$html = self::remove_homepage_hero_preloads( $html );
		$html = self::replace_product_schema( $html, $product, $canonical, $selected_variation );
		if ( $noindex ) {
			header( 'X-Robots-Tag: noindex, follow' );
		}
		self::send_response( $html, strtoupper( (string) ( $_SERVER['REQUEST_METHOD'] ?? 'GET' ) ) );
	}

	public static function maybe_render(): void {
		if ( is_admin() || wp_doing_ajax() || wp_is_json_request() || ( defined( 'REST_REQUEST' ) && REST_REQUEST ) ) {
			return;
		}
		$method = strtoupper( (string) ( $_SERVER['REQUEST_METHOD'] ?? 'GET' ) );
		if ( ! in_array( $method, [ 'GET', 'HEAD' ], true ) ) {
			return;
		}

		$request_uri = (string) ( $_SERVER['REQUEST_URI'] ?? '/' );
		$raw_path    = wp_parse_url( $request_uri, PHP_URL_PATH );
		if ( ! is_string( $raw_path ) || str_contains( $raw_path, "\0" ) ) {
			return;
		}

		$path = '/' . trim( rawurldecode( $raw_path ), '/' );
		if ( str_starts_with( $path, '/staging/' ) ) {
			return;
		}
		if ( preg_match( '~^/help/guides(?:/([a-z0-9-]+))?$~D', $path, $legacy_guide_match ) ) {
			$guide_slug = isset( $legacy_guide_match[1] ) ? sanitize_title( $legacy_guide_match[1] ) : '';
			if ( '' !== $guide_slug && class_exists( 'DTB_BlogContentController' ) && ! DTB_BlogContentController::find_published_article( $guide_slug ) ) {
				self::not_found();
			}
			$target     = home_url( '/resource-center' . ( '' !== $guide_slug ? '/' . rawurlencode( $guide_slug ) : '' ) );
			$query      = wp_parse_url( $request_uri, PHP_URL_QUERY );
			if ( is_string( $query ) && '' !== $query ) {
				$target .= '?' . $query;
			}
			nocache_headers();
			wp_safe_redirect( $target, 301, 'DTB Resource Center URL migration' );
			exit;
		}
		if ( preg_match( '~^/products/brands/([a-z0-9_-]+)/categories/([a-z0-9_-]+)$~D', $path, $legacy_category_match ) ) {
			$query  = wp_parse_url( $request_uri, PHP_URL_QUERY );
			$target = home_url( '/products/brands/' . rawurlencode( $legacy_category_match[1] ) . '/' . rawurlencode( $legacy_category_match[2] ) );
			$target .= is_string( $query ) && '' !== $query ? '?' . $query : '';
			nocache_headers();
			wp_safe_redirect( $target, 301, 'Drywall Toolbox' );
			exit;
		}
		if (
			str_ends_with( $raw_path, '/' )
			&& preg_match( '~^/products/brands/[a-z0-9_-]+/[a-z0-9_-]+$~D', $path )
		) {
			$query  = wp_parse_url( $request_uri, PHP_URL_QUERY );
			$target = home_url( $path ) . ( is_string( $query ) && '' !== $query ? '?' . $query : '' );
			nocache_headers();
			wp_safe_redirect( $target, 301, 'Drywall Toolbox' );
			exit;
		}
		if (
			'1' !== (string) ( $_GET['dtb_storefront'] ?? '' ) // phpcs:ignore WordPress.Security.NonceVerification.Recommended -- routing marker is set only by explicit read-only Apache routes.
			&& null === self::legacy_product_category_query( $path, $_GET )
		) {
			return;
		}
		if (
			'/parts' === $path
			&& isset( $_GET['schematic_brand'], $_GET['schematic'] )
			&& is_string( $_GET['schematic_brand'] )
			&& is_string( $_GET['schematic'] )
			&& class_exists( 'DTB_StorefrontRouteRenderer' )
			&& self::schematic_detail_routes_enabled()
		) {
			$schematic_parts = self::schematic_route_parts(
				sanitize_key( wp_unslash( $_GET['schematic_brand'] ) ),
				sanitize_key( wp_unslash( $_GET['schematic'] ) )
			);
			if ( null !== $schematic_parts ) {
				$page = isset( $_GET['page'] ) && is_string( $_GET['page'] ) && ctype_digit( $_GET['page'] )
					? max( 1, absint( $_GET['page'] ) )
					: 1;
				$variant = isset( $_GET['variant'] ) && is_string( $_GET['variant'] )
					? self::schematic_variant_slug( wp_unslash( $_GET['variant'] ) )
					: '';
				$target = self::tool_parts_path( $schematic_parts['brand'], $schematic_parts['tool'], $page, [], $variant );
				if ( 1 < $page && !( 'tape-tech' === $schematic_parts['brand'] && '07tt' === $schematic_parts['tool'] ) ) {
					$target = add_query_arg( 'page', $page, $target );
				}
				$url = home_url( $target );
				nocache_headers();
				wp_safe_redirect( $url, 301, 'Drywall Toolbox' );
				exit;
			}
		}
		if (
			'/parts' === $path
			&& isset( $_GET['schematic_brand'] )
			&& is_string( $_GET['schematic_brand'] )
			&& ! isset( $_GET['schematic'], $_GET['schematic_category'] )
			&& ! str_contains( (string) wp_unslash( $_GET['schematic_brand'] ), ',' )
			&& class_exists( 'DTB_BrandNormalizer' )
			&& class_exists( 'DTB_CatalogProductRepository' )
		) {
			$raw_brand = sanitize_text_field( wp_unslash( $_GET['schematic_brand'] ) );
			// The schematic catalog's public TapeTech ID is `tape-tech`, while
			// the canonical catalog brand identity is `TapeTech` / `tapetech`.
			if ( 'tape-tech' === sanitize_key( $raw_brand ) ) {
				$raw_brand = 'TapeTech';
			}
			$brand = DTB_BrandNormalizer::normalize( $raw_brand );
			$slug  = sanitize_title( (string) ( $brand['slug'] ?? '' ) );
			$term  = DTB_BrandNormalizer::resolve_term( $slug );
			$parts = '' !== $slug ? DTB_CatalogProductRepository::find_ids(
				[
					'brand'         => $slug,
					'is_parts'      => 1,
					'page'          => 1,
					'per_page'      => 1,
					'sort'          => 'az',
					'include_total' => true,
				]
			) : [];
			if ( $term instanceof WP_Term && absint( $parts['total'] ?? 0 ) > 0 ) {
				nocache_headers();
				wp_safe_redirect( home_url( '/parts/brands/' . rawurlencode( $slug ) ), 301, 'Drywall Toolbox' );
				exit;
			}
		}
		$legacy_product_category = self::legacy_product_category_query( $path, $_GET );
		if ( null !== $legacy_product_category ) {
			$url = home_url( '/products/brands/' . rawurlencode( $legacy_product_category['brand'] ) . '/' . rawurlencode( $legacy_product_category['category'] ) );
			foreach ( [ 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid' ] as $tracking_key ) {
				if ( isset( $_GET[ $tracking_key ] ) && is_string( $_GET[ $tracking_key ] ) ) {
					$url = add_query_arg( $tracking_key, sanitize_text_field( wp_unslash( $_GET[ $tracking_key ] ) ), $url );
				}
			}
			nocache_headers();
			wp_safe_redirect( $url, 301, 'Drywall Toolbox' );
			exit;
		}
		if ( '/schematics' === $path || str_starts_with( $path, '/schematics/' ) ) {
			$legacy_suffix = substr( $path, strlen( '/schematics' ) );
			$target         = '' === $legacy_suffix ? '/parts' : '/parts/schematics' . $legacy_suffix;
			if ( '/parts' === $target && isset( $_GET['brand'] ) && is_string( $_GET['brand'] ) ) {
				$_GET['schematic_brand'] = sanitize_key( wp_unslash( $_GET['brand'] ) );
			}
			if ( '/parts' === $target && isset( $_GET['category'] ) && is_string( $_GET['category'] ) ) {
				$_GET['schematic_category'] = sanitize_key( wp_unslash( $_GET['category'] ) );
			}
			$query = [];
			foreach ( [ 'schematic_brand', 'schematic_category', 'schematic', 'page', 'variant' ] as $key ) {
				if ( isset( $_GET[ $key ] ) && is_string( $_GET[ $key ] ) ) {
					$query[ $key ] = sanitize_text_field( wp_unslash( $_GET[ $key ] ) );
				}
			}
			$url = home_url( $target );
			if ( $query ) {
				$url = add_query_arg( $query, $url );
			}
			nocache_headers();
			wp_safe_redirect( $url, 301, 'Drywall Toolbox' );
			exit;
		}
		if ( '/parts' === $path && isset( $_GET['brand'] ) && is_string( $_GET['brand'] ) && ! str_contains( (string) wp_unslash( $_GET['brand'] ), ',' ) && class_exists( 'DTB_BrandNormalizer' ) ) {
			$brand = DTB_BrandNormalizer::normalize( sanitize_text_field( wp_unslash( $_GET['brand'] ) ) );
			$slug  = sanitize_title( (string) ( $brand['slug'] ?? '' ) );
			if ( '' !== $slug ) {
				$query = [];
				foreach ( [ 'category', 'display_category', 'tool_family', 'product_kind', 'builder_slot', 'workflow_scope', 'search', 'page', 'per_page', 'sort' ] as $key ) {
					if ( isset( $_GET[ $key ] ) && is_string( $_GET[ $key ] ) ) {
						$query[ $key ] = sanitize_text_field( wp_unslash( $_GET[ $key ] ) );
					}
				}
				$url = home_url( '/parts/brands/' . rawurlencode( $slug ) );
				if ( $query ) {
					$url = add_query_arg( $query, $url );
				}
				nocache_headers();
				wp_safe_redirect( $url, 301, 'Drywall Toolbox' );
				exit;
			}
		}
		$public_route_query = array_diff( array_keys( $_GET ), [ 'dtb_storefront' ] );
		if ( empty( $public_route_query ) && preg_match( '~^/parts/brands/([a-z0-9-]+)$~D', $path, $legacy_parts_brand ) ) {
			$legacy_slug = sanitize_title( $legacy_parts_brand[1] );
			$legacy_brand_ids = [ 'tape-tech' => 'tape-tech', 'tapetech' => 'tape-tech', 'columbia' => 'columbia', 'columbia-tools' => 'columbia', 'columbia-taping-tools' => 'columbia', 'surpro' => 'sur-pro', 'sur-pro' => 'sur-pro', 'platinum-drywall-tools' => 'platinum', 'platinum' => 'platinum', 'dura-stilts' => 'dura-stilts', 'durastilts' => 'dura-stilts', 'level5' => 'level5', 'level-5' => 'level5' ];
			$brand_id = $legacy_brand_ids[ $legacy_slug ] ?? '';
			$brand_slug = self::parts_brand_slug( $brand_id );
			if ( '' !== $brand_slug && self::schematic_detail_routes_enabled() ) {
				nocache_headers();
				wp_safe_redirect( home_url( '/parts/' . rawurlencode( $brand_slug ) ), 301, 'Drywall Toolbox' );
				exit;
			}
		}
		if ( preg_match( '~^/parts/brands/([^/]+)$~uD', $path, $parts_brand_match ) && class_exists( 'DTB_BrandNormalizer' ) ) {
			$label = DTB_BrandNormalizer::label_from_slug( sanitize_title( $parts_brand_match[1] ) );
			if ( '' !== $label ) {
				$brand = DTB_BrandNormalizer::normalize( $label );
				$slug  = sanitize_title( (string) ( $brand['slug'] ?? '' ) );
				if ( '' !== $slug && $slug !== $parts_brand_match[1] ) {
					$query = [];
					foreach ( [ 'category', 'display_category', 'tool_family', 'product_kind', 'builder_slot', 'workflow_scope', 'search', 'page', 'per_page', 'sort' ] as $key ) {
						if ( isset( $_GET[ $key ] ) && is_string( $_GET[ $key ] ) ) {
							$query[ $key ] = sanitize_text_field( wp_unslash( $_GET[ $key ] ) );
						}
					}
					$url = home_url( '/parts/brands/' . rawurlencode( $slug ) );
					if ( $query ) {
						$url = add_query_arg( $query, $url );
					}
					nocache_headers();
					wp_safe_redirect( $url, 301, 'Drywall Toolbox' );
					exit;
				}
			}
		}

		$schematic_route = self::schematic_route( $path );
		if ( null !== $schematic_route ) {
			if ( isset( $_GET['page'] ) && is_string( $_GET['page'] ) && ctype_digit( $_GET['page'] ) ) {
				$schematic_route['page'] = max( 1, absint( $_GET['page'] ) );
			}
			$variant = $schematic_route['variant'];
			if ( isset( $_GET['variant'] ) && is_string( $_GET['variant'] ) ) {
				$variant = self::schematic_variant_slug( wp_unslash( $_GET['variant'] ) );
			}
			$target = self::tool_parts_path( $schematic_route['brand'], $schematic_route['tool'], $schematic_route['page'], [], $variant );
			if ( ! empty( $schematic_route['legacy'] ) && '' !== $target && '' === (string) ( $schematic_route['page_slug'] ?? '' ) ) {
				if ( 1 < $schematic_route['page'] && ! ( 'tape-tech' === $schematic_route['brand'] && '07tt' === $schematic_route['tool'] ) ) {
					$target = add_query_arg( 'page', absint( $schematic_route['page'] ), $target );
				}
				$url = home_url( $target );
				nocache_headers();
				wp_safe_redirect( $url, 301, 'Drywall Toolbox' );
				exit;
			}
			self::render_schematic( $schematic_route['brand'], $schematic_route['tool'], $variant, $schematic_route['page'], $method, (string) ( $schematic_route['page_slug'] ?? '' ), (string) ( $schematic_route['category'] ?? '' ) );
		}

		$parts_hub = self::parts_hub_route( $path );
		if ( null !== $parts_hub ) {
			self::render_parts_hub( $parts_hub['brand'], $parts_hub['category'], $method, $path );
		}

		$taxonomy_route = self::taxonomy_route( $path );
		if ( null !== $taxonomy_route ) {
			self::render_taxonomy( $taxonomy_route['taxonomy'], $taxonomy_route['slug'], $path, $method, (bool) ( $taxonomy_route['parts'] ?? false ), (string) ( $taxonomy_route['parts_category'] ?? '' ), (string) ( $taxonomy_route['brand_slug'] ?? '' ) );
		}

		$blog_route = apply_filters( 'dtb_storefront_blog_route', null, $path );
		if ( is_array( $blog_route ) ) {
			if ( ! empty( $blog_route['_dtb_blog_not_found'] ) ) {
				self::not_found();
			}
			if ( ! empty( $blog_route['_dtb_blog_unavailable'] ) ) {
				self::unavailable();
			}
			if (
				! is_string( $blog_route['title'] ?? null )
				|| ! is_string( $blog_route['description'] ?? null )
				|| ! is_string( $blog_route['canonical'] ?? null )
				|| ! is_string( $blog_route['content'] ?? null )
			) {
				self::unavailable();
			}
			self::render_route_document(
				$blog_route['title'],
				$blog_route['description'],
				$blog_route['canonical'],
				$blog_route['content'],
				$method,
				(bool) ( $blog_route['noindex'] ?? false ),
				is_string( $blog_route['image'] ?? null ) ? $blog_route['image'] : '',
				is_array( $blog_route['schema'] ?? null ) ? $blog_route['schema'] : null,
				is_string( $blog_route['og_type'] ?? null ) ? $blog_route['og_type'] : 'website',
				is_string( $blog_route['image_alt'] ?? null ) ? $blog_route['image_alt'] : ''
			);
		}

		$document_root = dirname( ABSPATH );
		$manifest_path = $document_root . '/' . self::MANIFEST_FILE;
		$manifest_size = is_file( $manifest_path ) ? filesize( $manifest_path ) : false;
		if ( false === $manifest_size || $manifest_size < 2 || $manifest_size > self::MAX_MANIFEST_BYTES || ! is_readable( $manifest_path ) ) {
			self::unavailable();
		}

		$manifest_json = file_get_contents( $manifest_path );
		$manifest      = is_string( $manifest_json ) ? json_decode( $manifest_json, true ) : null;
		$route         = is_array( $manifest ) && 1 === ( $manifest['version'] ?? null )
			? ( $manifest['routes'][ $path ] ?? null )
			: null;
		if ( ! is_array( $route ) ) {
			if ( preg_match( '~^/resource-center/[a-z0-9-]+$~D', $path ) ) {
				self::not_found();
			}
			self::unavailable();
		}

		$route = self::validated_route( $route );
		if ( null === $route ) {
			self::unavailable();
		}

		$shell_path = $document_root . '/index.html';
		$shell_size = is_file( $shell_path ) ? filesize( $shell_path ) : false;
		if ( false === $shell_size || $shell_size < 1 || $shell_size > self::MAX_SHELL_BYTES || ! is_readable( $shell_path ) ) {
			self::unavailable();
		}

		$shell = file_get_contents( $shell_path );
		if ( ! is_string( $shell ) || ! self::has_route_markers( $shell ) ) {
			self::unavailable();
		}

		$canonical = home_url( $path );
		$title     = $route['title'] . ' | Drywall Toolbox';
		if ( '/' === $path ) {
			$title = $route['title'];
		}
		$noindex   = self::has_noncanonical_catalog_query( $path ) || in_array( $path, [ '/returns', '/repairs/start' ], true );
		$catalog_page = null;
		if ( '/products' === $path && ! $noindex ) {
			$pagination = self::products_pagination_policy( $_GET ); // phpcs:ignore WordPress.Security.NonceVerification.Recommended -- public pagination.
			$page = $pagination['page'];
			$noindex = $pagination['noindex'];
			$catalog_page = self::products_catalog_page( $page );
			if ( $page > $catalog_page['max_pages'] ) {
				self::not_found();
			}
			if ( $page > 1 ) {
				$canonical = add_query_arg( 'page', $page, home_url( '/products' ) );
				$title = 'Products - Page ' . $page . ' | Drywall Toolbox';
			}
		}
		$content = self::render_content( $route, $path, $catalog_page );
		$html      = self::replace_seo_tag( $shell, 'title', $title, 'text' );
		$html      = self::replace_seo_tag( $html, 'description', $route['description'], 'content' );
		$html      = self::replace_seo_tag( $html, 'robots', $noindex ? 'noindex, follow' : 'index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1', 'content' );
		$html      = self::replace_seo_tag( $html, 'canonical', $canonical, 'href' );
		$html      = self::replace_seo_tag( $html, 'og-title', $title, 'content' );
		$html      = self::replace_seo_tag( $html, 'og-description', $route['description'], 'content' );
		$html      = self::replace_seo_tag( $html, 'og-url', $canonical, 'content' );
		$html      = self::replace_seo_tag( $html, 'twitter-title', $title, 'content' );
		$html      = self::replace_seo_tag( $html, 'twitter-description', $route['description'], 'content' );
		$html      = self::replace_route_content( $html, $content );
		if ( ! is_string( $html ) ) {
			self::unavailable();
		}
		if ( '/' !== $path ) {
			$html = self::remove_homepage_hero_preloads( $html );
		}
		if ( $noindex ) {
			header( 'X-Robots-Tag: noindex, follow' );
		}

		self::send_response( $html, $method );
	}

	/** Map legacy brand-filtered category URLs to the canonical nested route. */
	private static function legacy_product_category_query( string $path, array $query ): ?array {
		if ( ! preg_match( '~^/category/([a-z0-9_-]+)$~D', $path, $matches ) || ! isset( $query['brand'] ) || ! is_string( $query['brand'] ) ) {
			return null;
		}
		$brand_values = array_filter( array_map( 'trim', explode( ',', sanitize_text_field( wp_unslash( $query['brand'] ) ) ) ) );
		$allowed_keys = [ 'brand', 'dtb_storefront', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid' ];
		if (
			1 !== count( $brand_values )
			|| array_diff( array_map( 'sanitize_key', array_keys( $query ) ), $allowed_keys )
			|| ( isset( $query['dtb_storefront'] ) && '1' !== (string) $query['dtb_storefront'] )
		) {
			return null;
		}
		$brand_term = class_exists( 'DTB_BrandNormalizer' ) ? DTB_BrandNormalizer::resolve_term( sanitize_title( (string) reset( $brand_values ) ) ) : false;
		$category_term = get_term_by( 'slug', sanitize_title( $matches[1] ), 'product_cat' );
		if ( ! $brand_term instanceof WP_Term || ! $category_term instanceof WP_Term ) {
			return null;
		}
		return [ 'brand' => (string) $brand_term->slug, 'category' => (string) $category_term->slug ];
	}

	/** Resolve legacy schematic URLs and canonical dedicated tool-parts URLs. */
	private static function schematic_route( string $path ): ?array {
		if ( preg_match( '~^/parts/schematics/([a-z0-9_-]+)/([a-z0-9_-]+)(?:/([a-z0-9-]+))?$~D', $path, $matches ) ) {
			return [ 'brand' => self::canonical_schematic_brand_id( $matches[1] ), 'tool' => sanitize_key( $matches[2] ), 'variant' => isset( $matches[3] ) ? sanitize_title( $matches[3] ) : '', 'page' => 1, 'legacy' => true ];
		}
		if ( preg_match( '~^/parts/([a-z0-9-]+-parts)/(?:categories/)?([a-z0-9-]+)/([a-z0-9-]+-parts)/variant/([a-z0-9-]+)$~D', $path, $matches ) ) {
			$brand = self::schematic_brand_id_from_parts_slug( $matches[1] );
			$category = sanitize_key( $matches[2] );
			$tool_route = sanitize_title( $matches[3] );
			$tool = preg_replace( '/-parts$/', '', $tool_route );
			return '' === $brand ? null : [ 'brand' => $brand, 'tool' => sanitize_key( (string) $tool ), 'variant' => sanitize_title( $matches[4] ), 'page' => 1, 'page_slug' => '', 'category' => $category, 'legacy' => false ];
		}
		if ( preg_match( '~^/parts/([a-z0-9-]+-parts)/(?:categories/)?([a-z0-9-]+)/([a-z0-9-]+)(?:/([a-z0-9-]+))?$~D', $path, $matches ) ) {
			$brand = self::schematic_brand_id_from_parts_slug( $matches[1] );
			if ( '' === $brand ) {
				return null;
			}
			$category = sanitize_key( $matches[2] );
			$leaf     = sanitize_title( $matches[3] );
			$tool     = '';
			$variant  = '';
			$page     = 1;
			$page_slug = '';
			$prefix   = self::schematic_id_prefix( $brand ) . '-';
			if ( 'tape-tech' === $brand && 'automatic-tapers' === $category && in_array( $leaf, [ 'tapetech-taper-body-parts', 'tapetech-taper-header-parts' ], true ) ) {
				$tool = '07tt';
				$page = 'tapetech-taper-header-parts' === $leaf ? 2 : 1;
			} elseif ( defined( 'DTB_SKU_SCHEMATIC_MAP' ) && isset( DTB_SKU_SCHEMATIC_MAP[ strtoupper( $leaf ) ] ) ) {
				$sku_route = DTB_SKU_SCHEMATIC_MAP[ strtoupper( $leaf ) ];
				$schematic_id = sanitize_key( (string) ( $sku_route['schematic_id'] ?? '' ) );
				$mapped_category = DTB_SCHEMATIC_BRAND_CATEGORY_MAP[ $schematic_id ]['category_id'] ?? ( DTB_SCHEMATIC_BRAND_DISPLAY_MAP[ $schematic_id ]['category_id'] ?? '' );
				if ( ! str_starts_with( $schematic_id, $prefix ) || sanitize_key( (string) $mapped_category ) !== $category ) {
					return null;
				}
				$tool    = substr( $schematic_id, strlen( $prefix ) );
				$variant = self::schematic_variant_slug( $leaf );
			} elseif ( isset( $matches[4] ) && str_ends_with( $leaf, '-parts' ) ) {
				$tool = substr( $leaf, 0, -6 );
				$page_slug = sanitize_title( $matches[4] );
			} elseif ( str_ends_with( $leaf, '-parts' ) ) {
				$tool = substr( $leaf, 0, -6 );
			} else {
				return null;
			}
			return [ 'brand' => $brand, 'tool' => sanitize_key( $tool ), 'variant' => $variant, 'page' => $page, 'page_slug' => $page_slug, 'category' => $category, 'legacy' => false ];
		}
		if ( ! preg_match( '~^/parts/([a-z0-9-]+-parts)/([a-z0-9-]+-parts)(?:/(?!variant/)([a-z0-9-]+))?(?:/variant/([a-z0-9-]+))?$~D', $path, $matches ) ) {
			return null;
		}
		$brand = self::schematic_brand_id_from_parts_slug( $matches[1] );
		if ( '' === $brand ) {
			return null;
		}
		$tool_route = sanitize_title( $matches[2] );
		$page       = 1;
		if ( 'tape-tech' === $brand && 'tapetech-taper-header-parts' === $tool_route ) {
			$tool = '07tt';
			$page = 2;
		} elseif ( 'tape-tech' === $brand && 'tapetech-taper-body-parts' === $tool_route ) {
			$tool = '07tt';
		} else {
			$tool = preg_replace( '/-parts$/', '', $tool_route );
		}
		return [ 'brand' => $brand, 'tool' => sanitize_key( (string) $tool ), 'variant' => isset( $matches[4] ) ? sanitize_title( $matches[4] ) : '', 'page' => $page, 'page_slug' => isset( $matches[3] ) ? sanitize_title( $matches[3] ) : '', 'category' => '', 'legacy' => true ];
	}

	/** Resolve the canonical brand hub/category routes. */
	private static function parts_hub_route( string $path ): ?array {
		if ( ! preg_match( '~^/parts/([a-z0-9-]+-parts)(?:/(?:categories/)?([a-z0-9-]+))?$~D', $path, $matches ) ) {
			return null;
		}
		$brand = self::schematic_brand_id_from_parts_slug( $matches[1] );
		return '' === $brand ? null : [ 'brand' => $brand, 'category' => isset( $matches[2] ) ? sanitize_title( $matches[2] ) : '' ];
	}

	private static function schematic_brand_id_from_parts_slug( string $slug ): string {
		$map = [ 'tapetech-parts' => 'tape-tech', 'columbia-tools-parts' => 'columbia', 'surpro-parts' => 'sur-pro', 'platinum-drywall-tools-parts' => 'platinum', 'dura-stilts-parts' => 'dura-stilts', 'level5-parts' => 'level5', 'asgard-parts' => 'asgard' ];
		return $map[ sanitize_title( $slug ) ] ?? '';
	}

	public static function parts_brand_slug( string $brand_id ): string {
		$map = [ 'tape-tech' => 'tapetech-parts', 'columbia' => 'columbia-tools-parts', 'sur-pro' => 'surpro-parts', 'platinum' => 'platinum-drywall-tools-parts', 'dura-stilts' => 'dura-stilts-parts', 'level5' => 'level5-parts', 'asgard' => 'asgard-parts' ];
		return $map[ self::canonical_schematic_brand_id( $brand_id ) ] ?? '';
	}

	public static function tool_parts_path( string $brand_id, string $tool_slug, int $page = 1, array $pages = [], string $variant_slug = '' ): string {
		$brand_id = self::canonical_schematic_brand_id( $brand_id );
		$tool_slug = sanitize_key( $tool_slug );
		$brand_slug = self::parts_brand_slug( $brand_id );
		if ( '' === $brand_slug || '' === $tool_slug ) {
			return '';
		}
		$schematic_id = self::schematic_id_prefix( $brand_id ) . '-' . $tool_slug;
		$category_id = '';
		if ( defined( 'DTB_SCHEMATIC_BRAND_CATEGORY_MAP' ) ) {
			$category_id = (string) ( DTB_SCHEMATIC_BRAND_CATEGORY_MAP[ $schematic_id ]['category_id'] ?? '' );
		}
		if ( '' === $category_id && defined( 'DTB_SCHEMATIC_BRAND_DISPLAY_MAP' ) ) {
			$category_id = (string) ( DTB_SCHEMATIC_BRAND_DISPLAY_MAP[ $schematic_id ]['category_id'] ?? '' );
		}
		$category_slug = sanitize_title( $category_id );
		if ( '' === $category_slug ) {
			return '';
		}
		$base_path = '/parts/' . rawurlencode( $brand_slug ) . '/' . rawurlencode( $category_slug ) . '/';
		if ( 'tape-tech' === $brand_id && '07tt' === $tool_slug ) {
			if ( ! in_array( $page, [ 1, 2 ], true ) ) {
				return '';
			}
			$tool_slug = 1 === $page ? 'tapetech-taper-body-parts' : 'tapetech-taper-header-parts';
		} else {
			$tool_path_slug = $tool_slug . '-parts';
			$public_pages = array_values( array_filter( $pages, 'is_array' ) );
			if ( count( $public_pages ) > 1 && self::schematic_sheet_routes_enabled() ) {
				$selected_page = null;
				foreach ( $public_pages as $candidate ) {
					if ( absint( $candidate['page_number'] ?? 0 ) === $page ) {
						$selected_page = $candidate;
						break;
					}
				}
				if ( null === $selected_page ) {
					return '';
				}
				$page_sku = '';
				if ( preg_match( '/\(([A-Z0-9][A-Z0-9.-]{1,24})\)\s*$/i', (string) ( $selected_page['label'] ?? '' ), $sku_match ) ) {
					$page_sku = self::schematic_variant_slug( $sku_match[1] );
				}
				$page_slug = '' !== $page_sku ? $page_sku : self::schematic_page_slug( $selected_page );
				if ( '' !== $page_sku ) {
					return $base_path . rawurlencode( $page_slug );
				}
				$slug_count = 0;
				foreach ( $public_pages as $candidate ) {
					if ( self::schematic_page_slug( $candidate ) === $page_slug ) {
						++$slug_count;
					}
				}
				if ( $slug_count > 1 ) {
					$page_slug .= '-page-' . absint( $selected_page['page_number'] ?? 0 );
				}
				$path = $base_path . rawurlencode( $tool_path_slug ) . '/' . rawurlencode( $page_slug );
				return $path;
			}
			$tool_slug .= '-parts';
		}
		$path = $base_path . rawurlencode( $tool_slug );
		$variant_slug = self::schematic_variant_slug( $variant_slug );
		return '' !== $variant_slug ? $path . '/' . rawurlencode( $variant_slug ) : $path;
	}

	/** Match the frontend SKU route contract without locale-dependent transliteration. */
	public static function schematic_variant_slug( string $sku ): string {
		$slug = preg_replace( '/[^a-z0-9]+/', '-', strtolower( trim( $sku ) ) );
		return is_string( $slug ) ? trim( $slug, '-' ) : '';
	}

	/** Stable readable route fragment for an authoritative schematic page. */
	private static function schematic_page_slug( array $page ): string {
		$label = sanitize_title( (string) ( $page['route_slug'] ?? $page['label'] ?? '' ) );
		return '' !== $label && ! preg_match( '/^page-?\d*$/', $label )
			? $label
			: 'page-' . max( 1, absint( $page['page_number'] ?? 1 ) );
	}

	/**
	 * Resolve a public brand and immutable schematic ID to the canonical URL
	 * brand/tool parts. TapeTech's public brand ID differs from its record prefix.
	 *
	 * @return array{brand:string,tool:string}|null
	 */
	public static function schematic_route_parts( string $brand_id, string $schematic_id ): ?array {
		$brand_id     = self::canonical_schematic_brand_id( $brand_id );
		$schematic_id = sanitize_key( $schematic_id );
		$prefix       = self::schematic_id_prefix( $brand_id ) . '-';
		if ( '' === $brand_id || '' === $schematic_id || ! str_starts_with( $schematic_id, $prefix ) ) {
			return null;
		}

		$tool_slug = substr( $schematic_id, strlen( $prefix ) );
		return '' !== $tool_slug && preg_match( '~^[a-z0-9_-]{1,128}$~D', $tool_slug )
			? [ 'brand' => $brand_id, 'tool' => $tool_slug ]
			: null;
	}

	private static function canonical_schematic_brand_id( string $brand_id ): string {
		$brand_id = sanitize_key( $brand_id );
		return 'tapetech' === $brand_id ? 'tape-tech' : $brand_id;
	}

	private static function schematic_id_prefix( string $brand_id ): string {
		return 'tape-tech' === self::canonical_schematic_brand_id( $brand_id )
			? 'tapetech'
			: self::canonical_schematic_brand_id( $brand_id );
	}

	/**
	 * Keep detail routes and their sitemap inventory gated until the matching
	 * frontend route contract is present in the deployed public manifest.
	 */
	public static function schematic_detail_routes_enabled(): bool {
		$manifest = self::public_routes_manifest();
		return is_array( $manifest ) && true === ( $manifest['capabilities']['schematic_detail_routes'] ?? false );
	}

	/** Enable clean per-sheet URLs only after their frontend routes ship. */
	public static function schematic_sheet_routes_enabled(): bool {
		$manifest = self::public_routes_manifest();
		return self::schematic_detail_routes_enabled() && is_array( $manifest ) && true === ( $manifest['capabilities']['schematic_sheet_routes'] ?? false );
	}

	/** Read the deployed public route contract once per request. */
	private static function public_routes_manifest(): ?array {
		static $manifest = null;
		static $loaded = false;
		if ( $loaded ) {
			return $manifest;
		}
		$loaded = true;
		$manifest_path = dirname( ABSPATH ) . '/' . self::MANIFEST_FILE;
		$manifest_size = is_file( $manifest_path ) ? filesize( $manifest_path ) : false;
		if ( false === $manifest_size || $manifest_size < 2 || $manifest_size > self::MAX_MANIFEST_BYTES || ! is_readable( $manifest_path ) ) {
			return null;
		}

		$manifest_json = file_get_contents( $manifest_path );
		$decoded = is_string( $manifest_json ) ? json_decode( $manifest_json, true ) : null;
		$manifest = is_array( $decoded ) ? $decoded : null;
		return $manifest;
	}

	/**
	 * Render a published schematic from the DTB public projection. WooCommerce
	 * remains the authority for linked product URLs, prices, and availability.
	 */
	private static function render_schematic( string $brand_id, string $tool_slug, string $variant_slug, int $page_number, string $method, string $requested_page_slug = '', string $requested_category = '' ): void {
		if ( ! self::schematic_detail_routes_enabled() ) {
			self::not_found();
		}

		$brand_id = self::canonical_schematic_brand_id( $brand_id );
		$prefix   = self::schematic_id_prefix( $brand_id );
		$tool     = sanitize_key( $tool_slug );
		$schematic_id = str_starts_with( $tool, $prefix . '-' ) ? $tool : $prefix . '-' . $tool;
		$route_parts  = self::schematic_route_parts( $brand_id, $schematic_id );
		if ( null === $route_parts ) {
			self::not_found();
		}
		$tool_slug = $route_parts['tool'];
		$request      = new WP_REST_Request( 'GET', '/dtb/v1/schematics/' . rawurlencode( $schematic_id ) );
		$response     = rest_do_request( $request );
		if ( is_wp_error( $response ) ) {
			$error_data = $response->get_error_data();
			$error_code = is_array( $error_data ) ? absint( $error_data['status'] ?? 0 ) : 0;
			if ( 404 === $error_code ) {
				self::not_found();
			}
			self::unavailable();
		}
		if ( ! $response instanceof WP_REST_Response ) {
			self::unavailable();
		}

		$status = $response->get_status();
		if ( 404 === $status ) {
			self::not_found();
		}
		if ( 200 !== $status ) {
			self::unavailable();
		}
		$detail = $response->get_data();
		if (
			! is_array( $detail )
			|| $schematic_id !== sanitize_key( (string) ( $detail['id'] ?? '' ) )
			|| $brand_id !== self::canonical_schematic_brand_id( (string) ( $detail['brand']['id'] ?? '' ) )
		) {
			self::not_found();
		}

		$brand_name = trim( (string) ( $detail['brand']['name'] ?? '' ) );
		$tool_name  = trim( (string) ( $detail['title'] ?? '' ) );
		if ( '' === $tool_name ) {
			$tool_name = ucwords( str_replace( '-', ' ', $tool_slug ) );
		}
		if ( '' === $brand_name || '' === $tool_name ) {
			self::unavailable();
		}
		$all_pages = array_values( array_filter( (array) ( $detail['pages'] ?? [] ), 'is_array' ) );
		$public_pages = array_values( array_filter( $all_pages, static fn( array $page ): bool => ! in_array( (string) ( $page['lifecycle_state'] ?? '' ), [ 'missing_asset', 'retired' ], true ) ) );
		$detail_category = sanitize_key( (string) ( $detail['category']['id'] ?? '' ) );
		if ( '' !== $requested_category && $requested_category !== $detail_category ) {
			self::not_found();
		}
		if ( '' !== $requested_page_slug ) {
			$matched_page = null;
			foreach ( $public_pages as $candidate ) {
				$base_slug = self::schematic_page_slug( $candidate );
				$numbered_slug = $base_slug . '-page-' . absint( $candidate['page_number'] ?? 0 );
				if ( $requested_page_slug === $base_slug || $requested_page_slug === $numbered_slug ) {
					$matched_page = $candidate;
					$page_number = absint( $candidate['page_number'] ?? 0 );
					break;
				}
			}
			if ( null === $matched_page ) {
				// For a single-sheet schematic, the final path segment is a
				// selected size/SKU. Multi-sheet schematics reserve it for pages.
				if ( 1 !== count( $public_pages ) ) {
					self::not_found();
				}
				$variant_slug = $requested_page_slug;
				$requested_page_slug = '';
			}
		}

		$selected_variant = null;
		$variants = array_values( array_filter( (array) ( $detail['variant_options'] ?? [] ), 'is_array' ) );
		if ( '' !== $variant_slug ) {
			$sku_matches = [];
			foreach ( $variants as $variant ) {
				$sku = is_string( $variant['sku'] ?? null ) ? trim( $variant['sku'] ) : '';
				if ( '' !== $sku && $variant_slug === self::schematic_variant_slug( $sku ) ) { $sku_matches[] = $variant; }
			}
			if ( count( $sku_matches ) > 1 ) { self::not_found(); }
			if ( 1 === count( $sku_matches ) ) {
				$selected_variant = $sku_matches[0];
			} else {
				$key_matches = [];
				foreach ( $variants as $variant ) {
					$key = is_string( $variant['key'] ?? null ) ? trim( $variant['key'] ) : '';
					if ( '' !== $key && $variant_slug === self::schematic_variant_slug( $key ) ) { $key_matches[] = $variant; }
				}
				if ( count( $key_matches ) > 1 ) { self::not_found(); }
				if ( 1 === count( $key_matches ) ) { $selected_variant = $key_matches[0]; }
			}
			if ( null === $selected_variant ) {
				self::not_found();
			}
			if ( '' === trim( (string) ( $selected_variant['sku'] ?? '' ) ) ) {
				$family_path = self::tool_parts_path( $brand_id, $tool_slug, $page_number, $public_pages );
				if ( '' !== $family_path ) {
					nocache_headers();
					wp_safe_redirect( home_url( $family_path ), 301, 'DTB schematic option without SKU' );
					exit;
				}
				self::not_found();
			}
		}
		if ( count( $public_pages ) > 1 && '' !== $variant_slug && '' === $requested_page_slug ) {
			foreach ( $public_pages as $candidate ) {
				if ( preg_match( '/\(([A-Z0-9][A-Z0-9.-]{1,24})\)\s*$/i', (string) ( $candidate['label'] ?? '' ), $sku_match ) && self::schematic_variant_slug( $sku_match[1] ) === $variant_slug ) {
					$page_number = absint( $candidate['page_number'] ?? 1 );
					$selected_variant = null;
					foreach ( $variants as $candidate_variant ) {
						if ( strtoupper( (string) ( $candidate_variant['sku'] ?? '' ) ) === strtoupper( $sku_match[1] ) ) {
							$selected_variant = $candidate_variant;
							break;
						}
					}
					break;
				}
			}
		}
		if ( count( $public_pages ) > 1 && '' !== $requested_page_slug ) {
			foreach ( $public_pages as $candidate ) {
				if ( absint( $candidate['page_number'] ?? 0 ) !== $page_number || ! preg_match( '/\(([A-Z0-9][A-Z0-9.-]{1,24})\)\s*$/i', (string) ( $candidate['label'] ?? '' ), $sku_match ) ) {
					continue;
				}
				$variant_slug = self::schematic_variant_slug( $sku_match[1] );
				foreach ( $variants as $candidate_variant ) {
					if ( strtoupper( (string) ( $candidate_variant['sku'] ?? '' ) ) === strtoupper( $sku_match[1] ) ) {
						$selected_variant = $candidate_variant;
						break;
					}
				}
				break;
			}
		}
		$canonical_path = self::tool_parts_path( $brand_id, $tool_slug, $page_number, $public_pages, $variant_slug );
		if ( '' === $canonical_path ) {
			self::not_found();
		}
		$request_path = '/' . trim( (string) wp_parse_url( (string) ( $_SERVER['REQUEST_URI'] ?? '/' ), PHP_URL_PATH ), '/' );
		if ( $request_path !== $canonical_path || ( isset( $_GET['page'] ) && self::schematic_sheet_routes_enabled() ) ) {
			nocache_headers();
			wp_safe_redirect( home_url( $canonical_path ), 301, 'Drywall Toolbox' );
			exit;
		}
		$canonical      = home_url( $canonical_path );
		$page_label = '';
		if ( count( $public_pages ) > 1 ) {
			foreach ( $public_pages as $candidate ) {
				if ( absint( $candidate['page_number'] ?? 0 ) === $page_number ) {
					$page_label = sanitize_text_field( (string) ( $candidate['label'] ?? '' ) );
					break;
				}
			}
		}
		$is_page_variant = count( $public_pages ) > 1 && is_array( $selected_variant );
		$normalized_tool_name = preg_replace( '/\s*\((?:80|81)XXTT\)/i', '', $tool_name );
		$page_heading = 'tape-tech' === $brand_id && '07tt' === $tool_slug
			? ( 1 === $page_number ? 'TapeTech Taper Body Parts' : 'TapeTech Taper Head Parts' )
			: ( $is_page_variant
				? trim( (string) $normalized_tool_name . ' ' . $page_label )
				: $brand_name . ' ' . $tool_name . ( '' !== $page_label ? ' ' . $page_label : '' ) . ' Parts' );
		$title          = ( count( $public_pages ) > 1 || ( 'tape-tech' === $brand_id && '07tt' === $tool_slug ) )
			? $page_heading . ' | Drywall Toolbox'
			: self::schematic_seo_title( $brand_name, $tool_name, $selected_variant ) . ' | Drywall Toolbox';
		$title          = self::compact_parts_title( $title );
		$description_tool_name = count( $public_pages ) > 1 && is_array( $selected_variant ) ? trim( (string) $normalized_tool_name ) : $tool_name;
		$description_tool_name = preg_replace( '/^(?:' . preg_quote( $brand_name, '/' ) . '\s+)+/i', '', $description_tool_name ) ?? $description_tool_name;
		$description = self::truncate(
			'View the ' . $brand_name . ' ' . $description_tool_name . ( '' !== $page_label ? ' ' . $page_label : '' ) . ' parts schematic, review numbered callouts, and open verified replacement parts in the Drywall Toolbox catalog.',
			160
		);

		$content = '<main class="dtb-home-static-fallback dtb-route-static-content dtb-schematic-static-content">';
		$brand_hub = '/parts/' . self::parts_brand_slug( $brand_id );
		$category_name = sanitize_text_field( (string) ( $detail['category']['name'] ?? $detail_category ) );
		$category_hub = $brand_hub . '/' . rawurlencode( $detail_category );
		$content .= '<nav aria-label="Breadcrumb"><ol><li><a href="' . esc_url( home_url( '/' ) ) . '">Home</a></li><li><a href="' . esc_url( home_url( '/parts' ) ) . '">Replacement Parts</a></li><li><a href="' . esc_url( home_url( $brand_hub ) ) . '">' . esc_html( $brand_name ) . '</a></li><li><a href="' . esc_url( home_url( $category_hub ) ) . '">' . esc_html( $category_name ) . '</a></li><li aria-current="page">' . esc_html( $page_heading ) . '</li></ol></nav>';
		$content .= '<h1>' . esc_html( $page_heading ) . '</h1>';
		$content .= '<p>' . esc_html( $description ) . '</p>';

		$variant_links = [];
		$variant_slug_counts = [];
		foreach ( $variants as $variant ) {
			$sku = is_string( $variant['sku'] ?? null ) ? trim( $variant['sku'] ) : '';
			$slug = self::schematic_variant_slug( $sku );
			if ( '' !== $sku && '' !== $slug ) { $variant_slug_counts[ $slug ] = ( $variant_slug_counts[ $slug ] ?? 0 ) + 1; }
		}
		foreach ( count( $public_pages ) > 1 ? [] : $variants as $variant ) {
			$sku   = is_string( $variant['sku'] ?? null ) ? trim( $variant['sku'] ) : '';
			$key   = is_string( $variant['key'] ?? null ) ? trim( $variant['key'] ) : '';
			$label = is_string( $variant['label'] ?? null ) ? trim( $variant['label'] ) : '';
			$slug  = self::schematic_variant_slug( $sku );
			if ( '' === $sku || '' === $slug || 1 !== ( $variant_slug_counts[ $slug ] ?? 0 ) || '' === $label ) {
				continue;
			}
			$selected = is_array( $selected_variant ) && ( ( '' !== $sku && $sku === (string) ( $selected_variant['sku'] ?? '' ) ) || ( '' === $sku && $key === (string) ( $selected_variant['key'] ?? '' ) ) );
			$href = home_url( self::tool_parts_path( $brand_id, $tool_slug, $page_number, $public_pages, $slug ) );
			$variant_links[] = '<li><a href="' . esc_url( $href ) . '"' . ( $selected ? ' aria-current="page"' : '' ) . '>' . esc_html( $label ) . ( '' !== $sku ? ' <span>SKU ' . esc_html( $sku ) . '</span>' : '' ) . '</a></li>';
		}
		if ( ! empty( $variant_links ) ) {
			$content .= '<nav aria-label="Select tool size"><h2>Available sizes</h2><ul>' . implode( '', $variant_links ) . '</ul></nav>';
		}
		if ( is_array( $selected_variant ) ) {
			$content .= '<p>Selected size: ' . esc_html( (string) ( $selected_variant['label'] ?? '' ) ) . ( ! empty( $selected_variant['sku'] ) ? ' (SKU ' . esc_html( (string) $selected_variant['sku'] ) . ')' : '' ) . '</p>';
		}

		$pages = $all_pages;
		if ( count( $public_pages ) > 1 || ( 'tape-tech' === $brand_id && '07tt' === $tool_slug ) ) {
			$pages = array_values( array_filter( $pages, static fn( array $page ): bool => absint( $page['page_number'] ?? 0 ) === $page_number ) );
		}
		$parts = array_values( array_filter( (array) ( $detail['parts'] ?? [] ), 'is_array' ) );
		$parts_by_ref = [];
		$visible_part_refs = [];
		foreach ( $pages as $page ) {
			foreach ( (array) ( $page['part_refs'] ?? [] ) as $reference ) {
				if ( is_string( $reference ) ) {
					$part_key = sanitize_key( $reference );
					if ( '' !== $part_key ) {
						$visible_part_refs[ $part_key ] = true;
					}
				}
			}
		}
		$display_product_ids = [];
		foreach ( $parts as $part ) {
			$part_key = sanitize_key( (string) ( $part['part_ref'] ?? '' ) );
			if ( '' !== $part_key ) {
				$parts_by_ref[ $part_key ] = $part;
			}
			$product_projection = is_array( $part['product'] ?? null ) ? $part['product'] : [];
			$product_id         = absint( $product_projection['id'] ?? 0 );
			$product_url        = trim( (string) ( $part['product_url'] ?? '' ) );
			if ( isset( $visible_part_refs[ $part_key ] ) && $product_id > 0 && '' !== $product_url ) {
				$display_product_ids[] = $product_id;
			}
		}
		$display_products = [];
		$display_product_ids = array_slice( array_values( array_unique( $display_product_ids ) ), 0, 500 );
		if ( $display_product_ids && function_exists( 'wc_get_products' ) ) {
			try {
				$loaded_products = wc_get_products(
					[
						'include' => $display_product_ids,
						'limit'   => count( $display_product_ids ),
						'status'  => 'publish',
						'return'  => 'objects',
					]
				);
				foreach ( is_array( $loaded_products ) ? $loaded_products : [] as $loaded_product ) {
					if ( $loaded_product instanceof WC_Product ) {
						$display_products[ $loaded_product->get_id() ] = $loaded_product;
					}
				}
			} catch ( Throwable $error ) {
				// Product labels, links, and availability remain available from the
				// public projection if optional display-price objects cannot be read.
			}
		}

		$first_image = '';
		$image_width = 0;
		$image_height = 0;
		foreach ( $pages as $page ) {
			$page_url = is_string( $page['url'] ?? null ) ? trim( $page['url'] ) : '';
			$parsed   = wp_parse_url( $page_url );
			$home_host = strtolower( (string) wp_parse_url( home_url( '/' ), PHP_URL_HOST ) );
			if (
				'' === $first_image
				&& is_array( $parsed )
				&& 'https' === strtolower( (string) ( $parsed['scheme'] ?? '' ) )
				&& strtolower( (string) ( $parsed['host'] ?? '' ) ) === $home_host
			) {
				$first_image = esc_url( $page_url );
				$image_width = max( 1, min( 10000, absint( $page['width'] ?? 0 ) ) );
				$image_height = max( 1, min( 10000, absint( $page['height'] ?? 0 ) ) );
			}
		}
		if ( '' !== $first_image ) {
			$content .= '<figure><img src="' . $first_image . '" alt="' . esc_attr( $brand_name . ' ' . $tool_name . ' parts schematic diagram' ) . '" width="' . $image_width . '" height="' . $image_height . '" loading="eager" fetchpriority="high" decoding="async" />';
			if ( ! empty( $pages[0]['label'] ) ) {
				$content .= '<figcaption>' . esc_html( (string) $pages[0]['label'] ) . '</figcaption>';
			}
			$content .= '</figure>';
		}

		$content .= '<section aria-labelledby="dtb-schematic-parts-heading"><h2 id="dtb-schematic-parts-heading">Schematic parts and callouts</h2>';
		$content .= '<p>Only parts with a verified catalog match link to a product. Other callouts remain unlinked until their catalog records are confirmed.</p>';
		$rows_html = '';
		$rendered_rows = 0;
		$unlinked_rows = 0;
		foreach ( $pages as $page ) {
			$refs = array_values( array_filter( (array) ( $page['part_refs'] ?? [] ), 'is_string' ) );
			foreach ( $refs as $reference ) {
				if ( ++$rendered_rows > 500 ) {
					break 2;
				}
				$part_key = sanitize_key( $reference );
				$part     = $parts_by_ref[ $part_key ] ?? [];
				$product_projection = is_array( $part['product'] ?? null ) ? $part['product'] : [];
				$product_id         = absint( $product_projection['id'] ?? 0 );
				$product_name       = trim( (string) ( $product_projection['name'] ?? $part['title'] ?? $part['name'] ?? '' ) );
				$product_sku        = trim( (string) ( $product_projection['sku'] ?? $part['sku'] ?? $part['mpn'] ?? '' ) );
				$product_url        = esc_url_raw( (string) ( $part['product_url'] ?? '' ) );
				$product            = $display_products[ $product_id ] ?? null;

				$linked = '' !== $product_name && '' !== $product_url;
				$part_label = $linked ? $product_name : '';
				if ( '' === $part_label ) {
					$part_label = is_string( $part['name'] ?? null ) && '' !== trim( $part['name'] ) ? trim( $part['name'] ) : 'Catalog match not verified';
				}
				$rows_html .= '<tr><th scope="row">' . esc_html( $reference ) . '</th><td>';
				$rows_html .= $linked ? '<a href="' . esc_url( $product_url ) . '">' . esc_html( $part_label ) . '</a>' : esc_html( $part_label );
				$rows_html .= '</td><td>' . ( $linked && '' !== $product_sku ? esc_html( $product_sku ) : '—' ) . '</td>';
				$price_html = '';
				if ( $linked && $product_id > 0 && ! array_key_exists( $product_id, $display_products ) && function_exists( 'wc_get_product' ) ) {
					$display_products[ $product_id ] = wc_get_product( $product_id );
					$product = $display_products[ $product_id ];
				}
				if ( $linked && $product instanceof WC_Product && '' !== (string) $product->get_price() && function_exists( 'wc_get_price_to_display' ) && function_exists( 'wc_price' ) ) {
					$price_html = wc_price( wc_get_price_to_display( $product ) );
				}
				$rows_html .= '<td>' . ( '' !== $price_html ? wp_kses_post( $price_html ) : '—' ) . '</td>';
				$stock_status = $linked ? sanitize_key( (string) ( $product_projection['stock_status'] ?? '' ) ) : '';
				$availability = [ 'instock' => 'In stock', 'outofstock' => 'Out of stock', 'onbackorder' => 'Available on backorder' ];
				$availability_label = isset( $availability[ $stock_status ] )
					? $availability[ $stock_status ]
					: ( $linked ? 'Check product page for availability' : 'No verified catalog link' );
				$rows_html .= '<td>' . esc_html( $availability_label ) . '</td></tr>';
				if ( ! $linked ) {
					++$unlinked_rows;
				}
			}
		}
		if ( 0 === $rendered_rows ) {
			$content .= '<p>No verified part callouts are linked to this schematic yet. You can still review the diagram or <a href="' . esc_url( home_url( '/parts' ) ) . '">browse replacement parts</a>.</p>';
		} else {
			$content .= '<table><thead><tr><th scope="col">Callout</th><th scope="col">Part</th><th scope="col">SKU</th><th scope="col">Price</th><th scope="col">Availability</th></tr></thead><tbody>' . $rows_html . '</tbody></table>';
		}
		if ( $unlinked_rows > 0 ) {
			$content .= '<p>' . esc_html( number_format_i18n( $unlinked_rows ) ) . ' callouts do not currently have a verified public product link.</p>';
		}
		$content .= '</section><p><a href="' . esc_url( home_url( $brand_hub ) ) . '">Back to ' . esc_html( $brand_name ) . ' parts</a></p></main>';

		$has_query_page_state = 1 < $page_number && ( ! self::schematic_sheet_routes_enabled() || count( $public_pages ) < 2 ) && !( 'tape-tech' === $brand_id && '07tt' === $tool_slug );
		self::render_route_document( $title, $description, $canonical, $content, $method, $has_query_page_state, $first_image );
	}

	/** Render a crawlable brand hub with tool groups and direct tool-parts links. */
	private static function render_parts_hub( string $brand_id, string $category_slug, string $method, string $path = '' ): void {
		if ( ! self::schematic_detail_routes_enabled() ) {
			self::not_found();
		}
		if ( '' !== $category_slug && str_contains( $path, '/categories/' ) ) {
			$target = '/parts/' . rawurlencode( self::parts_brand_slug( $brand_id ) ) . '/' . rawurlencode( $category_slug );
			nocache_headers();
			wp_safe_redirect( home_url( $target ), 301, 'Drywall Toolbox' );
			exit;
		}
		$request  = new WP_REST_Request( 'GET', '/dtb/v1/schematics' );
		$response = rest_do_request( $request );
		if ( is_wp_error( $response ) || ! $response instanceof WP_REST_Response || 200 !== $response->get_status() ) {
			self::unavailable();
		}
		$data = $response->get_data();
		$items = is_array( $data ) ? (array) ( $data['items'] ?? [] ) : [];
		$brand_name = '';
		$groups = [];
		foreach ( $items as $item ) {
			if ( ! is_array( $item ) || self::canonical_schematic_brand_id( (string) ( $item['brand']['id'] ?? '' ) ) !== $brand_id ) {
				continue;
			}
			$brand_name = trim( (string) ( $item['brand']['name'] ?? $brand_name ) );
			$category = is_array( $item['category'] ?? null ) ? $item['category'] : [];
			$category_id = sanitize_title( (string) ( $category['id'] ?? 'tools' ) );
			if ( '' !== $category_slug && $category_slug !== $category_id ) {
				continue;
			}
			$category_name = sanitize_text_field( (string) ( $category['name'] ?? 'Tools' ) );
			$groups[ $category_id ]['name'] = $category_name;
			$groups[ $category_id ]['items'][] = $item;
		}
		if ( '' === $brand_name || empty( $groups ) ) {
			self::not_found();
		}
		$brand_path = '/parts/' . self::parts_brand_slug( $brand_id );
		$canonical = home_url( $brand_path );
		$title = '' !== $category_slug ? $brand_name . ' ' . reset( $groups )['name'] . ' Parts Diagrams | Drywall Toolbox' : $brand_name . ' Replacement Parts & Schematics | Drywall Toolbox';
		$description = 'Find ' . $brand_name . ' replacement parts by tool group. Open a schematic to identify callouts and verify the model before ordering.';
		$content = '<main class="dtb-home-static-fallback dtb-route-static-content dtb-parts-brand-hub"><nav aria-label="Breadcrumb"><ol><li><a href="' . esc_url( home_url( '/' ) ) . '">Home</a></li><li><a href="' . esc_url( home_url( '/parts' ) ) . '">Replacement Parts</a></li><li aria-current="page">' . esc_html( $brand_name ) . '</li></ol></nav><h1>' . esc_html( $brand_name . ( '' !== $category_slug ? ' ' . reset( $groups )['name'] : ' Parts' ) ) . '</h1><p>' . esc_html( $description ) . '</p>';
		if ( '' === $category_slug && count( $groups ) > 1 ) {
			$content .= '<nav aria-label="' . esc_attr( $brand_name ) . ' tool groups"><ul>';
			foreach ( $groups as $id => $group ) {
				$content .= '<li><a href="' . esc_url( home_url( $brand_path . '/' . rawurlencode( $id ) ) ) . '">' . esc_html( $group['name'] ) . '</a></li>';
			}
			$content .= '</ul></nav>';
		}
		foreach ( $groups as $group ) {
			$content .= '<section><h2>' . esc_html( $group['name'] ) . '</h2><ul>';
			foreach ( (array) $group['items'] as $item ) {
				$id = sanitize_key( (string) ( $item['id'] ?? '' ) );
				$parts = self::schematic_route_parts( $brand_id, $id );
				if ( null === $parts ) {
					continue;
				}
				$name = sanitize_text_field( (string) ( $item['title'] ?? $parts['tool'] ) );
				if ( 'tape-tech' === $brand_id && 'tapetech-07tt' === $id ) {
					foreach ( [ 1 => 'TapeTech Taper Body Parts', 2 => 'TapeTech Taper Head Parts' ] as $page => $label ) {
						$content .= '<li><a href="' . esc_url( home_url( self::tool_parts_path( $brand_id, $parts['tool'], $page ) ) ) . '">' . esc_html( $label ) . '</a></li>';
					}
				} else {
					$public_pages = array_values( array_filter( (array) ( $item['pages'] ?? [] ), 'is_array' ) );
					if ( count( $public_pages ) > 1 && self::schematic_sheet_routes_enabled() ) {
						foreach ( $public_pages as $public_page ) {
							$page_number = absint( $public_page['page_number'] ?? 0 );
							$path = self::tool_parts_path( $brand_id, $parts['tool'], $page_number, $public_pages );
							$page_label = sanitize_text_field( (string) ( $public_page['label'] ?? '' ) );
							if ( '' === $page_label ) {
								$page_label = 'Page ' . $page_number;
							}
							if ( '' !== $path ) {
								$link_name = preg_replace( '/\s+\((?:80|81)XXTT\)$/i', '', $name );
								$content .= '<li><a href="' . esc_url( home_url( $path ) ) . '">' . esc_html( trim( $link_name . ' ' . $page_label ) ) . '</a></li>';
							}
						}
					} else {
						$content .= '<li><a href="' . esc_url( home_url( self::tool_parts_path( $brand_id, $parts['tool'], 1 ) ) ) . '">' . esc_html( $name ) . ' Parts</a></li>';
					}
				}
			}
			$content .= '</ul></section>';
		}
		$content .= '</main>';
		self::render_route_document( $title, $description, $canonical, $content, $method, '' !== $category_slug );
	}

	private static function schematic_seo_title( string $brand, string $tool, ?array $variant ): string {
		$sku   = trim( (string) ( $variant['sku'] ?? '' ) );
		$label = trim( (string) ( $variant['label'] ?? '' ) );
		$tool  = trim( $tool );
		if ( '' !== $brand && 0 === strncasecmp( $tool, $brand . ' ', strlen( $brand ) + 1 ) ) {
			$tool = trim( substr( $tool, strlen( $brand ) ) );
		}
		if ( '' !== $sku ) {
			$tool = (string) preg_replace( '/\s*\([a-z0-9-]*x{2,}[a-z0-9-]*\)/i', '', $tool );
			$tool = (string) preg_replace( '/(?<![a-z0-9])\(?'. preg_quote( $sku, '/' ) . '\)?(?![a-z0-9])/i', '', $tool );
		}
		$tool = (string) preg_replace( '/\b(Box Handle) Assemblies(?=\s*(?:\(|$))/i', '$1', trim( $tool ) );
		$tool = (string) preg_replace( '/\s+Parts (?:Schematic )?Diagram(?:\s*&\s*Schematic)?$/i', '', $tool );
		$identity = '' !== $sku ? $sku : $label;
		$parts = array_filter( [ trim( $brand ), $identity, trim( $tool ), 'Parts Diagram' ], static fn( $part ) => '' !== $part );
		return implode( ' ', $parts );
	}

	private static function not_found(): void {
		status_header( 404 );
		header( 'X-Robots-Tag: noindex, follow' );
		header( 'Cache-Control: public, max-age=60' );
		exit;
	}

	/** @return array{taxonomy:string,slug:string,parts?:bool,parts_category?:string,brand_slug?:string}|null */
	private static function taxonomy_route( string $path ): ?array {
		if ( preg_match( '~^/products/brands/([^/]+)/(?:categories/)?([a-z0-9_-]+)$~D', $path, $matches ) && class_exists( 'DTB_SitemapUrlRepository' ) ) {
			$brand_taxonomy = DTB_SitemapUrlRepository::brand_taxonomy();
			return '' !== $brand_taxonomy ? [ 'taxonomy' => 'product_cat', 'slug' => $matches[2], 'brand_slug' => sanitize_title( $matches[1] ) ] : null;
		}
		if ( preg_match( '~^/category/([^/]+)$~uD', $path, $matches ) ) {
			return [ 'taxonomy' => 'product_cat', 'slug' => $matches[1] ];
		}
		if ( preg_match( '~^/products/brands/([^/]+)$~uD', $path, $matches ) && class_exists( 'DTB_SitemapUrlRepository' ) ) {
			$taxonomy = DTB_SitemapUrlRepository::brand_taxonomy();
			return '' !== $taxonomy ? [ 'taxonomy' => $taxonomy, 'slug' => $matches[1] ] : null;
		}
		if ( preg_match( '~^/parts/brands/([^/]+)/categories/([a-z0-9_-]+)$~D', $path, $matches ) && class_exists( 'DTB_SitemapUrlRepository' ) ) {
			$taxonomy = DTB_SitemapUrlRepository::brand_taxonomy();
			return '' !== $taxonomy ? [ 'taxonomy' => $taxonomy, 'slug' => $matches[1], 'parts' => true, 'parts_category' => $matches[2] ] : null;
		}
		if ( preg_match( '~^/parts/brands/([^/]+)$~uD', $path, $matches ) && class_exists( 'DTB_SitemapUrlRepository' ) ) {
			$taxonomy = DTB_SitemapUrlRepository::brand_taxonomy();
			return '' !== $taxonomy ? [ 'taxonomy' => $taxonomy, 'slug' => $matches[1], 'parts' => true ] : null;
		}
		return null;
	}

	private static function render_taxonomy( string $taxonomy, string $slug, string $path, string $method, bool $parts = false, string $parts_category = '', string $brand_slug = '' ): void {
		if ( ! taxonomy_exists( $taxonomy ) ) {
			self::unavailable( 'taxonomy_missing' );
		}
		$brand_taxonomy = class_exists( 'DTB_SitemapUrlRepository' ) ? DTB_SitemapUrlRepository::brand_taxonomy() : '';
		// Prefer the actual term slug used by sitemap and navigation links.
		// Canonical brand aliases can still resolve to the label-derived term.
		$term = get_term_by( 'slug', $slug, $taxonomy );
		if ( false === $term && '' !== $brand_taxonomy && $brand_taxonomy === $taxonomy && class_exists( 'DTB_BrandNormalizer' ) ) {
			$label = DTB_BrandNormalizer::label_from_slug( $slug );
			if ( '' !== $label ) {
				$term = get_term_by( 'slug', sanitize_title( $label ), $taxonomy );
			}
		}
		if ( is_wp_error( $term ) ) {
			self::unavailable( 'term_lookup_error' );
		}
		global $wpdb;
		if ( false === $term && '' !== (string) $wpdb->last_error ) {
			self::unavailable( 'term_lookup_database_error' );
		}
		if ( ! $term instanceof WP_Term ) {
			status_header( 404 );
			header( 'Cache-Control: public, max-age=60' );
			exit;
		}

		$brand_term = null;
		if ( '' !== $brand_slug ) {
			$brand_term = class_exists( 'DTB_BrandNormalizer' ) ? DTB_BrandNormalizer::resolve_term( $brand_slug ) : false;
			if ( ! $brand_term instanceof WP_Term || $brand_term->taxonomy !== $brand_taxonomy ) {
				status_header( 404 );
				header( 'Cache-Control: public, max-age=60' );
				exit;
			}
			$canonical_brand_category_path = '/products/brands/' . rawurlencode( $brand_term->slug ) . '/' . rawurlencode( $term->slug );
			if ( $brand_slug !== $brand_term->slug || $slug !== $term->slug || $path !== $canonical_brand_category_path ) {
				nocache_headers();
				wp_safe_redirect( home_url( $canonical_brand_category_path ), 301, 'Drywall Toolbox' );
				exit;
			}
		}

		$is_product_cat    = 'product_cat' === $taxonomy;
		$is_product_brand  = '' !== $brand_taxonomy && $brand_taxonomy === $taxonomy;
		if ( $is_product_brand && ! $parts && $slug !== $term->slug ) {
			$query  = wp_parse_url( (string) ( $_SERVER['REQUEST_URI'] ?? '' ), PHP_URL_QUERY );
			$target = home_url( '/products/brands/' . rawurlencode( $term->slug ) );
			if ( is_string( $query ) && '' !== $query ) {
				$target .= '?' . $query;
			}
			nocache_headers();
			wp_safe_redirect( $target, 301, 'Drywall Toolbox canonical brand route' );
			exit;
		}
		$is_product_brand_category = $is_product_cat && $brand_term instanceof WP_Term && ! $parts;
		$indexable_parts_brand = $parts && $is_product_brand && 1 === preg_match( '~^/parts/brands/[a-z0-9-]+$~D', $path );
		$pagination        = self::taxonomy_pagination_policy( $_GET, $parts, $is_product_cat, self::has_noncanonical_catalog_query( $path ), $indexable_parts_brand ); // phpcs:ignore WordPress.Security.NonceVerification.Recommended -- public catalog pagination.
		$page              = $pagination['page'];
		$products          = [];
		$max_pages         = 1;
		if ( $is_product_cat || $is_product_brand ) {
			$product_page = self::taxonomy_products( $taxonomy, $term, $is_product_cat, $page, $parts, $parts_category, $brand_term instanceof WP_Term ? $brand_term : null );
			$products     = $product_page['products'];
			$max_pages    = $product_page['max_pages'];
			if ( empty( $products ) && ( $parts || $is_product_brand_category || 0 === (int) $term->count ) ) {
				status_header( 404 );
				header( 'Cache-Control: public, max-age=60' );
				exit;
			}
			if ( $page > $max_pages ) {
				status_header( 404 );
				header( 'Cache-Control: public, max-age=60' );
				exit;
			}
		} elseif ( 0 === (int) $term->count ) {
			status_header( 404 );
			header( 'Cache-Control: public, max-age=60' );
			exit;
		}

		$brand_category_labels = [];
		$brand_category_links  = '';
		if ( $is_product_brand && ! $parts ) {
			$brand_category_links = self::brand_category_links( $term, $path, $brand_category_labels );
		}

		$description = self::plain_text( (string) $term->description );
		if ( $parts ) {
			$description = 'Browse replacement parts for ' . $term->name . ' drywall tools.' . ( '' !== $description ? ' ' . $description : ' Confirm the exact model and part number before ordering.' );
		} elseif ( $is_product_brand_category ) {
			$description = 'Browse ' . $brand_term->name . ' ' . $term->name . ' products from Drywall Toolbox.' . ( '' !== $description ? ' ' . $description : '' );
		} elseif ( $is_product_brand ) {
			$description = self::brand_category_description( $term->name, $brand_category_labels );
		} elseif ( '' === $description ) {
			$description = 'Browse ' . $term->name . ' products from Drywall Toolbox.';
		}
		$title     = $parts ? $term->name . ' Replacement Parts | Drywall Toolbox' : $term->name . ' | Drywall Toolbox';
		if ( $is_product_brand_category ) {
			$title = 'Shop ' . $brand_term->name . ' ' . $term->name . ' | Drywall Toolbox';
		}
		if ( $is_product_brand && ! $parts ) {
			// Keep first-response metadata aligned with the brand categories React renders.
			$title       = 'Shop ' . $term->name . ' by Category | Drywall Toolbox';
		}
		$page_description_suffix = '';
		$description_limit      = 160;
		if ( $page > 1 && ! $pagination['noindex'] ) {
			$page_description_suffix = ' View page ' . $page . ' for more products.';
			$suffix_length           = function_exists( 'mb_strlen' ) ? mb_strlen( $page_description_suffix ) : strlen( $page_description_suffix );
			$description_limit       = max( 1, 170 - $suffix_length );
		}
		$description = self::truncate( $description, $description_limit );
		if ( '' !== $page_description_suffix ) {
			$description = rtrim( $description, " \t\n\r\0\x0B." ) . $page_description_suffix;
		}
		$canonical = home_url( $path );
		$heading   = $parts ? $term->name . ' Replacement Parts' . ( '' !== $parts_category ? ' — ' . ucwords( str_replace( [ '-', '_' ], ' ', $parts_category ) ) : '' ) : ( $is_product_brand_category ? $brand_term->name . ' ' . $term->name : ( $is_product_brand ? 'Shop ' . $term->name . ' by category' : $term->name ) );
		$browse_url = $is_product_brand_category ? '/products/brands/' . rawurlencode( $brand_term->slug ) : ( $is_product_brand && ! $parts ? $path . '#dtb-brand-products' : ( $parts ? '/parts' : '/products' ) );
		$browse_label = $parts ? 'Browse all replacement parts' : 'Browse all products';
		$content   = '<main class="dtb-home-static-fallback dtb-route-static-content">';
		if ( $parts ) {
			$content .= '<nav aria-label="Breadcrumb"><ol><li><a href="' . esc_url( home_url( '/' ) ) . '">Home</a></li><li><a href="' . esc_url( home_url( '/parts' ) ) . '">Replacement Parts</a></li><li aria-current="page">' . esc_html( $term->name . ' Replacement Parts' ) . '</li></ol></nav>';
		} elseif ( $is_product_brand_category ) {
			$content .= '<nav aria-label="Breadcrumb"><ol><li><a href="' . esc_url( home_url( '/' ) ) . '">Home</a></li><li><a href="' . esc_url( home_url( '/products/brands' ) ) . '">Brands</a></li><li><a href="' . esc_url( home_url( '/products/brands/' . rawurlencode( $brand_term->slug ) ) ) . '">' . esc_html( $brand_term->name ) . '</a></li><li aria-current="page">' . esc_html( $term->name ) . '</li></ol></nav>';
		} elseif ( $is_product_cat ) {
			$content .= '<nav aria-label="Breadcrumb"><ol><li><a href="' . esc_url( home_url( '/' ) ) . '">Home</a></li><li><a href="' . esc_url( home_url( '/products' ) ) . '">Products</a></li>';
			$category_ancestors = array_reverse( get_ancestors( (int) $term->term_id, 'product_cat' ) );
			foreach ( $category_ancestors as $ancestor_id ) {
				$ancestor = get_term( (int) $ancestor_id, 'product_cat' );
				if ( $ancestor instanceof WP_Term && ! is_wp_error( $ancestor ) ) {
					$content .= '<li><a href="' . esc_url( home_url( '/category/' . rawurlencode( $ancestor->slug ) ) ) . '">' . esc_html( $ancestor->name ) . '</a></li>';
				}
			}
			$content .= '<li aria-current="page">' . esc_html( $term->name ) . '</li></ol></nav>';
		}
		$content .= '<h1>' . esc_html( $heading ) . '</h1><p>' . esc_html( $description ) . '</p><p><a href="' . esc_url( home_url( $browse_url ) ) . '">' . esc_html( $browse_label ) . '</a></p>';
		if ( $is_product_cat || $is_product_brand ) {
			$content .= '<p>Need service for your equipment? <a href="' . esc_url( home_url( '/repairs' ) ) . '">Explore tool repair services</a></p>';
		}
		if ( $is_product_brand && ! $parts ) {
			$parts_brand_path = self::parts_brand_landing_path( (string) $term->name, (string) $term->slug );
			$parts_href = '' !== $parts_brand_path ? $parts_brand_path : '/parts';
			$parts_label = '' !== $parts_brand_path
				? 'Browse ' . $term->name . ' replacement parts and schematics'
				: 'Find replacement parts by brand or tool';
			$content .= '<p>Looking for a replacement part? <a href="' . esc_url( home_url( $parts_href ) ) . '">' . esc_html( $parts_label ) . '</a></p>';
		}
		if ( $is_product_brand && ! $parts ) {
			if ( '' !== $brand_category_links ) {
				$content .= $brand_category_links;
			}
		}
		if ( ( $is_product_cat || $is_product_brand ) && ! empty( $products ) ) {
			$section_heading = $parts ? 'Replacement parts from ' . $term->name : ( $is_product_brand_category ? $brand_term->name . ' products in ' . $term->name : ( $is_product_cat ? 'Products in ' . $term->name : 'Products from ' . $term->name ) );
			$section_id     = $parts ? ' id="dtb-parts-brand-products"' : ( $is_product_brand ? ' id="dtb-brand-products"' : '' );
			$content        .= '<section' . $section_id . ' aria-labelledby="dtb-taxonomy-products-heading"><h2 id="dtb-taxonomy-products-heading">' . esc_html( $section_heading ) . '</h2><ul>';
			foreach ( $products as $product ) {
				$product_slug = trim( (string) $product->get_slug() );
				$product_name = trim( (string) $product->get_name() );
				if ( '' === $product_slug || '' === $product_name ) {
					continue;
				}

				$content .= '<li><a href="' . esc_url( home_url( '/products/' . rawurlencode( $product_slug ) ) ) . '">' . esc_html( $product_name ) . '</a>';
				if ( $parts && '' !== trim( (string) $product->get_sku() ) ) {
					$content .= '<p>Part number: ' . esc_html( (string) $product->get_sku() ) . '</p>';
				}
				$product_summary = self::plain_text( (string) $product->get_short_description() );
				if ( '' !== $product_summary ) {
					$content .= '<p>' . esc_html( self::truncate( $product_summary, 180 ) ) . '</p>';
				}
				$content .= '</li>';
			}
			$content .= '</ul></section>';
			if ( $max_pages > 1 ) {
				$content .= self::render_product_pagination( $path, $page, $max_pages );
			}
		}
		$content .= '</main>';
		$noindex = $pagination['noindex'];
		$paginated = $page > 1 && ! $noindex;
		if ( $paginated ) {
			$canonical = add_query_arg( 'page', $page, $canonical );
			$title = $term->name . ' - Page ' . $page . ' | Drywall Toolbox';
		}
		$schema = $noindex || $paginated ? null : self::build_taxonomy_schema( $taxonomy, $term, $path, $products, $description, $is_product_cat, $is_product_brand, $parts, $brand_term instanceof WP_Term ? $brand_term : null );
		self::render_route_document( $title, $description, $canonical, $content, $method, $noindex, '', $schema );
	}

	/** Resolve this catalog brand to its authoritative public parts landing route. */
	private static function parts_brand_landing_path( string $brand_name, string $brand_slug = '' ): string {
		if ( ! class_exists( 'DTB_BrandNormalizer' ) ) {
			return '';
		}

		$brand_key = sanitize_key( (string) ( DTB_BrandNormalizer::normalize( $brand_name )['key'] ?? '' ) );
		$brand_slug = sanitize_title( $brand_slug );
		if ( '' === $brand_key ) {
			return '';
		}

		if ( class_exists( 'DTB_SitemapUrlRepository' ) ) {
			foreach ( DTB_SitemapUrlRepository::parts_brand_urls( 1 ) as $parts_brand ) {
				$label = is_string( $parts_brand['label'] ?? null ) ? $parts_brand['label'] : '';
				$path = wp_parse_url( (string) ( $parts_brand['loc'] ?? '' ), PHP_URL_PATH );
				if ( ! is_string( $path ) || ! preg_match( '~^/parts/(?:([a-z0-9-]+-parts)|brands/([a-z0-9-]+))$~D', $path, $matches ) ) {
					continue;
				}
				$route_brand_slug = '' !== ( $matches[1] ?? '' )
					? (string) preg_replace( '/-parts$/', '', $matches[1] )
					: (string) ( $matches[2] ?? '' );
				$label_matches = '' !== $label && $brand_key === sanitize_key( (string) ( DTB_BrandNormalizer::normalize( $label )['key'] ?? '' ) );
				$slug_matches = '' !== $brand_slug && $brand_slug === $route_brand_slug;
				if ( $label_matches || $slug_matches ) {
					return $path;
				}
			}
		}

		// Keep product pages linked to known schematic brand hubs even if a
		// transient sitemap inventory is incomplete during its refresh window.
		$schematic_brand_ids = [
			'tapetech'               => 'tape-tech',
			'tapetech-tools'         => 'tape-tech',
			'columbia-taping-tools'  => 'columbia',
			'columbia-tools'         => 'columbia',
			'platinum'               => 'platinum',
			'platinum-drywall-tools' => 'platinum',
			'dura-stilts'            => 'dura-stilts',
			'level5'                 => 'level5',
		];
		$schematic_brand_id = $schematic_brand_ids[ $brand_key ] ?? $schematic_brand_ids[ $brand_slug ] ?? '';
		if ( '' !== $schematic_brand_id ) {
			$parts_slug = self::parts_brand_slug( $schematic_brand_id );
			if ( '' !== $parts_slug ) {
				return '/parts/' . rawurlencode( $parts_slug );
			}
		}

		return '';
	}

	/** Render canonical categories with visible products for this brand. */
	private static function brand_category_links( WP_Term $brand, string $path, array &$category_labels ): string {
		$category_labels = [];
		$brand_slug = sanitize_title( (string) basename( untrailingslashit( $path ) ) );
		if ( '' === $brand_slug && class_exists( 'DTB_BrandNormalizer' ) ) {
			$normalized = DTB_BrandNormalizer::normalize( (string) $brand->name );
			$brand_slug = sanitize_title( (string) ( $normalized['slug'] ?? '' ) );
		}
		if ( '' === $brand_slug ) {
			return '';
		}
		$registry_path = dirname( __DIR__, 2 ) . '/dtb-catalog-platform/Resources/catalog-taxonomy.json';
		$registry_raw  = is_readable( $registry_path ) ? file_get_contents( $registry_path ) : false;
		$registry      = is_string( $registry_raw ) ? json_decode( $registry_raw, true ) : null;
		if ( ! is_array( $registry ) || ! is_array( $registry['root_taxa'] ?? null ) || ! is_array( $registry['taxa'] ?? null ) ) {
			return '';
		}
		$root_keys = array_fill_keys( array_map( 'sanitize_key', $registry['root_taxa'] ), true );
		$root_groups = array_values( array_filter(
			$registry['taxa'],
			static fn( $taxon ): bool => is_array( $taxon )
				&& isset( $root_keys[ sanitize_key( (string) ( $taxon['key'] ?? '' ) ) ] )
				&& empty( $taxon['parent_key'] )
				&& 'replacement_parts' !== sanitize_key( (string) ( $taxon['key'] ?? '' ) )
		) );
		usort( $root_groups, static fn( array $left, array $right ): int => (int) ( $left['sort'] ?? PHP_INT_MAX ) <=> (int) ( $right['sort'] ?? PHP_INT_MAX ) );

		$all_products_url = home_url( '/products/brands/' . rawurlencode( (string) $brand->slug ) . '#dtb-brand-products' );
		$links = [ '<li><a href="' . esc_url( $all_products_url ) . '">All Products</a></li>' ];
		$hidden_visibility = get_term_by( 'slug', 'exclude-from-catalog', 'product_visibility' );
		foreach ( $root_groups as $group ) {
			$category_slug = sanitize_title( (string) ( $group['slug'] ?? '' ) );
			$label         = sanitize_text_field( (string) ( $group['label'] ?? '' ) );
			if ( '' === $category_slug || '' === $label ) {
				continue;
			}
			$category_term = get_term_by( 'slug', $category_slug, 'product_cat' );
			if ( ! $category_term instanceof WP_Term || is_wp_error( $category_term ) ) {
				continue;
			}

			$tax_query = [
				'relation' => 'AND',
				[
					'taxonomy'         => (string) $brand->taxonomy,
					'field'            => 'term_id',
					'terms'            => [ (int) $brand->term_id ],
					'include_children' => false,
				],
				[
					'taxonomy'         => 'product_cat',
					'field'            => 'term_id',
					'terms'            => [ (int) $category_term->term_id ],
					'include_children' => true,
				],
			];
			if ( $hidden_visibility instanceof WP_Term ) {
				$tax_query[] = [
					'taxonomy' => 'product_visibility',
					'field'    => 'term_id',
					'terms'    => [ (int) $hidden_visibility->term_id ],
					'operator' => 'NOT IN',
				];
			}
			$matching_ids = get_posts( [
				'post_type'           => 'product',
				'post_status'         => 'publish',
				'posts_per_page'      => 1,
				'fields'              => 'ids',
				'no_found_rows'       => true,
				'ignore_sticky_posts' => true,
				'tax_query'           => $tax_query,
			] );
			if ( ! is_array( $matching_ids ) || [] === $matching_ids ) {
				continue;
			}

			$category_labels[] = $label;
			$url     = home_url( '/products/brands/' . rawurlencode( (string) $brand->slug ) . '/' . rawurlencode( (string) $category_term->slug ) );
			$links[] = '<li><a href="' . esc_url( $url ) . '">' . esc_html( $label ) . '</a></li>';
		}

		return '<nav aria-label="' . esc_attr( $brand->name . ' product categories' ) . '"><ul>' . implode( '', $links ) . '</ul></nav>';
	}

	/** Build brand-specific metadata from the same visible category links. */
	private static function brand_category_description( string $brand_name, array $category_labels ): string {
		$category_labels = array_slice( array_values( array_unique( array_filter( array_map( 'sanitize_text_field', $category_labels ) ) ) ), 0, 2 );
		if ( empty( $category_labels ) ) {
			return 'Shop ' . $brand_name . ' drywall tools by category. Compare models and details, then find tool-model replacement parts at Drywall Toolbox online.';
		}

		return 'Shop ' . $brand_name . ' ' . implode( ' and ', $category_labels ) . '. Compare models and details, then find tool-model replacement parts at Drywall Toolbox online.';
	}

	/** Build CollectionPage, visible-item ListItem, and breadcrumb data from the rendered taxonomy page. */
	private static function build_taxonomy_schema( string $taxonomy, WP_Term $term, string $path, array $products, string $description, bool $is_product_cat, bool $is_product_brand, bool $parts = false, ?WP_Term $brand_term = null ): ?array {
		$items = [];
		foreach ( $products as $product ) {
			if ( ! $product instanceof WC_Product || 'publish' !== $product->get_status() ) {
				continue;
			}
			$slug = trim( (string) $product->get_slug() );
			$name = trim( (string) $product->get_name() );
			if ( '' === $slug || '' === $name || ! preg_match( '~^[a-z0-9-]+$~D', $slug ) ) {
				continue;
			}
			$items[] = [
				'@type'    => 'ListItem',
				'position' => count( $items ) + 1,
				'url'      => home_url( '/products/' . rawurlencode( $slug ) ),
				'name'     => $name,
			];
		}

		$collection_name = $parts ? $term->name . ' Replacement Parts' : ( $brand_term instanceof WP_Term ? $brand_term->name . ' ' . $term->name : (string) $term->name );
		$collection = [
			'@type'       => 'CollectionPage',
			'name'        => $collection_name,
			'description' => $description,
			'url'         => home_url( $path ),
			'mainEntity'  => [
				'@type'           => 'ItemList',
				'name'            => $collection_name,
				'itemListElement' => $items,
			],
		];

		$crumbs = [
			[ '@type' => 'ListItem', 'position' => 1, 'name' => 'Home', 'item' => home_url( '/' ) ],
		];
		if ( $brand_term instanceof WP_Term ) {
			$crumbs[] = [ '@type' => 'ListItem', 'position' => 2, 'name' => 'Brands', 'item' => home_url( '/products/brands' ) ];
			$crumbs[] = [ '@type' => 'ListItem', 'position' => 3, 'name' => (string) $brand_term->name, 'item' => home_url( '/products/brands/' . rawurlencode( $brand_term->slug ) ) ];
		} elseif ( $is_product_brand ) {
			$crumbs[] = [ '@type' => 'ListItem', 'position' => 2, 'name' => $parts ? 'Replacement Parts' : 'Brands', 'item' => home_url( $parts ? '/parts' : '/products/brands' ) ];
		} elseif ( $is_product_cat ) {
			$ancestor_ids = array_reverse( get_ancestors( (int) $term->term_id, $taxonomy, 'taxonomy' ) );
			foreach ( $ancestor_ids as $ancestor_id ) {
				$ancestor = get_term( absint( $ancestor_id ), $taxonomy );
				if ( $ancestor instanceof WP_Term ) {
					$crumbs[] = [
						'@type' => 'ListItem',
						'position' => count( $crumbs ) + 1,
						'name' => (string) $ancestor->name,
						'item' => home_url( '/category/' . rawurlencode( $ancestor->slug ) ),
					];
				}
			}
		}
		$crumbs[] = [ '@type' => 'ListItem', 'position' => count( $crumbs ) + 1, 'name' => $collection_name, 'item' => home_url( $path ) ];

		return [
			'@context' => 'https://schema.org',
			'@graph'   => [
				$collection,
				[ '@type' => 'BreadcrumbList', 'itemListElement' => $crumbs ],
			],
		];
	}

	/**
	 * Return a bounded list of visible products assigned to a category or brand.
	 *
	 * @param string  $taxonomy Taxonomy slug.
	 * @param WP_Term $term     Resolved taxonomy term.
	 * @param bool    $category Whether WooCommerce's category query should include descendants.
	 * @return array{products:array<int,WC_Product>,max_pages:int}
	 */
	private static function taxonomy_products( string $taxonomy, WP_Term $term, bool $category, int $page, bool $parts = false, string $parts_category = '', ?WP_Term $brand_term = null ): array {
		if ( ! function_exists( 'wc_get_products' ) ) {
			self::unavailable( 'woocommerce_product_query_unavailable' );
		}
		if ( ! class_exists( 'DTB_CatalogProductRepository' ) || ! class_exists( 'DTB_BrandNormalizer' ) ) {
			self::unavailable( 'parts_catalog_dependencies_missing' );
		}
		$brand      = DTB_BrandNormalizer::normalize( (string) $term->name );
		$brand_slug = sanitize_title( (string) ( $brand['slug'] ?? '' ) );
		if ( '' === $brand_slug ) {
			self::unavailable( 'parts_brand_normalization_failed' );
		}
		$filters = $parts ? [ 'brand' => $brand_slug, 'is_parts' => 1 ] : ( $category ? [ 'category' => $term->slug ] : [ 'brand_term' => $term->slug ] );
		if ( $category || $parts ) {
			$filters = array_merge( self::catalog_query_filters(), $filters );
		}
		if ( $brand_term instanceof WP_Term ) {
			$filters['brand_term'] = $brand_term->slug;
			unset( $filters['brand'] );
		}
		if ( $category && isset( $filters['brand'] ) ) {
			$requested_brand = explode( ',', (string) $filters['brand'] )[0];
			$brand_term = DTB_BrandNormalizer::resolve_term( sanitize_title( $requested_brand ) );
			if ( ! $brand_term ) {
				return [ 'products' => [], 'max_pages' => 1 ];
			}
			$filters['brand_term'] = $brand_term->slug;
			unset( $filters['brand'] );
		}
		if ( '' !== $parts_category ) {
			$filters['display_category'] = $parts_category;
		}
		$result = DTB_CatalogProductRepository::find_ids( array_merge(
			$filters,
			[
				'page' => $page, 'per_page' => $filters['per_page'] ?? 25, 'sort' => $filters['sort'] ?? 'popular', 'include_total' => true,
			]
		) );
		$ids = array_values( array_filter( array_map( 'absint', (array) ( $result['ids'] ?? [] ) ) ) );
		if ( empty( $ids ) ) {
			return [ 'products' => [], 'max_pages' => max( 1, absint( $result['totalPages'] ?? 1 ) ) ];
		}
		try {
			$queried_products = wc_get_products( [
				'include'    => $ids,
				'limit'      => count( $ids ),
				'status'     => 'publish',
				'return'     => 'objects',
			] );
		} catch ( Throwable $error ) {
			if ( class_exists( 'DTB_Logger' ) ) {
				DTB_Logger::warning( 'Parts brand page bulk product hydration failed; using bounded per-product recovery.', [
					'brand'     => $brand_slug,
					'exception' => get_class( $error ),
					'message'   => sanitize_text_field( $error->getMessage() ),
				] );
			}
			$queried_products = null;
		}
		if ( is_object( $queried_products ) && isset( $queried_products->products ) && is_array( $queried_products->products ) ) {
			$queried_products = $queried_products->products;
		}
		if ( ! is_array( $queried_products ) ) {
			if ( class_exists( 'DTB_Logger' ) ) {
				DTB_Logger::warning( 'Parts brand page bulk product hydration returned an unexpected value; using bounded per-product recovery.', [
					'brand'         => $brand_slug,
					'result_type'   => gettype( $queried_products ),
				] );
			}
			$queried_products = [];
			foreach ( $ids as $id ) {
				try {
					$product = wc_get_product( $id );
				} catch ( Throwable $product_error ) {
					if ( class_exists( 'DTB_Logger' ) ) {
						DTB_Logger::warning( 'Parts brand page product hydration failed.', [
							'brand'      => $brand_slug,
							'product_id' => $id,
							'exception'  => get_class( $product_error ),
							'message'    => sanitize_text_field( $product_error->getMessage() ),
						] );
					}
					continue;
				}
				if ( $product instanceof WC_Product && 'publish' === $product->get_status() ) {
					$queried_products[] = $product;
				}
			}
		}
		$by_id = [];
		foreach ( $queried_products as $product ) {
			if ( $product instanceof WC_Product ) {
				$by_id[ $product->get_id() ] = $product;
			}
		}
		$products = [];
		foreach ( $ids as $id ) {
			if ( isset( $by_id[ $id ] ) ) {
				$products[] = $by_id[ $id ];
			}
		}
		return [ 'products' => $products, 'max_pages' => max( 1, absint( $result['totalPages'] ?? 1 ) ) ];
	}

	/** @param array<string,mixed> $product WooCommerce REST-shaped product. */
	private static function render_product_relationship_links( array $product ): string {
		$links = [
			'/products'   => 'Browse all products',
			'/parts'      => 'Find replacement parts',
			'/repairs'    => 'Explore tool repair services',
		];
		foreach ( array_slice( is_array( $product['categories'] ?? null ) ? $product['categories'] : [], 0, 5 ) as $category ) {
			if ( ! is_array( $category ) || ! is_string( $category['slug'] ?? null ) || ! is_string( $category['name'] ?? null ) ) {
				continue;
			}
			$slug = sanitize_title( $category['slug'] );
			$name = html_entity_decode( $category['name'], ENT_QUOTES | ENT_HTML5, get_option( 'blog_charset' ) );
			if ( '' !== $slug && '' !== trim( $name ) ) {
				$links[ '/category/' . rawurlencode( $slug ) ] = 'Shop ' . $name;
			}
		}

		foreach ( array_slice( is_array( $product['brands'] ?? null ) ? $product['brands'] : [], 0, 3 ) as $brand ) {
			if ( ! is_array( $brand ) || ! is_string( $brand['slug'] ?? null ) || ! is_string( $brand['name'] ?? null ) ) {
				continue;
			}
			$slug = sanitize_title( $brand['slug'] );
			$name = html_entity_decode( $brand['name'], ENT_QUOTES | ENT_HTML5, get_option( 'blog_charset' ) );
			if ( '' !== $slug && '' !== trim( $name ) ) {
				$links[ '/products/brands/' . rawurlencode( $slug ) ] = 'Shop ' . $name . ' products';
				$parts_path = self::parts_brand_landing_path( $name, $slug );
				if ( '' === $parts_path ) {
					$known_parts_routes = [
						'tapetech'               => '/parts/tapetech-parts',
						'columbia-tools'         => '/parts/columbia-tools-parts',
						'platinum-drywall-tools' => '/parts/platinum-drywall-tools-parts',
						'dura-stilts'            => '/parts/dura-stilts-parts',
						'level5'                 => '/parts/level5-parts',
					];
					$parts_path = $known_parts_routes[ $slug ] ?? '';
				}
				if ( '' !== $parts_path ) {
					$links[ $parts_path ] = 'Browse ' . $name . ' replacement parts and schematics';
				}
			}
		}

		$html = '<nav aria-label="Related Drywall Toolbox pages"><ul>';
		foreach ( $links as $path => $label ) {
			$html .= '<li><a href="' . esc_url( home_url( $path ) ) . '">' . esc_html( $label ) . '</a></li>';
		}
		return $html . '</ul></nav>';
	}

	private static function render_route_document( string $title, string $description, string $canonical, string $content, string $method, bool $noindex = false, string $image_url = '', ?array $schema = null, string $og_type = 'website', string $image_alt = '' ): void {
		$title       = self::compact_seo_title( $title );
		$description = self::normalize_seo_description( $description );
		$document_root = dirname( ABSPATH );
		$shell_path    = $document_root . '/index.html';
		$shell_size    = is_file( $shell_path ) ? filesize( $shell_path ) : false;
		if ( false === $shell_size || $shell_size < 1 || $shell_size > self::MAX_SHELL_BYTES || ! is_readable( $shell_path ) ) {
			self::unavailable( 'route_shell_unavailable' );
		}
		$shell = file_get_contents( $shell_path );
		if ( ! is_string( $shell ) ) {
			self::unavailable( 'route_shell_read_failed' );
		}
		if ( ! self::has_route_markers( $shell ) ) {
			self::unavailable( 'route_shell_markers_invalid' );
		}
		$html = self::replace_seo_tag( $shell, 'title', $title, 'text' );
		$html = self::replace_seo_tag( $html, 'description', $description, 'content' );
		$html = self::replace_seo_tag( $html, 'robots', $noindex ? 'noindex, follow' : 'index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1', 'content' );
		$html = self::replace_seo_tag( $html, 'canonical', $canonical, 'href' );
		$html = self::replace_seo_tag( $html, 'og-type', $og_type, 'content' );
		$html = self::replace_seo_tag( $html, 'og-title', $title, 'content' );
		$html = self::replace_seo_tag( $html, 'og-description', $description, 'content' );
		$html = self::replace_seo_tag( $html, 'og-url', $canonical, 'content' );
		if ( '' !== $image_url ) {
			$html = self::replace_seo_tag( $html, 'og-image', $image_url, 'content' );
			$html = self::replace_seo_tag( $html, 'twitter-image', $image_url, 'content' );
			if ( '' !== $image_alt ) {
				$html = self::replace_seo_tag( $html, 'og-image-alt', $image_alt, 'content' );
				$html = self::replace_seo_tag( $html, 'twitter-image-alt', $image_alt, 'content' );
			}
		}
		$html = self::replace_seo_tag( $html, 'twitter-title', $title, 'content' );
		$html = self::replace_seo_tag( $html, 'twitter-description', $description, 'content' );
		$html = self::replace_route_content( $html, $content );
		if ( ! is_string( $html ) ) {
			self::unavailable( 'route_content_insertion_failed' );
		}
		$html = self::remove_homepage_hero_preloads( $html );
		if ( is_array( $schema ) ) {
			$json = wp_json_encode( $schema, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT );
			if ( is_string( $json ) ) {
				$script_id = 'article' === $og_type ? 'dtb-guide-structured-data' : 'dtb-taxonomy-structured-data';
				$script = '<script id="' . esc_attr( $script_id ) . '" type="application/ld+json">' . $json . '</script>';
				$result = preg_replace( '~</head>~i', $script . '</head>', $html, 1 );
				$html   = is_string( $result ) ? $result : $html;
			}
		}
		if ( $noindex ) {
			header( 'X-Robots-Tag: noindex, follow' );
		}
		self::send_response( $html, $method );
	}

	/** @return array{title:string,description:string,heading:string,intro:string,sections:array<int,array{heading:string,text:string}>,links:array<int,array{label:string,href:string}>}|null */
	private static function validated_route( array $route ): ?array {
		$strings = [ 'title', 'description', 'heading', 'intro' ];
		foreach ( $strings as $key ) {
			if ( ! isset( $route[ $key ] ) || ! is_string( $route[ $key ] ) || '' === trim( $route[ $key ] ) || strlen( $route[ $key ] ) > 1000 ) {
				return null;
			}
		}
		if ( ! isset( $route['sections'], $route['links'] ) || ! is_array( $route['sections'] ) || ! is_array( $route['links'] ) || count( $route['sections'] ) > 12 || count( $route['links'] ) > 24 ) {
			return null;
		}

		$sections = [];
		foreach ( $route['sections'] as $section ) {
			if ( ! is_array( $section ) || ! is_string( $section['heading'] ?? null ) || ! is_string( $section['text'] ?? null ) || '' === trim( $section['heading'] ) || '' === trim( $section['text'] ) || strlen( $section['heading'] ) > 200 || strlen( $section['text'] ) > 2000 ) {
				return null;
			}
			$sections[] = [ 'heading' => $section['heading'], 'text' => $section['text'] ];
		}

		$links = [];
		foreach ( $route['links'] as $link ) {
			$href = is_array( $link ) ? ( $link['href'] ?? null ) : null;
			if ( ! is_array( $link ) || ! is_string( $link['label'] ?? null ) || ! is_string( $href ) || ! preg_match( '~^/(?!/)[a-zA-Z0-9/_-]*(?:\?[a-zA-Z0-9_.%=-]+(?:&[a-zA-Z0-9_.%=-]+)*)?$~D', $href ) || str_contains( $href, '..' ) || str_contains( $href, '#' ) || str_contains( $href, '\\' ) ) {
				return null;
			}
			$links[] = [ 'label' => $link['label'], 'href' => $href ];
		}

		return [
			'title'       => $route['title'],
			'description' => $route['description'],
			'heading'     => $route['heading'],
			'intro'       => $route['intro'],
			'sections'    => $sections,
			'links'       => $links,
		];
	}

	/** Insert authoritative WooCommerce Product/ProductGroup data into initial HTML. */
	private static function replace_product_schema( string $html, array $product, string $canonical, ?WC_Product_Variation $selected_variation = null ): string {
		$schema = self::build_product_schema( $product, $canonical, $selected_variation );
		if ( null === $schema ) {
			return $html;
		}
		$json = wp_json_encode( $schema, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT );
		if ( ! is_string( $json ) ) {
			return $html;
		}
		$script = '<script id="dtb-product-structured-data" type="application/ld+json">' . $json . '</script>';
		$result = preg_replace( '~</head>~i', $script . '</head>', $html, 1 );
		return is_string( $result ) ? $result : $html;
	}

	/** @return array<string,mixed>|null */
	private static function build_product_schema( array $product, string $canonical, ?WC_Product_Variation $selected_variation = null ): ?array {
		$name = trim( (string) ( $product['name'] ?? '' ) );
		$id = absint( $product['id'] ?? 0 );
		if ( '' === $name || 0 === $id ) {
			return null;
		}
		$sku = trim( (string) ( $product['sku'] ?? '' ) );
		$meta = self::product_meta( $product['meta_data'] ?? [] );
		$mpn = trim( (string) ( $meta['_dtb_mpn'] ?? '' ) );
		$description = self::plain_text( (string) ( $product['description'] ?? $product['short_description'] ?? '' ) );
		$image = (string) ( $product['images'][0]['src'] ?? '' );
		$brand = trim( (string) ( $product['brands'][0]['name'] ?? '' ) );
		$base = [ '@context' => 'https://schema.org', 'name' => $name ];
		if ( '' !== $description ) { $base['description'] = $description; }
		if ( '' !== $image ) { $base['image'] = [ esc_url_raw( $image ) ]; }
		if ( '' !== $brand ) { $base['brand'] = [ '@type' => 'Brand', 'name' => $brand ]; }
		if ( '' !== $sku ) { $base['sku'] = $sku; }
		if ( '' !== $mpn ) { $base['mpn'] = $mpn; }

		if ( $selected_variation instanceof WC_Product_Variation ) {
			$schema = array_merge( $base, [ '@type' => 'Product' ] );
			$schema['offers'] = self::product_offer( $selected_variation, $canonical );
			return $schema;
		}
		if ( 'variable' === (string) ( $product['type'] ?? '' ) && function_exists( 'wc_get_product' ) ) {
			$parent = wc_get_product( $id );
			if ( $parent instanceof WC_Product_Variable ) {
				$variants = [];
				foreach ( array_slice( $parent->get_children(), 0, 100 ) as $variation_id ) {
					$variation = wc_get_product( absint( $variation_id ) );
					if ( ! $variation instanceof WC_Product_Variation || 'publish' !== $variation->get_status() || '' === $variation->get_price() ) { continue; }
					$variant_sku = trim( (string) $variation->get_sku() );
					$variant_mpn = trim( (string) $variation->get_meta( '_dtb_mpn', true ) );
					$variant = [
						'@type' => 'Product',
						'name' => $name . ( $variation->get_attribute_summary() ? ' - ' . wp_strip_all_tags( $variation->get_attribute_summary() ) : '' ),
						'offers' => self::product_offer( $variation, DTB_ProductRoutePolicy::variation_url( (string) ( $product['slug'] ?? '' ), $variation ) ?: $canonical ),
					];
					if ( '' !== $variant_sku ) { $variant['sku'] = $variant_sku; }
					if ( '' !== $variant_mpn ) { $variant['mpn'] = $variant_mpn; }
					if ( '' !== $description ) { $variant['description'] = $description; }
					if ( '' !== $image ) { $variant['image'] = [ esc_url_raw( $image ) ]; }
					$variants[] = $variant;
				}
				if ( $variants ) {
					return array_merge( $base, [ '@type' => 'ProductGroup', 'productGroupID' => $sku ?: (string) $id, 'url' => $canonical, 'hasVariant' => $variants ] );
				}
			}
		}

		$schema = array_merge( $base, [ '@type' => 'Product' ] );
		$currency = function_exists( 'get_woocommerce_currency' ) ? get_woocommerce_currency() : 'USD';
		$offer = [ '@type' => 'Offer', 'url' => $canonical, 'priceCurrency' => (string) ( $product['currency'] ?? $currency ) ];
		$price = $product['price'] ?? '';
		if ( is_numeric( $price ) && (float) $price >= 0 ) { $offer['price'] = (string) $price; }
		$availability = self::schema_availability( (string) ( $product['stock_status'] ?? '' ) );
		if ( null !== $availability ) { $offer['availability'] = $availability; }
		if ( ! empty( $product['on_sale'] ) && ! empty( $product['date_on_sale_to'] ) ) {
			$date = strtotime( (string) $product['date_on_sale_to'] );
			if ( false !== $date ) { $offer['priceValidUntil'] = gmdate( 'Y-m-d', $date ); }
		}
		$offer['seller'] = [ '@type' => 'Organization', 'name' => 'Drywall Toolbox', 'url' => home_url( '/' ) ];
		$schema['offers'] = $offer;
		return $schema;
	}

	private static function product_offer( WC_Product $product, string $url ): array {
		$offer = [ '@type' => 'Offer', 'url' => $url, 'priceCurrency' => get_woocommerce_currency() ];
		$price = $product->get_price();
		if ( '' !== $price && is_numeric( $price ) && (float) $price >= 0 ) { $offer['price'] = (string) $price; }
		$availability = self::schema_availability( (string) $product->get_stock_status() );
		if ( null !== $availability ) { $offer['availability'] = $availability; }
		if ( $product->is_on_sale() && $product->get_date_on_sale_to() ) { $offer['priceValidUntil'] = $product->get_date_on_sale_to()->date( 'Y-m-d' ); }
		$offer['seller'] = [ '@type' => 'Organization', 'name' => 'Drywall Toolbox', 'url' => home_url( '/' ) ];
		return $offer;
	}

	private static function schema_availability( string $status ): ?string {
		return match ( $status ) {
			'instock' => 'https://schema.org/InStock',
			'outofstock' => 'https://schema.org/OutOfStock',
			'onbackorder' => 'https://schema.org/BackOrder',
			default => null,
		};
	}

	private static function render_content( array $route, string $path, ?array $catalog_page = null ): string {
		$html  = '<main class="dtb-home-static-fallback dtb-route-static-content">';
		$html .= '<h1>' . esc_html( $route['heading'] ) . '</h1>';
		$html .= '<p>' . esc_html( $route['intro'] ) . '</p>';
		foreach ( $route['sections'] as $section ) {
			$html .= '<section><h2>' . esc_html( $section['heading'] ) . '</h2><p>' . esc_html( $section['text'] ) . '</p></section>';
		}
		if ( ! empty( $route['links'] ) ) {
			$html .= '<nav aria-label="Related Drywall Toolbox pages"><ul>';
			foreach ( $route['links'] as $link ) {
				$html .= '<li><a href="' . esc_url( home_url( $link['href'] ) ) . '">' . esc_html( $link['label'] ) . '</a></li>';
			}
			$html .= '</ul></nav>';
		}
		if ( null !== $catalog_page ) {
			$html .= '<section aria-label="Products"><h2>Browse products</h2><ul>';
			foreach ( $catalog_page['products'] as $product ) {
				$slug = trim( (string) $product->get_slug() );
				$name = trim( (string) $product->get_name() );
				if ( '' !== $slug && '' !== $name ) {
					$html .= '<li><a href="' . esc_url( home_url( '/products/' . rawurlencode( $slug ) ) ) . '">' . esc_html( $name ) . '</a></li>';
				}
			}
			$html .= '</ul></section>';
			if ( $catalog_page['max_pages'] > 1 ) {
				$html .= self::render_product_pagination( '/products', $catalog_page['page'], $catalog_page['max_pages'] );
			}
		}
		if ( '/products' === $path && class_exists( 'DTB_SitemapUrlRepository' ) && ( null === $catalog_page || 1 === $catalog_page['page'] ) ) {
			$browse_links = DTB_SitemapUrlRepository::homepage_links();
			foreach (
				[
					'products'   => [ 'Products', 'Browse products' ],
					'categories' => [ 'Product categories', 'Browse product categories' ],
					'brands'     => [ 'Drywall tool brands', 'Browse manufacturers' ],
				] as $group => [ $heading, $label ]
			) {
				if ( 'products' === $group && null !== $catalog_page ) {
					continue;
				}
				$items = $browse_links[ $group ] ?? [];
				if ( empty( $items ) ) {
					continue;
				}
				$html .= '<nav aria-label="' . esc_attr( $label ) . '"><h2>' . esc_html( $heading ) . '</h2><ul>';
				foreach ( $items as $item ) {
					$href  = wp_parse_url( (string) ( $item['loc'] ?? '' ), PHP_URL_PATH );
					$name  = $item['label'] ?? '';
					if ( ! is_string( $href ) || ! str_starts_with( $href, '/' ) || ! is_string( $name ) || '' === trim( $name ) ) {
						continue;
					}
					$html .= '<li><a href="' . esc_url( home_url( $href ) ) . '">' . esc_html( $name ) . '</a></li>';
				}
				$html .= '</ul></nav>';
			}
		}
		if ( '/parts' === $path && class_exists( 'DTB_SitemapUrlRepository' ) ) {
			$brand_links = DTB_SitemapUrlRepository::parts_brand_urls( 1 );
			if ( $brand_links ) {
				$html .= '<nav aria-label="Replacement parts by brand"><h2>Browse replacement parts by brand</h2><ul>';
				foreach ( $brand_links as $item ) {
					$href  = wp_parse_url( (string) ( $item['loc'] ?? '' ), PHP_URL_PATH );
					$label = trim( (string) ( $item['label'] ?? '' ) );
					if ( is_string( $href ) && str_starts_with( $href, '/' ) && '' !== $label ) {
						$html .= '<li><a href="' . esc_url( home_url( $href ) ) . '">' . esc_html( $label . ' Replacement Parts' ) . '</a></li>';
					}
				}
				$html .= '</ul></nav>';
			}
			// Expose the same canonical schematic routes used by the sitemap.
			// Bound each read to the repository's page size.
			$schematics = DTB_SitemapUrlRepository::schematic_urls( 1 );
			if ( $schematics ) {
				$html .= '<nav aria-label="Tool schematics"><h2>Browse tool schematics</h2><ul>';
				foreach ( $schematics as $schematic ) {
					$url   = (string) ( $schematic['loc'] ?? '' );
					$label = (string) ( $schematic['label'] ?? '' );
					if ( '' !== $url && '' !== $label ) {
						$html .= '<li><a href="' . esc_url( $url ) . '">' . esc_html( $label ) . '</a></li>';
					}
				}
				$html .= '</ul></nav>';
			}
		}
		if ( '/products/brands' === $path && class_exists( 'DTB_SitemapUrlRepository' ) ) {
			$brand_links = DTB_SitemapUrlRepository::brand_links();
			if ( ! empty( $brand_links ) ) {
				$html .= '<nav aria-label="Browse drywall tool brands"><h2>Browse manufacturers</h2><ul>';
				foreach ( $brand_links as $brand_link ) {
					$href  = wp_parse_url( (string) ( $brand_link['loc'] ?? '' ), PHP_URL_PATH );
					$label = $brand_link['label'] ?? '';
					if ( ! is_string( $href ) || ! str_starts_with( $href, '/' ) || ! is_string( $label ) || '' === trim( $label ) ) {
						continue;
					}
					$html .= '<li><a href="' . esc_url( home_url( $href ) ) . '">' . esc_html( $label ) . '</a></li>';
				}
				$html .= '</ul></nav>';
			}
		}
		if ( '/' === $path && class_exists( 'DTB_SitemapUrlRepository' ) ) {
			$home_links = DTB_SitemapUrlRepository::homepage_links();
			foreach ( [
				'products'   => 'Browse products',
				'categories' => 'Browse product categories',
				'brands'     => 'Browse manufacturers',
			] as $group => $heading ) {
				$items = $home_links[ $group ] ?? [];
				if ( empty( $items ) ) {
					continue;
				}
				$html .= '<nav aria-label="' . esc_attr( $heading ) . '"><h2>' . esc_html( $heading ) . '</h2><ul>';
				foreach ( $items as $item ) {
					$href  = wp_parse_url( (string) ( $item['loc'] ?? '' ), PHP_URL_PATH );
					$label = $item['label'] ?? '';
					if ( ! is_string( $href ) || ! str_starts_with( $href, '/' ) || ! is_string( $label ) || '' === trim( $label ) ) {
						continue;
					}
					$html .= '<li><a href="' . esc_url( home_url( $href ) ) . '">' . esc_html( $label ) . '</a></li>';
				}
				$html .= '</ul></nav>';
			}
		}
		return $html . '</main>';
	}

	/** Normalize public catalog pagination without indexing duplicate or invalid URLs. */
	private static function products_pagination_policy( array $query ): array {
		$raw_page = $query['page'] ?? null;
		$valid = null === $raw_page || ( is_string( $raw_page ) && ctype_digit( $raw_page ) && (int) $raw_page >= 1 && (int) $raw_page <= 100 );
		$page = $valid && null !== $raw_page ? (int) $raw_page : 1;
		return [ 'page' => $page, 'noindex' => ! $valid || ( null !== $raw_page && 1 === $page ) ];
	}

	/** Read the same bounded, unfiltered catalog pages used by the storefront. */
	private static function products_catalog_page( int $page ): array {
		if ( ! class_exists( 'DTB_CatalogProductRepository' ) || ! function_exists( 'wc_get_products' ) ) {
			self::unavailable( 'catalog_page_dependencies_missing' );
		}
		try {
			$result = DTB_CatalogProductRepository::find_ids( [
				'page' => $page, 'per_page' => 25, 'sort' => 'popular', 'include_total' => true,
			] );
			$ids = array_values( array_filter( array_map( 'absint', (array) ( $result['ids'] ?? [] ) ) ) );
			$items = $ids ? wc_get_products( [
				'include' => $ids, 'limit' => count( $ids ), 'status' => 'publish', 'return' => 'objects',
			] ) : [];
		} catch ( Throwable $error ) {
			self::unavailable( 'catalog_page_query_failed' );
		}
		if ( ! is_array( $items ) || ! isset( $result['totalPages'] ) ) {
			self::unavailable( 'catalog_page_query_invalid' );
		}
		$by_id = [];
		foreach ( $items as $item ) {
			if ( $item instanceof WC_Product ) {
				$by_id[ $item->get_id() ] = $item;
			}
		}
		$products = [];
		foreach ( $ids as $id ) {
			if ( isset( $by_id[ $id ] ) ) {
				$products[] = $by_id[ $id ];
			}
		}
		return [ 'page' => $page, 'max_pages' => max( 1, absint( $result['totalPages'] ) ), 'products' => $products ];
	}

	/** @return array<string,mixed> */
	private static function product_meta( $meta_data ): array {
		if ( ! is_array( $meta_data ) ) {
			return [];
		}
		$allowed = [ '_dtb_seo_title', '_dtb_seo_description', '_dtb_seo_canonical', '_dtb_seo_noindex', '_dtb_mpn' ];
		$meta    = [];
		foreach ( $meta_data as $entry ) {
			if ( is_array( $entry ) && is_string( $entry['key'] ?? null ) && in_array( $entry['key'], $allowed, true ) ) {
				$meta[ $entry['key'] ] = is_scalar( $entry['value'] ?? null ) ? (string) $entry['value'] : '';
			}
		}
		return $meta;
	}

	/** Apply one title-length policy to every server-rendered route family. */
	private static function compact_seo_title( string $title ): string {
		$compact = preg_replace(
			'~(?:Height Range|Handle Length|Size / Model|Applicator Type|Adapter Type|Tool Type|Corner Type|Configuration|Model|Length|Size):\s*~iu',
			'',
			$title
		);
		if ( ! is_string( $compact ) ) {
			return $title;
		}
		$compact = preg_replace(
			'~(\d+(?:\.\d+)?)-Inch\s+x\s+(\d+(?:\.\d+)?)-Inch\s+x\s+(\d+(?:\.\d+)?)-Inch~iu',
			'$1 x $2 x $3 in',
			$compact
		) ?? $compact;
		$compact = preg_replace( '~\b(\d+)-Inch,\s*(\d+)-Inch,\s*(\d+)-Inch\b~iu', '$1, $2 & $3 in', $compact ) ?? $compact;
		$compact = trim( preg_replace( '~\s{2,}~u', ' ', $compact ) ?? $compact );
		$length  = function_exists( 'mb_strlen' ) ? mb_strlen( $compact ) : strlen( $compact );
		if ( $length > 70 ) {
			$compact = preg_replace( '~\s+Replacement Part$~iu', '', $compact ) ?? $compact;
			$length  = function_exists( 'mb_strlen' ) ? mb_strlen( $compact ) : strlen( $compact );
		}
		if ( $length > 70 ) {
			$compact = preg_replace( '~\s+Parts Diagram$~iu', ' Parts', $compact ) ?? $compact;
			$length  = function_exists( 'mb_strlen' ) ? mb_strlen( $compact ) : strlen( $compact );
		}
		if ( $length > 70 && preg_match( '~\s*(?:\||-|—)\s*Drywall Toolbox$~iu', $compact ) ) {
			$compact = preg_replace( '~\s*(?:\||-|—)\s*Drywall Toolbox$~iu', '', $compact ) ?? $compact;
			$compact = trim( $compact );
			$length  = function_exists( 'mb_strlen' ) ? mb_strlen( $compact ) : strlen( $compact );
		}
		if ( $length > 70 ) {
			$compact = function_exists( 'mb_substr' ) ? rtrim( mb_substr( $compact, 0, 69 ) ) . '…' : rtrim( substr( $compact, 0, 69 ) ) . '…';
		}
		return $compact;
	}

	/** Keep a selected variation title concise without dropping its model identity. */
	private static function selected_variation_seo_title( string $title ): string {
		$compact  = self::compact_seo_title( $title );
		$branded  = $compact . ' | Drywall Toolbox';
		$length   = function_exists( 'mb_strlen' ) ? mb_strlen( $branded ) : strlen( $branded );
		return $length <= 60 ? $branded : $compact;
	}

	/** Keep route descriptions plain, accurate, and within the shared snippet bound. */
	private static function normalize_seo_description( string $description ): string {
		$plain = self::plain_text( $description );
		return self::truncate( $plain, 160 );
	}

	/** Shorten long schematic titles while preserving the tool and model wording. */
	private static function compact_parts_title( string $title ): string {
		return self::compact_seo_title( $title );
	}

	private static function plain_text( $value ): string {
		if ( ! is_string( $value ) ) {
			return '';
		}
		return trim( preg_replace( '/\s+/u', ' ', wp_strip_all_tags( html_entity_decode( $value, ENT_QUOTES | ENT_HTML5, get_option( 'blog_charset' ) ) ) ) ?? '' );
	}

	private static function truncate( string $value, int $limit ): string {
		if ( function_exists( 'mb_strlen' ) && mb_strlen( $value ) > $limit ) {
			return rtrim( mb_substr( $value, 0, $limit - 1 ) ) . '…';
		}
		if ( strlen( $value ) > $limit ) {
			return rtrim( substr( $value, 0, $limit - 3 ) ) . '...';
		}
		return $value;
	}

	private static function replace_seo_tag( string $html, string $key, string $value, string $attribute ): string {
		$escaped = esc_attr( $value );
		if ( 'text' === $attribute ) {
			$pattern = '~<title\b(?=[^>]*\bdata-dtb-seo=["\']' . preg_quote( $key, '~' ) . '["\'])[^>]*>.*?</title>~is';
			$replacement = '<title data-dtb-seo="' . esc_attr( $key ) . '">' . esc_html( $value ) . '</title>';
		} else {
			$pattern = '~<(?:(?:meta|link))\b(?=[^>]*\bdata-dtb-seo=["\']' . preg_quote( $key, '~' ) . '["\'])[^>]*>~i';
			$replacement = null;
		}

		if ( null !== $replacement ) {
			$result = preg_replace( $pattern, $replacement, $html, 1 );
			return is_string( $result ) ? $result : $html;
		}

		$result = preg_replace_callback(
			$pattern,
			static function ( array $matches ) use ( $attribute, $escaped ): string {
				$tag = preg_replace(
					'~\b' . preg_quote( $attribute, '~' ) . '\s*=\s*(["\']).*?\1~is',
					$attribute . '="' . $escaped . '"',
					$matches[0],
					1
				);
				return is_string( $tag ) ? $tag : $matches[0];
			},
			$html,
			1
		);
		return is_string( $result ) ? $result : $html;
	}

	private static function has_seo_markers( string $html ): bool {
		foreach ( [ 'title', 'description', 'robots', 'canonical', 'og-title', 'og-description', 'og-url', 'twitter-title', 'twitter-description' ] as $key ) {
			$tag = 'title' === $key ? 'title' : '(?:meta|link)';
			if ( 1 !== preg_match_all( '~<' . $tag . '\b(?=[^>]*\bdata-dtb-seo=["\']' . preg_quote( $key, '~' ) . '["\'])[^>]*>~i', $html ) ) {
				return false;
			}
		}
		return true;
	}

	private static function has_route_markers( string $html ): bool {
		return 1 === substr_count( $html, '<dtb-route-content data-dtb-route-content style="display:block">' )
			&& 1 === substr_count( $html, '</dtb-route-content>' )
			&& self::has_seo_markers( $html );
	}

	/** Remove responsive homepage-only hero image hints from non-home documents. */
	private static function remove_homepage_hero_preloads( string $html ): string {
		$result = preg_replace( '~<link\b(?=[^>]*\brel=["\']preload["\'])(?=[^>]*\bas=["\']image["\'])(?=[^>]*\bimagesrcset=)[^>]*>\s*~i', '', $html );
		return is_string( $result ) ? $result : $html;
	}

	private static function replace_route_content( string $html, string $content ) {
		$result = preg_replace_callback(
			'~(<dtb-route-content data-dtb-route-content style="display:block">).*?(</dtb-route-content>)~is',
			static fn( array $matches ) => $matches[1] . $content . $matches[2],
			$html,
			1
		);
		return is_string( $result ) ? $result : null;
	}

	/** @return array{page:int,noindex:bool} */
	private static function taxonomy_pagination_policy( array $query, bool $parts, bool $category, bool $filtered, bool $indexable_parts_brand = false ): array {
		$raw_page   = $query['page'] ?? '';
		$valid_page = is_string( $raw_page ) && '' !== $raw_page && ctype_digit( $raw_page ) && (int) $raw_page <= 100;
		$page       = $valid_page ? max( 1, (int) $raw_page ) : 1;
		$noindex    = ( $parts && ! $indexable_parts_brand ) || isset( $query['per_page'] ) || $filtered || ( isset( $query['page'] ) && ( ! $valid_page || $page <= 1 || ! $category ) );
		return [ 'page' => $page, 'noindex' => $noindex ];
	}

	/** Only project supported catalog filters into public queries and links. */
	private static function catalog_query_filters(): array {
		$filters = [];
		foreach ( [ 'brand', 'display_category', 'tool_family', 'product_kind', 'builder_slot', 'workflow_scope', 'search', 'sort' ] as $key ) {
			if ( isset( $_GET[ $key ] ) && is_string( $_GET[ $key ] ) ) {
				$value = sanitize_text_field( wp_unslash( $_GET[ $key ] ) );
				if ( '' !== $value ) {
					$filters[ $key ] = $value;
				}
			}
		}
		if ( isset( $_GET['per_page'] ) && is_string( $_GET['per_page'] ) && ctype_digit( $_GET['per_page'] ) ) {
			$filters['per_page'] = min( 100, max( 1, (int) $_GET['per_page'] ) );
		}
		return $filters;
	}

	private static function catalog_page_url( string $path, int $page ): string {
		$query = self::catalog_query_filters();
		if ( $page > 1 ) {
			$query['page'] = $page;
		}
		return $query ? add_query_arg( $query, home_url( $path ) ) : home_url( $path );
	}

	/** Render bounded direct pagination links so catalog pages are reachable without a long chain. */
	private static function render_product_pagination( string $path, int $page, int $max_pages ): string {
		$last_page = min( 100, max( 1, $max_pages ) );
		if ( $last_page < 2 ) {
			return '';
		}

		$html = '<nav aria-label="Product list pages"><ul>';
		if ( $page > 1 ) {
			$html .= '<li><a rel="prev" href="' . esc_url( self::catalog_page_url( $path, $page - 1 ) ) . '">Previous product page</a></li>';
		}
		for ( $number = 1; $number <= $last_page; $number++ ) {
			if ( $number === $page ) {
				$html .= '<li><span aria-current="page">Page ' . esc_html( (string) $number ) . '</span></li>';
				continue;
			}
			$html .= '<li><a href="' . esc_url( self::catalog_page_url( $path, $number ) ) . '" aria-label="Page ' . esc_attr( (string) $number ) . '">' . esc_html( (string) $number ) . '</a></li>';
		}
		if ( $page < $last_page ) {
			$html .= '<li><a rel="next" href="' . esc_url( self::catalog_page_url( $path, $page + 1 ) ) . '">Next product page</a></li>';
		}
		return $html . '</ul></nav>';
	}

	private static function has_noncanonical_catalog_query( string $path ): bool {
		if ( ! in_array( $path, [ '/products', '/products/brands', '/parts' ], true ) && ! preg_match( '~^(?:/category/[a-z0-9-]+|/parts/brands/[a-z0-9-]+(?:/categories/[a-z0-9_-]+)?|/products/brands/[a-z0-9_-]+/(?:categories/)?[a-z0-9_-]+)$~D', $path ) ) {
			return false;
		}
		foreach ( array_keys( $_GET ) as $key ) {
			$key = sanitize_key( (string) $key );
			if ( in_array( $key, [ 'page', 'dtb_storefront' ], true ) || str_starts_with( $key, 'utm_' ) || in_array( $key, [ 'gclid', 'fbclid' ], true ) ) {
				continue;
			}
			return true;
		}
		return false;
	}

	private static function send_response( string $html, string $method ): void {
		$etag          = '"' . hash( 'sha256', $html ) . '"';
		$has_set_cookie = (bool) preg_grep( '/^Set-Cookie:/i', headers_list() );
		status_header( 200 );
		header( 'Content-Type: text/html; charset=' . get_option( 'blog_charset' ) );
		if ( $has_set_cookie || ! empty( $_SERVER['HTTP_AUTHORIZATION'] ) ) {
			header( 'Cache-Control: private, no-store, max-age=0' );
		} else {
			header( 'Cache-Control: public, max-age=0, s-maxage=300, stale-while-revalidate=600' );
			header( 'Vary: Accept-Encoding' );
			header( 'ETag: ' . $etag );
			$if_none_match = trim( (string) ( $_SERVER['HTTP_IF_NONE_MATCH'] ?? '' ) );
			if ( hash_equals( $etag, $if_none_match ) ) {
				status_header( 304 );
				exit;
			}
		}
		if ( 'HEAD' !== $method ) {
			echo $html; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- complete HTML is escaped at construction and uses a trusted built shell.
		}
		exit;
	}

	private static function unavailable( string $reason = 'route_runtime_unavailable' ): void {
		if ( class_exists( 'DTB_Logger' ) ) {
			$path = wp_parse_url( (string) ( $_SERVER['REQUEST_URI'] ?? '' ), PHP_URL_PATH );
			DTB_Logger::error( 'Storefront route returned an unavailable response.', [
				'reason' => sanitize_key( $reason ),
				'path'   => is_string( $path ) ? sanitize_text_field( $path ) : '',
			] );
		}
		status_header( 503 );
		header( 'Cache-Control: no-store, max-age=0' );
		header( 'Retry-After: 60' );
		exit;
	}
}

DTB_StorefrontRouteRenderer::register();
