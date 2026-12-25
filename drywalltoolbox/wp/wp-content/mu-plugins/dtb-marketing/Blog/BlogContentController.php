<?php
/**
 * DTB Blog public and editorial contracts.
 *
 * WordPress Posts remain the content store. The DTB Blog admin surface owns
 * editorial management; the public storefront, REST API, and sitemap project
 * the same managed records.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

if ( class_exists( 'DTB_BlogContentController', false ) ) {
	DTB_BlogContentController::register();
	return;
}

final class DTB_BlogContentController {
	public const META_MANAGED = '_dtb_blog_managed';
	public const META_SEO_TITLE = '_dtb_blog_seo_title';
	public const META_SEO_DESCRIPTION = '_dtb_blog_seo_description';
	public const META_NOINDEX = '_dtb_blog_noindex';
	private const RESOURCE_CENTER_DESCRIPTION = 'Browse drywall tool schematics, project calculators, manufacturer catalogues, and practical guides to identify parts and plan finishing work.';
	private const MIN_HERO_WIDTH = 1200;
	private const MIN_HERO_HEIGHT = 675;
	private const PAGE_SIZE = 1000;

	public static function register(): void {
		add_filter( 'register_post_type_args', [ self::class, 'hide_native_post_editor' ], 20, 2 );
		add_action( 'init', [ self::class, 'register_meta' ], 15 );
		add_filter( 'rest_post_collection_params', [ self::class, 'register_collection_params' ] );
		add_filter( 'rest_post_query', [ self::class, 'filter_rest_query' ], 10, 2 );
		add_filter( 'rest_pre_insert_post', [ self::class, 'validate_rest_publish' ], 10, 2 );
		add_filter( 'rest_prepare_post', [ self::class, 'sanitize_public_rest_content' ], 10, 3 );
		add_filter( 'rest_post_dispatch', [ self::class, 'mark_collection_noindex' ], 10, 3 );
		add_filter( 'dtb_storefront_blog_route', [ self::class, 'resolve_storefront_route' ], 10, 2 );
		add_filter( 'post_link', [ self::class, 'filter_post_link' ], 10, 3 );
		add_action( 'template_redirect', [ self::class, 'redirect_managed_post_permalink' ], 1 );
	}

	/** Keep authoring in DTB Blog while preserving the native Posts REST API. */
	public static function hide_native_post_editor( array $args, string $post_type ): array {
		if ( 'post' === $post_type ) {
			$args['show_ui'] = false;
			$args['show_in_menu'] = false;
			$args['show_in_admin_bar'] = false;
		}
		return $args;
	}

	public static function register_meta(): void {
		$editable = static function ( $allowed, string $meta_key, int $post_id ): bool {
			unset( $allowed, $meta_key );
			return current_user_can( 'edit_post', $post_id );
		};
		$definitions = [
			self::META_MANAGED => [ 'type' => 'boolean', 'default' => false, 'sanitize_callback' => static fn( $value ): bool => (bool) rest_sanitize_boolean( $value ) ],
			self::META_SEO_TITLE => [ 'type' => 'string', 'default' => '', 'sanitize_callback' => static fn( $value ): string => is_scalar( $value ) ? sanitize_text_field( substr( (string) $value, 0, 640 ) ) : '' ],
			self::META_SEO_DESCRIPTION => [ 'type' => 'string', 'default' => '', 'sanitize_callback' => static fn( $value ): string => is_scalar( $value ) ? sanitize_textarea_field( substr( (string) $value, 0, 1280 ) ) : '' ],
			self::META_NOINDEX => [ 'type' => 'boolean', 'default' => false, 'sanitize_callback' => static fn( $value ): bool => (bool) rest_sanitize_boolean( $value ) ],
		];
		foreach ( $definitions as $key => $definition ) {
			register_post_meta( 'post', $key, [
				'type'              => $definition['type'],
				'single'            => true,
				'default'           => $definition['default'],
				'show_in_rest'      => true,
				'sanitize_callback' => $definition['sanitize_callback'],
				'auth_callback'     => $editable,
			] );
		}
	}

	public static function register_collection_params( array $params ): array {
		$params['dtb_blog'] = [ 'type' => 'boolean', 'default' => false, 'sanitize_callback' => 'rest_sanitize_boolean', 'description' => 'Limit results to posts managed by DTB Blog.' ];
		$params['dtb_indexable'] = [ 'type' => 'boolean', 'default' => false, 'sanitize_callback' => 'rest_sanitize_boolean', 'description' => 'Limit results to published DTB Blog posts eligible for search and the sitemap.' ];
		return $params;
	}

	public static function filter_rest_query( array $args, WP_REST_Request $request ): array {
		if ( ! rest_sanitize_boolean( $request->get_param( 'dtb_blog' ) ) && ! rest_sanitize_boolean( $request->get_param( 'dtb_indexable' ) ) ) {
			return $args;
		}
		$clauses = [];
		if ( is_array( $args['meta_query'] ?? null ) && ! empty( $args['meta_query'] ) ) { $clauses[] = $args['meta_query']; }
		$clauses[] = [ 'key' => self::META_MANAGED, 'value' => '1', 'compare' => '=' ];
		if ( rest_sanitize_boolean( $request->get_param( 'dtb_indexable' ) ) ) {
			$args['post_status'] = 'publish';
			$clauses[] = [ 'relation' => 'OR', [ 'key' => self::META_NOINDEX, 'compare' => 'NOT EXISTS' ], [ 'key' => self::META_NOINDEX, 'value' => '1', 'compare' => '!=' ] ];
		}
		$args['meta_query'] = array_merge( [ 'relation' => 'AND' ], $clauses );
		return $args;
	}

	/** Protect MCP/REST publication as well as the custom admin workflow. */
	public static function validate_rest_publish( $prepared_post, WP_REST_Request $request ) {
		if ( $prepared_post instanceof WP_Error || ! is_object( $prepared_post ) ) {
			return $prepared_post;
		}
		// WP_REST_Posts_Controller::prepare_item_for_database() returns a stdClass
		// containing only fields supplied by the request (and ID on updates).
		// Resolve omitted update fields from the existing post so a status-only
		// publish request cannot bypass the managed Blog publication contract.
		$post_id = isset( $prepared_post->ID ) ? absint( $prepared_post->ID ) : 0;
		$existing = $post_id > 0 ? get_post( $post_id ) : null;
		$meta = $request->get_param( 'meta' );
		$managed = is_array( $meta ) && array_key_exists( self::META_MANAGED, $meta )
			? rest_sanitize_boolean( $meta[ self::META_MANAGED ] )
			: ( $post_id > 0 && (bool) get_post_meta( $post_id, self::META_MANAGED, true ) );
		if ( ! $managed ) {
			return $prepared_post;
		}
		$status = $request->get_param( 'status' );
		if ( ! is_string( $status ) || '' === $status ) {
			$status = $post_id > 0 ? get_post_status( $post_id ) : 'draft';
		}
		if ( ! in_array( $status, [ 'publish', 'future' ], true ) ) {
			return $prepared_post;
		}
		$title = isset( $prepared_post->post_title ) ? (string) $prepared_post->post_title : ( $existing instanceof WP_Post ? $existing->post_title : '' );
		$content = isset( $prepared_post->post_content ) ? (string) $prepared_post->post_content : ( $existing instanceof WP_Post ? $existing->post_content : '' );
		$slug = isset( $prepared_post->post_name ) ? (string) $prepared_post->post_name : ( $existing instanceof WP_Post ? $existing->post_name : '' );
		if ( ! self::has_valid_slug( $slug ) ) {
			return new WP_Error( 'dtb_blog_slug_invalid', 'A published DTB Blog post needs a lowercase URL slug containing letters, numbers, and hyphens.', [ 'status' => 400 ] );
		}
		if ( ! self::has_valid_article_heading( $content, $title ) ) {
			return new WP_Error( 'dtb_blog_heading_required', 'A public DTB Blog post must contain exactly one H1 matching its post title.', [ 'status' => 400 ] );
		}
		$attachment_id = $request->has_param( 'featured_media' ) ? absint( $request->get_param( 'featured_media' ) ) : ( $post_id > 0 ? absint( get_post_thumbnail_id( $post_id ) ) : 0 );
		return self::validate_featured_image( $attachment_id, $post_id ) ?? $prepared_post;
	}

	public static function has_valid_article_heading( string $html, string $title ): bool {
		$matches = [];
		if ( 1 !== preg_match_all( '/<h1\b[^>]*>(.*?)<\/h1\s*>/is', wp_kses_post( $html ), $matches ) || '' === trim( wp_strip_all_tags( $matches[1][0] ?? '' ) ) ) {
			return false;
		}
		$heading = html_entity_decode( wp_strip_all_tags( $matches[1][0] ), ENT_QUOTES | ENT_HTML5, get_bloginfo( 'charset' ) ?: 'UTF-8' );
		$heading = trim( preg_replace( '/\s+/u', ' ', $heading ) ?? '' );
		$expected = trim( preg_replace( '/\s+/u', ' ', wp_strip_all_tags( $title ) ) ?? '' );
		return '' !== $expected && hash_equals( $expected, $heading );
	}

	public static function has_valid_slug( string $slug ): bool {
		return 1 === preg_match( '/^[a-z0-9]+(?:-[a-z0-9]+)*$/D', $slug );
	}

	public static function validate_featured_image( int $attachment_id, int $exclude_post_id = 0 ): ?WP_Error {
		unset( $exclude_post_id );
		if ( 0 === $attachment_id ) {
			return null;
		}
		if ( $attachment_id < 1 || ! wp_attachment_is_image( $attachment_id ) ) {
			return new WP_Error( 'dtb_blog_hero_required', 'Select a featured image before publishing this article.', [ 'status' => 400 ] );
		}
		$alt = trim( (string) get_post_meta( $attachment_id, '_wp_attachment_image_alt', true ) );
		$source = wp_get_attachment_image_src( $attachment_id, 'full' );
		$meta = wp_get_attachment_metadata( $attachment_id );
		$width = is_array( $meta ) ? absint( $meta['width'] ?? 0 ) : 0;
		$height = is_array( $meta ) ? absint( $meta['height'] ?? 0 ) : 0;
		if ( '' === $alt || ! is_array( $source ) || empty( $source[0] ) || ! wp_get_attachment_url( $attachment_id ) || $width < self::MIN_HERO_WIDTH || $height < self::MIN_HERO_HEIGHT || $height < 1 || ( $width / $height ) < 1.45 || ( $width / $height ) > 2.2 ) {
			return new WP_Error( 'dtb_blog_hero_invalid', 'The featured image needs descriptive alt text and dimensions of at least 1200 × 675 pixels in a wide format.', [ 'status' => 400 ] );
		}
		return null;
	}

	public static function sanitize_public_rest_content( WP_REST_Response $response, WP_Post $post, WP_REST_Request $request ): WP_REST_Response {
		if ( 'edit' === $request->get_param( 'context' ) || ! (bool) get_post_meta( $post->ID, self::META_MANAGED, true ) ) {
			return $response;
		}
		$data = $response->get_data();
		if ( is_array( $data['content'] ?? null ) && is_string( $data['content']['rendered'] ?? null ) ) {
			// Project the stored custom HTML directly. WordPress's rendered field has
			// already passed through the_content filters; SiteGround's lazy-image
			// filter can replace image sources with data-URI placeholders, which a
			// second KSES pass mangles and can truncate for the storefront consumer.
			$data['content']['rendered'] = self::public_article_content( $post );
		}
		$response->set_data( $data );
		return $response;
	}

	/** Return the sanitized saved HTML fragment used by all public Blog projections. */
	private static function public_article_content( WP_Post $post ): string {
		return wp_kses_post( $post->post_content );
	}

	public static function mark_collection_noindex( $response, WP_REST_Server $server, WP_REST_Request $request ) {
		unset( $server );
		if ( $response instanceof WP_REST_Response && '/wp/v2/posts' === $request->get_route() ) {
			$response->header( 'X-Robots-Tag', 'noindex, follow' );
		}
		return $response;
	}

	public static function filter_post_link( string $link, WP_Post $post, bool $leavename ): string {
		unset( $leavename );
		return (bool) get_post_meta( $post->ID, self::META_MANAGED, true ) ? home_url( '/resource-center/' . rawurlencode( $post->post_name ) . '/' ) : $link;
	}

	public static function redirect_managed_post_permalink(): void {
		if ( is_singular( 'post' ) ) {
			$post = get_queried_object();
			if ( $post instanceof WP_Post && (bool) get_post_meta( $post->ID, self::META_MANAGED, true ) ) {
				wp_safe_redirect( home_url( '/resource-center/' . rawurlencode( $post->post_name ) . '/' ), 301, 'DTB Blog canonical URL' );
				exit;
			}
		}
	}

	public static function find_published_article( string $slug ): ?WP_Post {
		$slug = sanitize_title( $slug );
		if ( '' === $slug ) { return null; }
		$posts = get_posts( [ 'post_type' => 'post', 'post_status' => 'publish', 'name' => $slug, 'posts_per_page' => 1, 'has_password' => false, 'no_found_rows' => true, 'meta_query' => [ [ 'key' => self::META_MANAGED, 'value' => '1', 'compare' => '=' ] ] ] );
		return isset( $posts[0] ) && $posts[0] instanceof WP_Post ? $posts[0] : null;
	}

	public static function is_managed_slug( string $slug ): bool {
		$posts = get_posts( [ 'post_type' => 'post', 'post_status' => [ 'publish', 'future', 'draft', 'pending', 'private', 'trash' ], 'name' => sanitize_title( $slug ), 'posts_per_page' => 1, 'fields' => 'ids', 'has_password' => false, 'no_found_rows' => true, 'meta_query' => [ [ 'key' => self::META_MANAGED, 'value' => '1', 'compare' => '=' ] ] ] );
		return ! empty( $posts );
	}

	public static function resolve_storefront_route( $route, string $path ) {
		if ( '/resource-center' === $path ) { return self::index_route(); }
		if ( ! preg_match( '~^/resource-center/([a-z0-9-]+)$~D', $path, $matches ) ) { return $route; }
		$post = self::find_published_article( $matches[1] );
		if ( $post instanceof WP_Post ) { return self::article_route( $post ); }
		return self::is_managed_slug( $matches[1] ) ? [ '_dtb_blog_not_found' => true ] : $route;
	}

	private static function index_route(): array {
		$posts = get_posts( [
			'post_type' => 'post', 'post_status' => 'publish', 'posts_per_page' => self::PAGE_SIZE,
			'orderby' => [ 'date' => 'DESC', 'ID' => 'DESC' ], 'has_password' => false, 'no_found_rows' => true,
			'update_post_meta_cache' => true, 'update_post_term_cache' => false,
			'meta_query' => [ 'relation' => 'AND', [ 'key' => self::META_MANAGED, 'value' => '1', 'compare' => '=' ], [ 'relation' => 'OR', [ 'key' => self::META_NOINDEX, 'compare' => 'NOT EXISTS' ], [ 'key' => self::META_NOINDEX, 'value' => '1', 'compare' => '!=' ] ] ],
		] );
		$links = [];
		foreach ( $posts as $post ) {
			$image = self::featured_image( $post->ID );
			if ( '' !== $post->post_name ) {
				$links[] = '<li><a href="' . esc_url( home_url( '/resource-center/' . rawurlencode( $post->post_name ) . '/' ) ) . '">' . esc_html( get_the_title( $post ) ) . '</a></li>';
			}
		}
		$content = '<main class="dtb-home-static-fallback dtb-route-static-content"><nav aria-label="Breadcrumb"><ol><li><a href="' . esc_url( home_url( '/' ) ) . '">Home</a></li><li><a href="' . esc_url( home_url( '/help' ) ) . '">Help Center</a></li><li aria-current="page">Resource Center</li></ol></nav><h1>Drywall Resource Center</h1><p>' . esc_html( self::RESOURCE_CENTER_DESCRIPTION ) . '</p>' . ( $links ? '<ul>' . implode( '', $links ) . '</ul>' : '<p>New blog posts are being prepared.</p>' ) . '</main>';
		return [ 'title' => 'Drywall Resource Center – Articles, Tips & Techniques | Drywall Toolbox', 'description' => self::RESOURCE_CENTER_DESCRIPTION, 'canonical' => home_url( '/resource-center/' ), 'content' => $content, 'method' => strtoupper( (string) ( $_SERVER['REQUEST_METHOD'] ?? 'GET' ) ), 'noindex' => false ];
	}

	private static function article_route( WP_Post $post ): array {
		$title = trim( wp_strip_all_tags( get_the_title( $post ) ) );
		$seo_title = (string) get_post_meta( $post->ID, self::META_SEO_TITLE, true );
		$description = (string) get_post_meta( $post->ID, self::META_SEO_DESCRIPTION, true );
		if ( '' === $description ) { $description = trim( wp_strip_all_tags( get_the_excerpt( $post ) ) ); }
		if ( '' === $description ) { $description = self::truncate( wp_strip_all_tags( $post->post_content ), 160 ); }
		if ( '' === $description ) { $description = $title; }
		$image = self::featured_image( $post->ID );
		if ( '' === $title ) { return [ '_dtb_blog_unavailable' => true ]; }
		$canonical = home_url( '/resource-center/' . rawurlencode( $post->post_name ) . '/' );
		$body = self::public_article_content( $post );
		$content = '<main class="dtb-home-static-fallback dtb-route-static-content"><nav class="help-breadcrumbs" aria-label="Breadcrumb"><a href="' . esc_url( home_url( '/help' ) ) . '">Help Center</a><span aria-hidden="true">›</span><a href="' . esc_url( home_url( '/resource-center/' ) ) . '">Resource Center</a><span aria-hidden="true">›</span><span aria-current="page">' . esc_html( $title ) . '</span></nav><div class="dtb-blog-custom-html">' . $body . '</div></main>';
		$schema = [ '@context' => 'https://schema.org', '@type' => 'BlogPosting', 'headline' => $title, 'description' => $description, 'mainEntityOfPage' => [ '@type' => 'WebPage', '@id' => $canonical ], 'datePublished' => get_post_time( DATE_W3C, true, $post ), 'dateModified' => get_post_modified_time( DATE_W3C, true, $post ), 'author' => [ '@type' => 'Person', 'name' => get_the_author_meta( 'display_name', (int) $post->post_author ) ?: 'Drywall Toolbox' ], 'publisher' => [ '@type' => 'Organization', 'name' => 'Drywall Toolbox', 'url' => home_url( '/' ) ] ];
		if ( '' !== $image['src'] ) { $schema['image'] = [ $image['src'] ]; }
		return [ 'title' => '' !== $seo_title ? $seo_title : $title . ' | Drywall Toolbox', 'description' => self::truncate( $description, 160 ), 'canonical' => $canonical, 'content' => $content, 'method' => strtoupper( (string) ( $_SERVER['REQUEST_METHOD'] ?? 'GET' ) ), 'noindex' => (bool) get_post_meta( $post->ID, self::META_NOINDEX, true ), 'image' => $image['src'], 'image_alt' => $image['alt'], 'og_type' => 'article', 'schema' => [ $schema ] ];
	}

	private static function featured_image( int $post_id ): array {
		$id = absint( get_post_thumbnail_id( $post_id ) );
		$src = $id > 0 ? wp_get_attachment_image_src( $id, 'full' ) : false;
		$meta = $id > 0 ? wp_get_attachment_metadata( $id ) : false;
		$alt = $id > 0 ? trim( (string) get_post_meta( $id, '_wp_attachment_image_alt', true ) ) : '';
		$width = is_array( $meta ) ? absint( $meta['width'] ?? 0 ) : 0;
		$height = is_array( $meta ) ? absint( $meta['height'] ?? 0 ) : 0;
		if ( ! is_array( $src ) || empty( $src[0] ) || '' === $alt || $width < self::MIN_HERO_WIDTH || $height < self::MIN_HERO_HEIGHT || $height < 1 || ( $width / $height ) < 1.45 || ( $width / $height ) > 2.2 ) {
			return [ 'src' => '', 'alt' => '' ];
		}
		return [ 'src' => esc_url_raw( (string) $src[0] ), 'alt' => $alt ];
	}

	private static function truncate( string $value, int $limit ): string {
		if ( function_exists( 'mb_strlen' ) && mb_strlen( $value ) > $limit ) { return rtrim( mb_substr( $value, 0, $limit - 1 ) ) . '…'; }
		return strlen( $value ) > $limit ? rtrim( substr( $value, 0, $limit - 3 ) ) . '...' : $value;
	}
}

DTB_BlogContentController::register();
