<?php
/**
 * DTB Platform — Sitemap URL repository.
 *
 * Maps WordPress and WooCommerce records to the canonical React storefront
 * route contract without changing commerce ownership.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

if ( class_exists( 'DTB_SitemapUrlRepository' ) ) {
	return;
}

final class DTB_SitemapUrlRepository {
	public const PAGE_SIZE                   = 1000;
	private const PARTS_BRAND_SCAN_PAGE_SIZE = 100;
	private const PARTS_BRAND_SCAN_MAX_PAGES = 100;

	/** @return array<string,string> */
	public static function static_routes(): array {
		return [
			'/'                 => 'home',
			'/products'         => 'products',
			'/products/brands'  => 'brands',
			'/parts'            => 'parts',
			'/catalogues'       => 'catalogues',
			'/repairs'          => 'repairs',
			'/repairs/packages' => 'repair-packages',
			'/help'             => 'help',
			'/resource-center/' => 'resource-center',
			'/calculators'      => 'calculators',
			'/shipping-policy'  => 'shipping-policy',
			'/return-policy'    => 'return-policy',
			'/policies'         => 'policies',
			'/terms-of-service' => 'terms-of-service',
			'/privacy-policy'   => 'privacy-policy',
			'/contact'          => 'contact',
		];
	}

	/** @return array<int,array{loc:string,lastmod?:string}> */
	public static function static_urls(): array {
		$urls = [];
		foreach ( array_keys( self::static_routes() ) as $path ) {
			// The catalogue hub shares its path with a physical asset directory.
			if ( '/catalogues' === $path ) {
				$path = '/catalogues/';
			}
			$urls[] = [ 'loc' => home_url( $path ) ];
		}
		return $urls;
	}

	public static function blog_pages(): int {
		$query = new WP_Query(
			[
				'post_type'      => 'post',
				'post_status'    => 'publish',
				'posts_per_page' => 1,
				'fields'         => 'ids',
				'has_password'   => false,
				'meta_query'     => self::blog_indexable_meta_query(),
			]
		);
		return 0 === (int) $query->found_posts ? 0 : (int) ceil( (int) $query->found_posts / self::PAGE_SIZE );
	}

	/** @return array<int,array{loc:string,lastmod:string}> */
	public static function blog_urls( int $page ): array {
		$query = new WP_Query(
			[
				'post_type'              => 'post',
				'post_status'            => 'publish',
				'posts_per_page'         => self::PAGE_SIZE,
				'offset'                 => ( max( 1, $page ) - 1 ) * self::PAGE_SIZE,
				'orderby'                => 'ID',
				'order'                  => 'ASC',
				'has_password'           => false,
				'ignore_sticky_posts'    => true,
				'no_found_rows'          => true,
				'update_post_meta_cache' => false,
				'update_post_term_cache' => false,
				'meta_query'             => self::blog_indexable_meta_query(),
			]
		);
		$urls = [];
		foreach ( $query->posts as $post ) {
			if ( ! $post instanceof WP_Post || '' === $post->post_name ) {
				continue;
			}
			$urls[] = [
				'loc'     => home_url( '/resource-center/' . rawurlencode( $post->post_name ) . '/' ),
				'lastmod' => get_post_modified_time( DATE_W3C, true, $post ),
			];
		}
		return $urls;
	}

	/** @return array<string,mixed> */
	private static function blog_indexable_meta_query(): array {
		return [
			'relation' => 'AND',
			[ 'key' => '_dtb_blog_managed', 'value' => '1', 'compare' => '=' ],
			[ 'relation' => 'OR', [ 'key' => '_dtb_blog_noindex', 'compare' => 'NOT EXISTS' ], [ 'key' => '_dtb_blog_noindex', 'value' => '1', 'compare' => '!=' ] ],
		];
	}

	public static function product_pages(): int {
		$query = self::product_query( 1, 1 );
		return 0 === (int) $query->found_posts ? 0 : (int) ceil( (int) $query->found_posts / self::PAGE_SIZE );
	}

	/** @return array<int,array{loc:string,lastmod?:string}> */
	public static function product_urls( int $page ): array {
		$query = self::product_query( max( 1, $page ), self::PAGE_SIZE );
		$urls  = [];
		if ( $query->posts ) {
			update_meta_cache( 'post', array_map( 'absint', $query->posts ) );
		}

		foreach ( $query->posts as $product_id ) {
			$post = get_post( (int) $product_id );
			if ( ! $post instanceof WP_Post || '' === $post->post_name ) {
				continue;
			}
			$location = home_url( '/products/' . rawurlencode( $post->post_name ) );
			$override = (string) get_post_meta( $post->ID, '_dtb_seo_canonical', true );
			if ( DTB_ProductRoutePolicy::canonical_url( $post->post_name, $override ) !== $location ) {
				continue;
			}
			$urls[] = [
				'loc'     => $location,
				'lastmod' => get_post_modified_time( DATE_W3C, true, $post ),
			];
		}

		return $urls;
	}

	public static function product_variation_pages(): int {
		$urls = self::public_product_variation_urls();
		return empty( $urls ) ? 0 : (int) ceil( count( $urls ) / self::PAGE_SIZE );
	}

	/** @return array<int,array{loc:string,lastmod?:string}> */
	public static function product_variation_urls( int $page ): array {
		$urls = self::public_product_variation_urls();
		return array_slice( $urls, ( max( 1, $page ) - 1 ) * self::PAGE_SIZE, self::PAGE_SIZE );
	}

	/** @return array<int,array{loc:string,lastmod?:string}> */
	private static function public_product_variation_urls(): array {
		$generation = max( 1, (int) get_option( 'dtb_sitemap_generation', 1 ) );
		$cache_key = 'dtb_product_variation_urls_' . md5( $generation . '|sku-variant-paths-v1' );
		$cached = get_transient( $cache_key );
		if ( is_array( $cached ) ) { return $cached; }
		$first_query = self::product_variation_query( 1, 1 );
		$total_pages = 0 === (int) $first_query->found_posts ? 0 : (int) ceil( (int) $first_query->found_posts / self::PAGE_SIZE );
		$urls = [];
		for ( $page = 1; $page <= $total_pages; $page++ ) {
			$urls = array_merge( $urls, self::product_variation_urls_for_page( $page ) );
		}
		set_transient( $cache_key, $urls, HOUR_IN_SECONDS );
		return $urls;
	}

	/** @return array<int,array{loc:string,lastmod?:string}> */
	private static function product_variation_urls_for_page( int $page ): array {
		$query = self::product_variation_query( max( 1, $page ), self::PAGE_SIZE );
		$urls = [];
		$parent_slug_counts = [];
		foreach ( $query->posts as $variation_id ) {
			$variation = function_exists( 'wc_get_product' ) ? wc_get_product( absint( $variation_id ) ) : null;
			if ( ! $variation instanceof WC_Product_Variation || 'publish' !== $variation->get_status() || '' === trim( (string) $variation->get_sku() ) ) { continue; }
			$parent_id = absint( $variation->get_parent_id() );
			$parent = $parent_id > 0 ? wc_get_product( $parent_id ) : null;
			if ( ! $parent instanceof WC_Product_Variable || 'publish' !== $parent->get_status() || 'hidden' === $parent->get_catalog_visibility() ) { continue; }
			if ( '1' === (string) get_post_meta( $parent_id, '_dtb_seo_noindex', true ) || has_term( 'exclude-from-catalog', 'product_visibility', $parent_id ) ) { continue; }
			$parent_slug = trim( (string) $parent->get_slug() );
			if ( 'brands' === $parent_slug ) { continue; }
			if ( '' === $parent_slug || DTB_ProductRoutePolicy::canonical_url( $parent_slug, (string) get_post_meta( $parent_id, '_dtb_seo_canonical', true ) ) !== home_url( '/products/' . rawurlencode( $parent_slug ) ) ) { continue; }
			$variation_slug = DTB_ProductRoutePolicy::variation_slug( $variation );
			if ( '' === $variation_slug ) { continue; }
			if ( ! array_key_exists( $parent_id, $parent_slug_counts ) ) {
				$children = $parent->get_children();
				if ( count( $children ) > 1000 ) {
					$parent_slug_counts[ $parent_id ] = null;
				} else {
					$counts = [];
					foreach ( $children as $child_id ) {
						$child = wc_get_product( absint( $child_id ) );
						if ( ! $child instanceof WC_Product_Variation || 'publish' !== $child->get_status() ) { continue; }
						$child_slug = DTB_ProductRoutePolicy::variation_slug( $child );
						if ( '' !== $child_slug ) { $counts[ $child_slug ] = ( $counts[ $child_slug ] ?? 0 ) + 1; }
					}
					$parent_slug_counts[ $parent_id ] = $counts;
				}
			}
			if ( ! is_array( $parent_slug_counts[ $parent_id ] ) || 1 !== ( $parent_slug_counts[ $parent_id ][ $variation_slug ] ?? 0 ) ) { continue; }
			$urls[] = [
				'loc' => DTB_ProductRoutePolicy::variation_url( $parent_slug, $variation ),
				'lastmod' => get_post_modified_time( DATE_W3C, true, absint( $variation_id ) ),
			];
		}
		return $urls;
	}

	private static function product_variation_query( int $page, int $page_size ): WP_Query {
		return new WP_Query( [
			'post_type' => 'product_variation',
			'post_status' => 'publish',
			'posts_per_page' => max( 1, min( self::PAGE_SIZE, $page_size ) ),
			'paged' => max( 1, $page ),
			'orderby' => 'ID',
			'order' => 'ASC',
			'fields' => 'ids',
			'no_found_rows' => false,
			'update_post_meta_cache' => false,
			'update_post_term_cache' => false,
			'meta_query' => [ [ 'key' => '_sku', 'value' => '', 'compare' => '!=' ] ],
		] );
	}

	/** @return array<int,array{loc:string,label:string}> */
	public static function catalog_links(): array {
		$query = self::product_query( 1, self::PAGE_SIZE, 'all' );
		$links = [];
		foreach ( $query->posts as $post ) {
			if ( ! $post instanceof WP_Post || '' === $post->post_name ) {
				continue;
			}
			$links[] = [
				'loc'   => home_url( '/products/' . rawurlencode( $post->post_name ) ),
				'label' => get_the_title( $post ),
			];
		}
		foreach ( [ 'product_cat' => '/category', self::brand_taxonomy() => '/products/brands' ] as $taxonomy => $prefix ) {
			if ( '' === $taxonomy || ! taxonomy_exists( $taxonomy ) ) {
				continue;
			}
			$terms = get_terms( [ 'taxonomy' => $taxonomy, 'hide_empty' => true, 'number' => self::PAGE_SIZE, 'orderby' => 'term_id', 'order' => 'ASC' ] );
			if ( is_wp_error( $terms ) ) {
				continue;
			}
			foreach ( $terms as $term ) {
				if ( $term instanceof WP_Term && '' !== $term->slug ) {
					$links[] = [ 'loc' => home_url( trailingslashit( $prefix ) . rawurlencode( $term->slug ) ), 'label' => $term->name ];
				}
			}
		}
		return $links;
	}

	/** @return array{products:array<int,array{loc:string,label:string}>,categories:array<int,array{loc:string,label:string}>,brands:array<int,array{loc:string,label:string}>} */
	public static function homepage_links(): array {
		$product_query = self::product_query( 1, 12, 'all' );
		$products      = [];
		foreach ( $product_query->posts as $post ) {
			if ( ! $post instanceof WP_Post || '' === $post->post_name ) {
				continue;
			}
			$label = trim( get_the_title( $post ) );
			if ( '' === $label ) {
				continue;
			}
			$products[] = [
				'loc'   => home_url( '/products/' . rawurlencode( $post->post_name ) ),
				'label' => $label,
			];
		}

		$categories = self::limited_taxonomy_links( 'product_cat', '/category', 18 );
		$brand_taxonomy = self::brand_taxonomy();
		$brands         = '' !== $brand_taxonomy ? self::limited_taxonomy_links( $brand_taxonomy, '/products/brands', 18 ) : [];

		return [
			'products'   => $products,
			'categories' => $categories,
			'brands'     => $brands,
		];
	}

	/** @return array<int,array{loc:string,label:string}> */
	private static function limited_taxonomy_links( string $taxonomy, string $route_prefix, int $limit ): array {
		if ( ! taxonomy_exists( $taxonomy ) ) {
			return [];
		}

		$terms = get_terms(
			[
				'taxonomy'   => $taxonomy,
				'hide_empty' => true,
				'number'     => max( 1, min( 18, $limit ) ),
				'orderby'    => 'term_id',
				'order'      => 'ASC',
			]
		);
		if ( is_wp_error( $terms ) ) {
			return [];
		}

		$links = [];
		foreach ( $terms as $term ) {
			if ( ! $term instanceof WP_Term || '' === $term->slug || '' === trim( $term->name ) ) {
				continue;
			}
			$links[] = [
				'loc'   => home_url( trailingslashit( $route_prefix ) . rawurlencode( $term->slug ) ),
				'label' => $term->name,
			];
		}
		return $links;
	}

	public static function taxonomy_pages( string $taxonomy ): int {
		if ( ! taxonomy_exists( $taxonomy ) ) {
			return 0;
		}
		$count = wp_count_terms( [ 'taxonomy' => $taxonomy, 'hide_empty' => true ] );
		return is_wp_error( $count ) ? 0 : (int) ceil( (int) $count / self::PAGE_SIZE );
	}

	/** @return array<int,array{loc:string,lastmod?:string}> */
	public static function taxonomy_urls( string $taxonomy, int $page, string $route_prefix ): array {
		if ( ! taxonomy_exists( $taxonomy ) ) {
			return [];
		}

		$terms = get_terms( [
			'taxonomy'   => $taxonomy,
			'hide_empty' => true,
			'number'     => self::PAGE_SIZE,
			'offset'     => ( max( 1, $page ) - 1 ) * self::PAGE_SIZE,
			'orderby'    => 'term_id',
			'order'      => 'ASC',
		] );
		if ( is_wp_error( $terms ) ) {
			return [];
		}

		$urls = [];
		foreach ( $terms as $term ) {
			if ( ! $term instanceof WP_Term || '' === $term->slug ) {
				continue;
			}
			$urls[] = [ 'loc' => home_url( trailingslashit( $route_prefix ) . rawurlencode( $term->slug ) ) ];
		}
		return $urls;
	}

	public static function product_brand_category_pages(): int {
		$urls = self::public_product_brand_category_urls();
		return empty( $urls ) ? 0 : (int) ceil( count( $urls ) / self::PAGE_SIZE );
	}

	/** @return array<int,array{loc:string}> */
	public static function product_brand_category_urls( int $page ): array {
		$urls = self::public_product_brand_category_urls();
		return array_slice( $urls, ( max( 1, $page ) - 1 ) * self::PAGE_SIZE, self::PAGE_SIZE );
	}

	/** Return only brand/category combinations that contain a visible published product. */
	private static function public_product_brand_category_urls(): array {
		$brand_taxonomy = self::brand_taxonomy();
		if ( '' === $brand_taxonomy || ! taxonomy_exists( $brand_taxonomy ) || ! taxonomy_exists( 'product_cat' ) ) {
			return [];
		}
		$generation = max( 1, (int) get_option( 'dtb_sitemap_generation', 1 ) );
		$cache_key  = 'dtb_product_brand_category_urls_' . md5( $generation . '|brand-category-routes-v2' );
		$cached     = get_transient( $cache_key );
		if ( is_array( $cached ) ) {
			return $cached;
		}

		$registry_path = dirname( __DIR__, 2 ) . '/dtb-catalog-platform/Resources/catalog-taxonomy.json';
		$registry_raw  = is_readable( $registry_path ) ? file_get_contents( $registry_path ) : false;
		$registry      = is_string( $registry_raw ) ? json_decode( $registry_raw, true ) : null;
		if ( ! is_array( $registry ) || ! is_array( $registry['root_taxa'] ?? null ) || ! is_array( $registry['taxa'] ?? null ) ) {
			return [];
		}

		$root_keys = array_fill_keys( array_map( 'sanitize_key', $registry['root_taxa'] ), true );
		$groups    = array_values( array_filter(
			$registry['taxa'],
			static fn( $taxon ): bool => is_array( $taxon )
				&& isset( $root_keys[ sanitize_key( (string) ( $taxon['key'] ?? '' ) ) ] )
				&& empty( $taxon['parent_key'] )
				&& 'replacement_parts' !== sanitize_key( (string) ( $taxon['key'] ?? '' ) )
		) );
		usort( $groups, static fn( array $left, array $right ): int => (int) ( $left['sort'] ?? PHP_INT_MAX ) <=> (int) ( $right['sort'] ?? PHP_INT_MAX ) );
		if ( empty( $groups ) ) {
			return [];
		}

		$urls  = [];
		$offset = 0;
		$hidden = get_term_by( 'slug', 'exclude-from-catalog', 'product_visibility' );
		do {
			$brands = get_terms( [
				'taxonomy'   => $brand_taxonomy,
				'hide_empty' => true,
				'number'     => self::PAGE_SIZE,
				'offset'     => $offset,
				'orderby'    => 'term_id',
				'order'      => 'ASC',
			] );
			if ( is_wp_error( $brands ) || empty( $brands ) ) {
				break;
			}

			foreach ( $brands as $brand ) {
				if ( ! $brand instanceof WP_Term || '' === $brand->slug ) {
					continue;
				}
				foreach ( $groups as $group ) {
					$category_slug = sanitize_title( (string) ( $group['slug'] ?? '' ) );
					$category      = '' !== $category_slug ? get_term_by( 'slug', $category_slug, 'product_cat' ) : false;
					if ( ! $category instanceof WP_Term ) {
						continue;
					}
					$tax_query = [
						'relation' => 'AND',
						[
							'taxonomy'         => $brand_taxonomy,
							'field'            => 'term_id',
							'terms'            => [ (int) $brand->term_id ],
							'include_children' => false,
						],
						[
							'taxonomy'         => 'product_cat',
							'field'            => 'term_id',
							'terms'            => [ (int) $category->term_id ],
							'include_children' => true,
						],
					];
					if ( $hidden instanceof WP_Term ) {
						$tax_query[] = [
							'taxonomy' => 'product_visibility',
							'field'    => 'term_id',
							'terms'    => [ (int) $hidden->term_id ],
							'operator' => 'NOT IN',
						];
					}
					$matches = get_posts( [
						'post_type'              => 'product',
						'post_status'            => 'publish',
						'posts_per_page'         => 1,
						'fields'                 => 'ids',
						'no_found_rows'          => true,
						'ignore_sticky_posts'    => true,
						'update_post_meta_cache' => false,
						'update_post_term_cache' => false,
						'tax_query'              => $tax_query,
					] );
					if ( is_array( $matches ) && ! empty( $matches ) ) {
						$urls[] = [ 'loc' => home_url( '/products/brands/' . rawurlencode( $brand->slug ) . '/' . rawurlencode( $category->slug ) ) ];
					}
				}
			}
			$offset += self::PAGE_SIZE;
		} while ( count( $brands ) === self::PAGE_SIZE );

		set_transient( $cache_key, $urls, HOUR_IN_SECONDS );
		return $urls;
	}

	public static function schematic_pages(): int {
		$urls = self::public_schematic_urls();
		return empty( $urls ) ? 0 : (int) ceil( count( $urls ) / self::PAGE_SIZE );
	}

	/** @return array<int,array{loc:string,lastmod?:string}> */
	public static function schematic_urls( int $page ): array {
		$urls = self::public_schematic_urls();
		$offset = ( max( 1, $page ) - 1 ) * self::PAGE_SIZE;
		return array_slice( $urls, $offset, self::PAGE_SIZE );
	}

	public static function parts_brand_pages(): int {
		$urls = self::public_parts_brand_urls();
		return empty( $urls ) ? 0 : (int) ceil( count( $urls ) / self::PAGE_SIZE );
	}

	/** Return canonical, indexable parts-brand landing URLs for navigation and sitemaps. */
	/** @return array<int,array{loc:string,label?:string}> */
	public static function parts_brand_urls( int $page ): array {
		$urls   = self::public_parts_brand_urls();
		$offset = ( max( 1, $page ) - 1 ) * self::PAGE_SIZE;
		return array_slice( $urls, $offset, self::PAGE_SIZE );
	}

/** Return replacement-parts brand hubs backed by public catalog products. */
	private static function public_parts_brand_urls(): array {
		if ( ! class_exists( 'DTB_StorefrontRouteRenderer' ) ) {
			return [];
		}
		$generation = max( 1, (int) get_option( 'dtb_sitemap_generation', 1 ) );
		$cache_key  = 'dtb_parts_brand_links_' . md5( $generation . '|catalog-schematic-hubs-v3-canonical' );
		$cached     = get_transient( $cache_key );
		if ( is_array( $cached ) ) {
			return $cached;
		}

		$brands_by_path               = [];
		$schematic_paths_by_brand_key = [];
		if ( DTB_StorefrontRouteRenderer::schematic_detail_routes_enabled() && function_exists( 'rest_do_request' ) ) {
			$response = rest_do_request( new WP_REST_Request( 'GET', '/dtb/v1/schematics' ) );
			if ( ! is_wp_error( $response ) && $response instanceof WP_REST_Response && 200 === $response->get_status() ) {
				$data  = $response->get_data();
				$items = is_array( $data ) ? (array) ( $data['items'] ?? [] ) : [];
				foreach ( $items as $item ) {
					if ( ! is_array( $item ) ) {
						continue;
					}
					$brand_id   = sanitize_key( (string) ( $item['brand']['id'] ?? '' ) );
					$brand_slug = DTB_StorefrontRouteRenderer::parts_brand_slug( $brand_id );
					$label      = sanitize_text_field( (string) ( $item['brand']['name'] ?? '' ) );
					if ( '' === $brand_slug || '' === $label ) {
						continue;
					}
					$path = '/parts/' . rawurlencode( $brand_slug );
					$brands_by_path[ $path ] = [ 'loc' => home_url( $path ), 'label' => $label ];
					if ( class_exists( 'DTB_BrandNormalizer' ) ) {
						$normalized_brand = DTB_BrandNormalizer::normalize( $label );
						$brand_key        = sanitize_key( (string) ( $normalized_brand['key'] ?? '' ) );
						if ( '' !== $brand_key ) {
							$schematic_paths_by_brand_key[ $brand_key ] = $path;
						}
					}
				}
			}
		}

		$brand_taxonomy = self::brand_taxonomy();
		if ( '' !== $brand_taxonomy && class_exists( 'DTB_CatalogProductRepository' ) && class_exists( 'DTB_BrandNormalizer' ) ) {
			$page        = 1;
			$total_pages = 1;
			$complete    = true;
			do {
				$result = DTB_CatalogProductRepository::find_ids( [
					'is_parts'      => 1,
					'page'          => $page,
					'per_page'      => self::PARTS_BRAND_SCAN_PAGE_SIZE,
					'include_total' => true,
				] );
				$product_ids = array_values( array_filter( array_map( 'absint', (array) ( $result['ids'] ?? [] ) ) ) );
				if ( empty( $product_ids ) ) {
					break;
				}

				$terms = wp_get_object_terms( $product_ids, $brand_taxonomy, [ 'fields' => 'all_with_object_id' ] );
				if ( is_wp_error( $terms ) ) {
					$complete = false;
					break;
				}
				foreach ( $terms as $term ) {
					if ( ! $term instanceof WP_Term || '' === $term->slug || '' === trim( $term->name ) ) {
						continue;
					}
					$normalized_brand = DTB_BrandNormalizer::normalize( $term->name );
					$brand_key        = sanitize_key( (string) ( $normalized_brand['key'] ?? '' ) );
					$parts_slug       = DTB_StorefrontRouteRenderer::parts_brand_slug( $brand_key );
					$path             = $schematic_paths_by_brand_key[ $brand_key ]
						?? ( '' !== $parts_slug
							? '/parts/' . rawurlencode( $parts_slug )
							: '/parts/brands/' . rawurlencode( sanitize_title( $term->slug ) ) );
					$brands_by_path[ $path ] = [
						'loc'   => home_url( $path ),
						'label' => sanitize_text_field( $term->name ),
					];
				}

				$reported_pages = max( 1, absint( $result['totalPages'] ?? 1 ) );
				if ( $reported_pages > self::PARTS_BRAND_SCAN_MAX_PAGES ) {
					$complete = false;
				}
				$total_pages = min( self::PARTS_BRAND_SCAN_MAX_PAGES, $reported_pages );
				++$page;
			} while ( $page <= $total_pages );
			if ( ! $complete ) {
				return array_values( $brands_by_path );
			}
		}

		ksort( $brands_by_path, SORT_STRING );
		$urls = array_values( $brands_by_path );
		set_transient( $cache_key, $urls, HOUR_IN_SECONDS );
		return $urls;
	}

	/**
	 * Derive canonical public routes from the same page summary used by the
	 * renderer. Multi-page schematics contribute one URL per published sheet;
	 * selector-only variants remain outside the sitemap.
	 *
	 * @return array<int,array{loc:string}>
	 */
	private static function public_schematic_urls(): array {
		if (
			! class_exists( 'DTB_StorefrontRouteRenderer' )
			|| ! DTB_StorefrontRouteRenderer::schematic_detail_routes_enabled()
			|| ! function_exists( 'rest_do_request' )
		) {
			return [];
		}

		$generation = max( 1, (int) get_option( 'dtb_sitemap_generation', 1 ) );
		$cache_key  = 'dtb_schematic_sitemap_urls_' . md5( $generation . '|brand-category-sku-routes-v6' );
		$cached     = get_transient( $cache_key );
		if ( is_array( $cached ) ) {
			return $cached;
		}

		$request  = new WP_REST_Request( 'GET', '/dtb/v1/schematics' );
		$response = rest_do_request( $request );
		if ( is_wp_error( $response ) || ! $response instanceof WP_REST_Response || 200 !== $response->get_status() ) {
			return [];
		}

		$data  = $response->get_data();
		$items = is_array( $data ) ? (array) ( $data['items'] ?? [] ) : [];
		$urls  = [];
		$seen  = [];
		foreach ( $items as $item ) {
			if ( ! is_array( $item ) ) {
				continue;
			}
			$id       = sanitize_key( (string) ( $item['id'] ?? '' ) );
			$brand_id = sanitize_key( (string) ( $item['brand']['id'] ?? '' ) );
			$route_parts = DTB_StorefrontRouteRenderer::schematic_route_parts( $brand_id, $id );
			if ( null === $route_parts ) {
				continue;
			}
			$label = sanitize_text_field( (string) ( $item['title'] ?? '' ) );
			$public_pages = array_values( array_filter( (array) ( $item['pages'] ?? [] ), 'is_array' ) );
			$destinations = 'tape-tech' === $route_parts['brand'] && '07tt' === $route_parts['tool'] && count( $public_pages ) >= 2
				? array_map( static fn( $page ) => absint( $page['page_number'] ?? 0 ), $public_pages )
				: ( count( $public_pages ) > 1 && DTB_StorefrontRouteRenderer::schematic_sheet_routes_enabled() ? array_map( static fn( $page ) => absint( $page['page_number'] ?? 0 ), $public_pages ) : [ 1 ] );
			foreach ( $destinations as $page_number ) {
				$path = DTB_StorefrontRouteRenderer::tool_parts_path( $route_parts['brand'], $route_parts['tool'], $page_number, $public_pages );
				if ( '' === $path || isset( $seen[ $path ] ) ) {
					continue;
				}
				$seen[ $path ] = true;
				$urls[] = [ 'loc' => home_url( $path ), 'label' => '' !== $label ? $label : $route_parts['tool'] ];
				if ( count( $public_pages ) <= 1 ) {
					$variant_options = array_values( array_filter( (array) ( $item['variant_options'] ?? [] ), 'is_array' ) );
					$variant_slug_counts = [];
					foreach ( $variant_options as $option ) {
						$sku = trim( (string) ( $option['sku'] ?? '' ) );
						$slug = DTB_StorefrontRouteRenderer::schematic_variant_slug( $sku );
						if ( '' !== $sku && '' !== $slug ) { $variant_slug_counts[ $slug ] = ( $variant_slug_counts[ $slug ] ?? 0 ) + 1; }
					}
					foreach ( $variant_options as $option ) {
						$sku = trim( (string) ( $option['sku'] ?? '' ) );
						$variant_slug = DTB_StorefrontRouteRenderer::schematic_variant_slug( $sku );
						if ( '' === $sku || '' === $variant_slug || 1 !== ( $variant_slug_counts[ $variant_slug ] ?? 0 ) ) { continue; }
						$variant_path = DTB_StorefrontRouteRenderer::tool_parts_path( $route_parts['brand'], $route_parts['tool'], $page_number, $public_pages, $variant_slug );
						if ( '' === $variant_path || isset( $seen[ $variant_path ] ) ) { continue; }
						$seen[ $variant_path ] = true;
						$urls[] = [ 'loc' => home_url( $variant_path ), 'label' => '' !== $label ? $label : $route_parts['tool'] ];
					}
				}
			}
		}

		set_transient( $cache_key, $urls, HOUR_IN_SECONDS );
		return $urls;
	}

	public static function brand_taxonomy(): string {
		return class_exists( 'DTB_BrandNormalizer' ) ? DTB_BrandNormalizer::taxonomy() : '';
	}

	/** @return array<int,array{loc:string,label:string}> */
	public static function brand_links(): array {
		$taxonomy = self::brand_taxonomy();
		if ( '' === $taxonomy ) {
			return [];
		}

		$terms = get_terms(
			[
				'taxonomy'   => $taxonomy,
				'hide_empty' => true,
				'number'     => self::PAGE_SIZE,
				'orderby'    => 'term_id',
				'order'      => 'ASC',
			]
		);
		if ( is_wp_error( $terms ) ) {
			return [];
		}

		$links = [];
		foreach ( $terms as $term ) {
			if ( $term instanceof WP_Term && '' !== $term->slug ) {
				$links[] = [
					'loc'   => home_url( '/products/brands/' . rawurlencode( $term->slug ) ),
					'label' => $term->name,
				];
			}
		}
		return $links;
	}

	private static function product_query( int $page, int $page_size, string $fields = 'ids' ): WP_Query {
		$tax_query = [];
		$excluded  = get_term_by( 'slug', 'exclude-from-catalog', 'product_visibility' );
		if ( $excluded instanceof WP_Term ) {
			$tax_query[] = [
				'taxonomy' => 'product_visibility',
				'field'    => 'term_taxonomy_id',
				'terms'    => [ (int) $excluded->term_taxonomy_id ],
				'operator' => 'NOT IN',
			];
		}

		$args = [
			'post_type'              => 'product',
			'post_status'            => 'publish',
			'fields'                 => $fields,
			'posts_per_page'         => max( 1, min( self::PAGE_SIZE, $page_size ) ),
			'paged'                  => max( 1, $page ),
			'orderby'                => 'ID',
			'order'                  => 'ASC',
			'ignore_sticky_posts'    => true,
			'update_post_meta_cache' => true,
			'update_post_term_cache' => false,
			'meta_query'             => [ // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_query
				'relation' => 'OR',
				[
					'key'     => '_dtb_seo_noindex',
					'compare' => 'NOT EXISTS',
				],
				[
					'key'     => '_dtb_seo_noindex',
					'value'   => '1',
					'compare' => '!=',
				],
			],
		];
		if ( ! empty( $tax_query ) ) {
			$args['tax_query'] = $tax_query; // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_tax_query
		}

		return new WP_Query( $args );
	}
}
