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
	public const PAGE_SIZE = 1000;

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
			'/help/guides'      => 'help-guides',
			'/help/guides/automatic-taper-setup' => 'help-guide-automatic-taper-setup',
			'/help/guides/find-a-replacement-part' => 'help-guide-find-a-replacement-part',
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
			if ( preg_match( '~^/help/guides/([a-z0-9-]+)$~D', $path, $matches ) && self::guide_record_exists( $matches[1] ) ) {
				continue;
			}
			$urls[] = [ 'loc' => home_url( $path ) ];
		}
		return $urls;
	}

	public static function guide_pages(): int {
		if ( ! post_type_exists( 'dtb_guide' ) ) {
			return 0;
		}
		$query = new WP_Query(
			[
				'post_type'      => 'dtb_guide',
				'post_status'    => 'publish',
				'posts_per_page' => 1,
				'fields'         => 'ids',
				'has_password'   => false,
				'meta_query'     => self::guide_indexable_meta_query(),
			]
		);
		return 0 === (int) $query->found_posts ? 0 : (int) ceil( (int) $query->found_posts / self::PAGE_SIZE );
	}

	/** @return array<int,array{loc:string,lastmod:string}> */
	public static function guide_urls( int $page ): array {
		if ( ! post_type_exists( 'dtb_guide' ) ) {
			return [];
		}
		$query = new WP_Query(
			[
				'post_type'              => 'dtb_guide',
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
				'meta_query'             => self::guide_indexable_meta_query(),
			]
		);
		$urls = [];
		foreach ( $query->posts as $post ) {
			if ( ! $post instanceof WP_Post || '' === $post->post_name ) {
				continue;
			}
			$urls[] = [
				'loc'     => home_url( '/help/guides/' . rawurlencode( $post->post_name ) ),
				'lastmod' => get_post_modified_time( DATE_W3C, true, $post ),
			];
		}
		return $urls;
	}

	private static function guide_record_exists( string $slug ): bool {
		$posts = get_posts(
			[
				'post_type'              => 'dtb_guide',
				'post_status'            => [ 'publish', 'future', 'draft', 'pending', 'private', 'trash' ],
				'name'                   => sanitize_title( $slug ),
				'posts_per_page'         => 1,
				'fields'                 => 'ids',
				'has_password'           => false,
				'no_found_rows'          => true,
				'update_post_meta_cache' => false,
				'update_post_term_cache' => false,
			]
		);
		return ! empty( $posts );
	}

	/** @return array<string,mixed> */
	private static function guide_indexable_meta_query(): array {
		return [
			'relation' => 'OR',
			[ 'key' => '_dtb_guide_noindex', 'compare' => 'NOT EXISTS' ],
			[ 'key' => '_dtb_guide_noindex', 'value' => '1', 'compare' => '!=' ],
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

	/** Return schematic-backed replacement-parts brand hubs. */
	private static function public_parts_brand_urls(): array {
		if (
			! class_exists( 'DTB_StorefrontRouteRenderer' )
			|| ! DTB_StorefrontRouteRenderer::schematic_detail_routes_enabled()
			|| ! function_exists( 'rest_do_request' )
		) {
			return [];
		}
		$generation = max( 1, (int) get_option( 'dtb_sitemap_generation', 1 ) );
		$cache_key  = 'dtb_parts_brand_links_' . md5( $generation . '|schematic-hubs-v1' );
		$cached     = get_transient( $cache_key );
		if ( is_array( $cached ) ) {
			return $cached;
		}

		$response = rest_do_request( new WP_REST_Request( 'GET', '/dtb/v1/schematics' ) );
		if ( is_wp_error( $response ) || ! $response instanceof WP_REST_Response || 200 !== $response->get_status() ) {
			return [];
		}
		$data = $response->get_data();
		$items = is_array( $data ) ? (array) ( $data['items'] ?? [] ) : [];
		$brands = [];
		foreach ( $items as $item ) {
			if ( ! is_array( $item ) ) {
				continue;
			}
			$brand_id = sanitize_key( (string) ( $item['brand']['id'] ?? '' ) );
			$brand_slug = DTB_StorefrontRouteRenderer::parts_brand_slug( $brand_id );
			$label = sanitize_text_field( (string) ( $item['brand']['name'] ?? '' ) );
			if ( '' === $brand_slug || '' === $label || isset( $brands[ $brand_slug ] ) ) {
				continue;
			}
			$brands[ $brand_slug ] = [ 'loc' => home_url( '/parts/' . rawurlencode( $brand_slug ) ), 'label' => $label ];
		}
		$urls = array_values( $brands );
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
		$cache_key  = 'dtb_schematic_sitemap_urls_' . md5( $generation . '|dedicated-tool-parts-v3' );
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
