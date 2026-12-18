<?php
/**
 * WordPress-owned editorial guides for the React storefront.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

final class DTB_GuideContentController {
	private const POST_TYPE         = 'dtb_guide';
	private const TOPIC_TAXONOMY    = 'dtb_guide_topic';
	private const META_SEO_TITLE    = '_dtb_guide_seo_title';
	private const META_SEO_DESC     = '_dtb_guide_seo_description';
	private const META_NOINDEX      = '_dtb_guide_noindex';
	private const META_RELATED      = '_dtb_guide_related_slugs';
	private const PAGE_SIZE         = 24;
	private const MAX_RELATED       = 6;
	private const MIN_HERO_WIDTH    = 1200;
	private const MIN_HERO_HEIGHT   = 675;

	public static function register(): void {
		add_action( 'init', [ self::class, 'register_content_type' ], 10 );
		add_action( 'init', [ self::class, 'register_meta' ], 11 );
		add_action( 'add_meta_boxes_' . self::POST_TYPE, [ self::class, 'register_meta_box' ] );
		add_action( 'save_post_' . self::POST_TYPE, [ self::class, 'save_editorial_meta' ], 20, 3 );
		add_filter( 'rest_' . self::POST_TYPE . '_query', [ self::class, 'filter_rest_indexable_query' ], 10, 2 );
		add_filter( 'rest_' . self::POST_TYPE . '_collection_params', [ self::class, 'register_collection_params' ] );
		add_filter( 'rest_post_dispatch', [ self::class, 'mark_public_collection_noindex' ], 10, 3 );
		add_filter( 'rest_pre_insert_' . self::POST_TYPE, [ self::class, 'require_editorial_hero' ], 10, 2 );
		add_filter( 'rest_prepare_' . self::POST_TYPE, [ self::class, 'sanitize_public_rest_content' ], 10, 3 );
		add_filter( 'dtb_storefront_guide_route', [ self::class, 'resolve_storefront_route' ], 10, 2 );
	}

	/** @param array<string,mixed> $params @return array<string,mixed> */
	public static function register_collection_params( array $params ): array {
		$params['dtb_indexable'] = [
			'description'       => 'Limit the collection to guides allowed in the public guide index and sitemap.',
			'type'              => 'boolean',
			'default'           => false,
			'sanitize_callback' => 'rest_sanitize_boolean',
		];
		$params['dtb_topic'] = [
			'description'       => 'Filter guides by the slug of one registered guide topic.',
			'type'              => 'string',
			'sanitize_callback' => static fn( $value ): string => is_string( $value ) ? sanitize_title( substr( $value, 0, 200 ) ) : '',
			'validate_callback' => static fn( $value ): bool => is_string( $value ) && ( '' === $value || (bool) preg_match( '/^[a-z0-9-]{1,200}$/D', $value ) ),
		];
		return $params;
	}

	public static function register_content_type(): void {
		register_taxonomy(
			self::TOPIC_TAXONOMY,
			[ self::POST_TYPE ],
			[
				'labels'             => [ 'name' => 'Guide Topics', 'singular_name' => 'Guide Topic', 'search_items' => 'Search Guide Topics', 'all_items' => 'All Guide Topics', 'edit_item' => 'Edit Guide Topic', 'add_new_item' => 'Add New Guide Topic' ],
				'public'             => false,
				'publicly_queryable' => false,
				'show_ui'            => true,
				'show_admin_column'  => true,
				'show_in_rest'       => true,
				'rest_base'          => 'guide-topics',
				'hierarchical'       => true,
				'rewrite'            => false,
			]
		);

		register_post_type(
			self::POST_TYPE,
			[
				'labels' => [
					'name'                  => 'Guides',
					'singular_name'         => 'Guide',
					'menu_name'             => 'Guides',
					'add_new_item'          => 'Add New Guide',
					'edit_item'             => 'Edit Guide',
					'new_item'              => 'New Guide',
					'view_item'             => 'View Guide',
					'search_items'          => 'Search Guides',
					'not_found'             => 'No guides found.',
					'not_found_in_trash'    => 'No guides found in Trash.',
				],
				'public'                => true,
				'publicly_queryable'    => true,
				'exclude_from_search'   => true,
				'show_ui'               => true,
				'show_in_menu'          => true,
				'show_in_rest'          => true,
				'rest_base'             => 'guides',
				'rest_namespace'        => 'wp/v2',
				'has_archive'           => false,
				'rewrite'               => false,
				'query_var'             => false,
				'can_export'            => true,
				'delete_with_user'      => false,
				'capability_type'       => 'post',
				'map_meta_cap'          => true,
				'menu_icon'             => 'dashicons-media-document',
				'supports'              => [ 'title', 'editor', 'excerpt', 'thumbnail', 'author', 'revisions', 'custom-fields' ],
				'taxonomies'            => [ self::TOPIC_TAXONOMY ],
			]
		);
	}

	public static function register_meta(): void {
		$editable = static function ( $allowed, string $meta_key, int $post_id ): bool {
			unset( $allowed, $meta_key );
			return current_user_can( 'edit_post', $post_id );
		};

		register_post_meta( self::POST_TYPE, self::META_SEO_TITLE, [
			'type'              => 'string',
			'single'            => true,
			'default'           => '',
			'show_in_rest'      => true,
			'sanitize_callback' => [ self::class, 'sanitize_seo_title' ],
			'auth_callback'     => $editable,
		] );
		register_post_meta( self::POST_TYPE, self::META_SEO_DESC, [
			'type'              => 'string',
			'single'            => true,
			'default'           => '',
			'show_in_rest'      => true,
			'sanitize_callback' => [ self::class, 'sanitize_seo_description' ],
			'auth_callback'     => $editable,
		] );
		register_post_meta( self::POST_TYPE, self::META_NOINDEX, [
			'type'              => 'boolean',
			'single'            => true,
			'default'           => false,
			'show_in_rest'      => true,
			'sanitize_callback' => static fn( $value ): bool => (bool) rest_sanitize_boolean( $value ),
			'auth_callback'     => $editable,
		] );
		register_post_meta( self::POST_TYPE, self::META_RELATED, [
			'type'              => 'array',
			'single'            => true,
			'default'           => [],
			'show_in_rest'      => [ 'schema' => [ 'type' => 'array', 'items' => [ 'type' => 'string' ] ] ],
			'sanitize_callback' => [ self::class, 'sanitize_related_slugs' ],
			'auth_callback'     => $editable,
		] );
	}

	public static function sanitize_seo_title( $value ): string {
		return is_scalar( $value ) ? sanitize_text_field( substr( (string) $value, 0, 640 ) ) : '';
	}

	public static function sanitize_seo_description( $value ): string {
		return is_scalar( $value ) ? sanitize_textarea_field( substr( (string) $value, 0, 1280 ) ) : '';
	}

	/** @param mixed $value @return string[] */
	public static function sanitize_related_slugs( $value ): array {
		if ( ! is_array( $value ) ) {
			return [];
		}
		$slugs = [];
		foreach ( array_slice( $value, 0, self::MAX_RELATED ) as $slug ) {
			if ( ! is_string( $slug ) || strlen( $slug ) > 200 ) {
				continue;
			}
			$slug = sanitize_title( $slug );
			if ( '' !== $slug ) {
				$slugs[] = $slug;
			}
		}
		return array_values( array_unique( $slugs ) );
	}

	public static function register_meta_box(): void {
		add_meta_box( 'dtb-guide-search-settings', 'Search and Related Guides', [ self::class, 'render_meta_box' ], self::POST_TYPE, 'side', 'default' );
	}

	public static function render_meta_box( WP_Post $post ): void {
		wp_nonce_field( 'dtb_guide_meta_save', 'dtb_guide_meta_nonce' );
		$seo_title = get_post_meta( $post->ID, self::META_SEO_TITLE, true );
		$seo_desc  = get_post_meta( $post->ID, self::META_SEO_DESC, true );
		$noindex   = (bool) get_post_meta( $post->ID, self::META_NOINDEX, true );
		$related   = get_post_meta( $post->ID, self::META_RELATED, true );
		$related   = is_array( $related ) ? implode( "\n", $related ) : '';
		?>
		<p class="description">Every published guide needs its own original, high-quality featured hero image. Use a wide image at least <?php echo esc_html( (string) self::MIN_HERO_WIDTH ); ?> × <?php echo esc_html( (string) self::MIN_HERO_HEIGHT ); ?> pixels. A hero image cannot be shared with another guide.</p>
		<p><label for="dtb-guide-seo-title"><strong>SEO title</strong></label><input id="dtb-guide-seo-title" name="dtb_guide_meta[seo_title]" type="text" class="widefat" maxlength="160" value="<?php echo esc_attr( is_string( $seo_title ) ? $seo_title : '' ); ?>" /></p>
		<p><label for="dtb-guide-seo-description"><strong>SEO description</strong></label><textarea id="dtb-guide-seo-description" name="dtb_guide_meta[seo_description]" class="widefat" rows="4" maxlength="320"><?php echo esc_textarea( is_string( $seo_desc ) ? $seo_desc : '' ); ?></textarea></p>
		<p><label for="dtb-guide-related"><strong>Related guide slugs</strong></label><textarea id="dtb-guide-related" name="dtb_guide_meta[related_slugs]" class="widefat" rows="3" aria-describedby="dtb-guide-related-help"><?php echo esc_textarea( $related ); ?></textarea><span id="dtb-guide-related-help" class="description">One published guide slug per line; up to <?php echo esc_html( (string) self::MAX_RELATED ); ?>.</span></p>
		<p><label><input name="dtb_guide_meta[noindex]" type="checkbox" value="1" <?php checked( $noindex ); ?> /> Keep this published guide out of search results and the sitemap</label></p>
		<?php
	}

	/** Require a unique, sufficiently large featured image before REST publication. */
	public static function require_editorial_hero( $prepared_post, WP_REST_Request $request ) {
		if ( $prepared_post instanceof WP_Error ) {
			return $prepared_post;
		}

		$status = $request->get_param( 'status' );
		if ( ! is_string( $status ) || '' === $status ) {
			$status = $prepared_post instanceof WP_Post && $prepared_post->ID > 0 ? get_post_status( $prepared_post->ID ) : 'draft';
		}
		if ( 'publish' !== $status ) {
			return $prepared_post;
		}

		$attachment_id = $request->has_param( 'featured_media' )
			? absint( $request->get_param( 'featured_media' ) )
			: ( $prepared_post instanceof WP_Post && $prepared_post->ID > 0 ? absint( get_post_thumbnail_id( $prepared_post->ID ) ) : 0 );
		if ( $attachment_id < 1 || ! wp_attachment_is_image( $attachment_id ) ) {
			return new WP_Error( 'dtb_guide_hero_required', 'Set a unique featured hero image before publishing this guide.', [ 'status' => 400 ] );
		}
		$alt_text = trim( (string) get_post_meta( $attachment_id, '_wp_attachment_image_alt', true ) );
		if ( '' === $alt_text ) {
			return new WP_Error( 'dtb_guide_hero_alt_required', 'Add descriptive alt text to the featured hero image before publishing.', [ 'status' => 400 ] );
		}
		$image_source = wp_get_attachment_image_src( $attachment_id, 'full' );
		if ( ! is_array( $image_source ) || empty( $image_source[0] ) || ! wp_get_attachment_url( $attachment_id ) ) {
			return new WP_Error( 'dtb_guide_hero_unavailable', 'The featured hero image must have a public Media Library URL.', [ 'status' => 400 ] );
		}

		$metadata = wp_get_attachment_metadata( $attachment_id );
		$width    = is_array( $metadata ) ? absint( $metadata['width'] ?? 0 ) : 0;
		$height   = is_array( $metadata ) ? absint( $metadata['height'] ?? 0 ) : 0;
		if ( $width < self::MIN_HERO_WIDTH || $height < self::MIN_HERO_HEIGHT || $height < 1 || ( $width / $height ) < 1.45 || ( $width / $height ) > 2.2 ) {
			return new WP_Error( 'dtb_guide_hero_dimensions', 'The featured hero image must be a wide image at least 1200 × 675 pixels.', [ 'status' => 400 ] );
		}

		$duplicate_args = [
			'post_type'              => self::POST_TYPE,
			'post_status'            => [ 'publish', 'future', 'draft', 'pending', 'private' ],
			'posts_per_page'         => 1,
			'fields'                 => 'ids',
			'has_password'           => false,
			'no_found_rows'          => true,
			'update_post_meta_cache' => false,
			'update_post_term_cache' => false,
			'meta_query'             => [ [ 'key' => '_thumbnail_id', 'value' => (string) $attachment_id, 'compare' => '=' ] ],
		];
		if ( $prepared_post instanceof WP_Post && $prepared_post->ID > 0 ) {
			$duplicate_args['post__not_in'] = [ $prepared_post->ID ];
		}
		if ( ! empty( get_posts( $duplicate_args ) ) ) {
			return new WP_Error( 'dtb_guide_hero_not_unique', 'Choose an original hero image that is not assigned to another guide.', [ 'status' => 400 ] );
		}

		return $prepared_post;
	}

	public static function save_editorial_meta( int $post_id, WP_Post $post, bool $update ): void {
		unset( $update );
		if ( wp_is_post_revision( $post_id ) || wp_is_post_autosave( $post_id ) || 'auto-draft' === $post->post_status ) {
			return;
		}
		$nonce = isset( $_POST['dtb_guide_meta_nonce'] ) ? sanitize_text_field( wp_unslash( $_POST['dtb_guide_meta_nonce'] ) ) : '';
		if ( '' === $nonce || ! wp_verify_nonce( $nonce, 'dtb_guide_meta_save' ) || ! current_user_can( 'edit_post', $post_id ) ) {
			return;
		}
		$input = isset( $_POST['dtb_guide_meta'] ) && is_array( $_POST['dtb_guide_meta'] ) ? wp_unslash( $_POST['dtb_guide_meta'] ) : [];
		$input = wp_parse_args( $input, [ 'seo_title' => '', 'seo_description' => '', 'related_slugs' => '', 'noindex' => '' ] );
		$seo_title   = is_string( $input['seo_title'] ) ? substr( $input['seo_title'], 0, 640 ) : '';
		$seo_desc    = is_string( $input['seo_description'] ) ? substr( $input['seo_description'], 0, 1280 ) : '';
		$related_raw = is_string( $input['related_slugs'] ) ? substr( $input['related_slugs'], 0, 1200 ) : '';
		$noindex     = is_scalar( $input['noindex'] ) ? rest_sanitize_boolean( $input['noindex'] ) : false;
		update_post_meta( $post_id, self::META_SEO_TITLE, sanitize_text_field( $seo_title ) );
		update_post_meta( $post_id, self::META_SEO_DESC, sanitize_textarea_field( $seo_desc ) );
		update_post_meta( $post_id, self::META_NOINDEX, $noindex );
		$related = preg_split( '/\R/', $related_raw ) ?: [];
		update_post_meta( $post_id, self::META_RELATED, self::sanitize_related_slugs( $related ) );
	}

	/** Restrict public REST enumeration to indexable guides when requested by the storefront. */
	public static function filter_rest_indexable_query( array $args, WP_REST_Request $request ): array {
		if ( rest_sanitize_boolean( $request->get_param( 'dtb_indexable' ) ) ) {
			$args['meta_query'] = self::indexable_meta_query( $args['meta_query'] ?? [] );
		} else {
			$args['meta_query'] = self::hero_meta_query( $args['meta_query'] ?? [] );
		}
		$topic = sanitize_title( (string) $request->get_param( 'dtb_topic' ) );
		if ( '' !== $topic ) {
			$tax_query = is_array( $args['tax_query'] ?? null ) ? $args['tax_query'] : [];
			$tax_query[] = [ 'taxonomy' => self::TOPIC_TAXONOMY, 'field' => 'slug', 'terms' => [ $topic ] ];
			$args['tax_query'] = $tax_query;
		}
		return $args;
	}

	/** Sanitize editorial HTML before exposing it to public React clients. */
	public static function sanitize_public_rest_content( WP_REST_Response $response, WP_Post $post, WP_REST_Request $request ): WP_REST_Response {
		if ( 'edit' === $request->get_param( 'context' ) ) {
			return $response;
		}
		$data = $response->get_data();
		if ( is_array( $data['content'] ?? null ) && is_string( $data['content']['rendered'] ?? null ) ) {
			$data['content']['rendered'] = wp_kses_post( $data['content']['rendered'] );
		}
		if ( is_array( $data['excerpt'] ?? null ) && is_string( $data['excerpt']['rendered'] ?? null ) ) {
			$data['excerpt']['rendered'] = wp_kses_post( $data['excerpt']['rendered'] );
		}
		$response->set_data( $data );
		return $response;
	}

	/** Keep the public guide data fetchable for rendering without indexing its JSON URL. */
	public static function mark_public_collection_noindex( $response, WP_REST_Server $server, WP_REST_Request $request ) {
		unset( $server );
		if ( $response instanceof WP_REST_Response && '/wp/v2/guides' === $request->get_route() ) {
			$response->header( 'X-Robots-Tag', 'noindex, follow' );
		}
		return $response;
	}

	/** Resolve WordPress guide records for the server-rendered route layer. */
	public static function resolve_storefront_route( $route, string $path ) {
		if ( '/resource-center' === $path ) {
			return self::storefront_index_route();
		}
		if ( ! preg_match( '~^/resource-center/([a-z0-9-]+)$~D', $path, $matches ) ) {
			return $route;
		}

		$guide = self::find_published_guide( $matches[1] );
		if ( $guide instanceof WP_Post ) {
			$article = self::storefront_article_route( $guide );
			return empty( $article ) ? [ '_dtb_guide_unavailable' => true ] : $article;
		}
		if ( self::guide_slug_exists( $matches[1] ) ) {
			return [ '_dtb_guide_not_found' => true ];
		}
		return $route;
	}

	private static function guide_slug_exists( string $slug ): bool {
		$ids = get_posts( [
			'post_type'              => self::POST_TYPE,
			'post_status'            => [ 'publish', 'future', 'draft', 'pending', 'private', 'trash' ],
			'name'                   => sanitize_title( $slug ),
			'posts_per_page'         => 1,
			'fields'                 => 'ids',
			'has_password'           => false,
			'no_found_rows'          => true,
			'update_post_meta_cache' => false,
			'update_post_term_cache' => false,
		] );
		return ! empty( $ids );
	}

	public static function find_published_guide( string $slug ): ?WP_Post {
		$slug = sanitize_title( $slug );
		if ( '' === $slug ) {
			return null;
		}
		$posts = get_posts(
			[
				'post_type'              => self::POST_TYPE,
				'post_status'            => 'publish',
				'name'                   => $slug,
				'posts_per_page'         => 1,
				'has_password'           => false,
				'ignore_sticky_posts'    => true,
				'no_found_rows'          => true,
				'update_post_meta_cache' => true,
				'update_post_term_cache' => true,
			]
		);
		return isset( $posts[0] ) && $posts[0] instanceof WP_Post ? $posts[0] : null;
	}

	/** @return array<string,mixed> */
	public static function storefront_index_route(): array {
		$posts = get_posts(
			[
				'post_type'              => self::POST_TYPE,
				'post_status'            => 'publish',
				'posts_per_page'         => self::PAGE_SIZE,
				'orderby'                => [ 'date' => 'DESC', 'ID' => 'DESC' ],
				'has_password'           => false,
				'ignore_sticky_posts'    => true,
				'no_found_rows'          => true,
				'update_post_meta_cache' => true,
				'update_post_term_cache' => true,
				'meta_query'             => self::indexable_meta_query(),
			]
		);
		$links = [];
		foreach ( $posts as $post ) {
			if ( $post instanceof WP_Post ) {
				$title = trim( wp_strip_all_tags( get_the_title( $post ) ) );
				$image = self::featured_image( $post->ID );
				if ( '' !== $title && '' !== $post->post_name && '' !== $image['src'] ) {
					$links[] = '<li><a href="' . esc_url( home_url( '/resource-center/' . rawurlencode( $post->post_name ) . '/' ) ) . '">' . esc_html( $title ) . '</a></li>';
				}
			}
		}
		$content  = '<main class="dtb-home-static-fallback dtb-route-static-content dtb-guide-static-content"><nav aria-label="Breadcrumb"><ol><li><a href="' . esc_url( home_url( '/' ) ) . '">Home</a></li><li><a href="' . esc_url( home_url( '/help' ) ) . '">Help Center</a></li><li aria-current="page">Resource Center</li></ol></nav>';
		$content .= '<h1>Drywall Resource Center</h1><p>Practical guides, professional techniques, and expert insights for your tools and projects.</p>';
		$content .= empty( $links ) ? '<p>New guides are being prepared.</p>' : '<ul>' . implode( '', $links ) . '</ul>';
		$content .= '</main>';
		return [
			'title'       => 'Drywall Resource Center – Guides, Tips & Techniques | Drywall Toolbox',
			'description' => 'Practical guides, professional techniques, and expert insights for your tools and projects.',
			'canonical'   => home_url( '/resource-center/' ),
			'content'     => $content,
			'method'      => strtoupper( (string) ( $_SERVER['REQUEST_METHOD'] ?? 'GET' ) ),
			'noindex'     => false,
		];
	}

	/** @return array<string,mixed> */
	private static function storefront_article_route( WP_Post $post ): array {
		$slug        = sanitize_title( $post->post_name );
		$title       = trim( wp_strip_all_tags( get_the_title( $post ) ) );
		$seo_title_value = get_post_meta( $post->ID, self::META_SEO_TITLE, true );
		$description_value = get_post_meta( $post->ID, self::META_SEO_DESC, true );
		$seo_title = is_string( $seo_title_value ) ? trim( $seo_title_value ) : '';
		$description = is_string( $description_value ) ? trim( $description_value ) : '';
		if ( '' === $description ) {
			$description = trim( wp_strip_all_tags( get_the_excerpt( $post ) ) );
		}
		if ( '' === $description ) {
			$description = trim( wp_strip_all_tags( $post->post_content ) );
		}
		if ( '' === $description ) {
			$description = $title;
		}
		$description = self::truncate( $description, 160 );
		if ( '' === $title || '' === $description || '' === $slug ) {
			return [];
		}

		$canonical = home_url( '/resource-center/' . rawurlencode( $slug ) . '/' );
		$author_id = absint( $post->post_author );
		$author    = $author_id > 0 ? get_the_author_meta( 'display_name', $author_id ) : '';
		$image     = self::featured_image( $post->ID );
		if ( '' === $image['src'] ) {
			return [];
		}
		$body      = wp_kses_post( apply_filters( 'the_content', $post->post_content ) );
		$content   = '<main class="dtb-home-static-fallback dtb-route-static-content dtb-guide-static-content help-page help-article-page help-guide-page"><nav class="help-breadcrumbs" aria-label="Breadcrumb"><a href="' . esc_url( home_url( '/help' ) ) . '">Help Center</a><span aria-hidden="true">›</span><a href="' . esc_url( home_url( '/resource-center/' ) ) . '">Resource Center</a><span aria-hidden="true">›</span><span aria-current="page">' . esc_html( $title ) . '</span></nav>';
		$content  .= '<article class="help-guide-article"><header class="help-guide-article__header"><span class="help-section-eyebrow">Drywall Toolbox · Resource Center</span><h1>' . esc_html( $title ) . '</h1><p class="help-guide-article__excerpt">' . esc_html( $description ) . '</p><p class="help-guide-article__meta">';
		$content  .= '<time datetime="' . esc_attr( get_post_time( DATE_W3C, true, $post ) ) . '">Published ' . esc_html( get_post_time( get_option( 'date_format' ), false, $post ) ) . '</time>';
		if ( '' !== $author ) {
			$content .= ' · <span>' . esc_html( $author ) . '</span>';
		}
		$content .= '</p>';
		$content .= '<figure class="help-guide-article__hero"><img class="help-guide-article__image" src="' . esc_url( $image['src'] ) . '" alt="' . esc_attr( $image['alt'] ) . '" width="' . esc_attr( (string) $image['width'] ) . '" height="' . esc_attr( (string) $image['height'] ) . '"' . ( '' !== $image['srcset'] ? ' srcset="' . esc_attr( $image['srcset'] ) . '" sizes="100vw"' : '' ) . ' fetchpriority="high" decoding="async" /></figure>';
		$content .= '</header><div class="help-guide-article__body dtb-guide-static-content__body">' . $body . '</div>';
		$content .= self::render_related_links( $post );
		$content .= '</article></main>';

		$schema = [
			'@context'         => 'https://schema.org',
			'@type'            => 'Article',
			'headline'         => $title,
			'description'      => $description,
			'mainEntityOfPage' => [ '@type' => 'WebPage', '@id' => $canonical ],
			'datePublished'    => get_post_time( DATE_W3C, true, $post ),
			'dateModified'     => get_post_modified_time( DATE_W3C, true, $post ),
			'author'           => [ '@type' => 'Person', 'name' => '' !== $author ? $author : 'Drywall Toolbox' ],
			'publisher'        => [ '@type' => 'Organization', 'name' => 'Drywall Toolbox', 'url' => home_url( '/' ) ],
		];
		if ( '' !== $image['src'] ) {
			$schema['image'] = [ $image['src'] ];
		}
		$breadcrumb_schema = [
			'@context'        => 'https://schema.org',
			'@type'           => 'BreadcrumbList',
			'itemListElement' => [
				[ '@type' => 'ListItem', 'position' => 1, 'name' => 'Home', 'item' => home_url( '/' ) ],
				[ '@type' => 'ListItem', 'position' => 2, 'name' => 'Help Center', 'item' => home_url( '/help' ) ],
				[ '@type' => 'ListItem', 'position' => 3, 'name' => 'Resource Center', 'item' => home_url( '/resource-center/' ) ],
				[ '@type' => 'ListItem', 'position' => 4, 'name' => $title, 'item' => $canonical ],
			],
		];

		return [
			'title'       => '' !== $seo_title ? $seo_title : $title . ' | Drywall Toolbox',
			'description' => $description,
			'canonical'   => $canonical,
			'content'     => $content,
			'method'      => strtoupper( (string) ( $_SERVER['REQUEST_METHOD'] ?? 'GET' ) ),
			'noindex'     => (bool) get_post_meta( $post->ID, self::META_NOINDEX, true ),
			'image'       => $image['src'],
			'image_alt'   => $image['alt'],
			'og_type'     => 'article',
			'schema'      => [ $schema, $breadcrumb_schema ],
		];
	}

	/** @return array{src:string,srcset:string,sizes:string,alt:string,width:int,height:int} */
	private static function featured_image( int $post_id ): array {
		$attachment_id = absint( get_post_thumbnail_id( $post_id ) );
		$src_data      = $attachment_id > 0 ? wp_get_attachment_image_src( $attachment_id, 'full' ) : false;
		if ( ! is_array( $src_data ) || empty( $src_data[0] ) ) {
			return [ 'src' => '', 'srcset' => '', 'sizes' => '', 'alt' => '', 'width' => 0, 'height' => 0 ];
		}
		$metadata = wp_get_attachment_metadata( $attachment_id );
		$width    = is_array( $metadata ) ? absint( $metadata['width'] ?? 0 ) : 0;
		$height   = is_array( $metadata ) ? absint( $metadata['height'] ?? 0 ) : 0;
		if ( $width < self::MIN_HERO_WIDTH || $height < self::MIN_HERO_HEIGHT || $height < 1 || ( $width / $height ) < 1.45 || ( $width / $height ) > 2.2 ) {
			return [ 'src' => '', 'srcset' => '', 'sizes' => '', 'alt' => '', 'width' => 0, 'height' => 0 ];
		}
		$alt = trim( (string) get_post_meta( $attachment_id, '_wp_attachment_image_alt', true ) );
		if ( '' === $alt ) {
			return [ 'src' => '', 'srcset' => '', 'sizes' => '', 'alt' => '', 'width' => 0, 'height' => 0 ];
		}
		return [
			'src'    => esc_url_raw( (string) $src_data[0] ),
			'srcset' => (string) wp_get_attachment_image_srcset( $attachment_id, 'full' ),
			'sizes'  => '100vw',
			'alt'    => $alt,
			'width'  => absint( $src_data[1] ),
			'height' => absint( $src_data[2] ),
		];
	}

	private static function render_related_links( WP_Post $post ): string {
		$slugs = self::sanitize_related_slugs( get_post_meta( $post->ID, self::META_RELATED, true ) );
		if ( empty( $slugs ) ) {
			return '';
		}
		$related = get_posts(
			[
				'post_type'              => self::POST_TYPE,
				'post_status'            => 'publish',
				'post_name__in'          => $slugs,
				'posts_per_page'         => self::MAX_RELATED,
				'has_password'           => false,
				'no_found_rows'          => true,
				'update_post_meta_cache' => true,
			]
		);
		if ( empty( $related ) ) {
			return '';
		}
		$html = '<nav aria-label="Related guides"><h2>Related guides</h2><ul>';
		foreach ( $related as $item ) {
			if ( ! $item instanceof WP_Post || $item->ID === $post->ID || '' === $item->post_name || (bool) get_post_meta( $item->ID, self::META_NOINDEX, true ) ) {
				continue;
			}
			$html .= '<li><a href="' . esc_url( home_url( '/resource-center/' . rawurlencode( $item->post_name ) . '/' ) ) . '">' . esc_html( get_the_title( $item ) ) . '</a></li>';
		}
		$prefix = '<nav aria-label="Related guides"><h2>Related guides</h2><ul>';
		return $html === $prefix ? '' : $html . '</ul></nav>';
	}

	/** @param mixed $existing @return array<string,mixed> */
	private static function indexable_meta_query( $existing = [] ): array {
		$existing = self::hero_meta_query( $existing );
		$query = [ 'relation' => 'OR', [ 'key' => self::META_NOINDEX, 'compare' => 'NOT EXISTS' ], [ 'key' => self::META_NOINDEX, 'value' => '1', 'compare' => '!=' ] ];
		if ( ! is_array( $existing ) || empty( $existing ) ) {
			return $query;
		}
		return [ 'relation' => 'AND', $existing, $query ];
	}

	/** @param mixed $existing @return array<string,mixed> */
	private static function hero_meta_query( $existing = [] ): array {
		$query = [ 'key' => '_thumbnail_id', 'compare' => 'EXISTS' ];
		if ( ! is_array( $existing ) || empty( $existing ) ) {
			return [ $query ];
		}
		return [ 'relation' => 'AND', $existing, $query ];
	}

	private static function truncate( string $value, int $limit ): string {
		if ( function_exists( 'mb_strlen' ) && mb_strlen( $value ) > $limit ) {
			return rtrim( mb_substr( $value, 0, $limit - 1 ) ) . '…';
		}
		return strlen( $value ) > $limit ? rtrim( substr( $value, 0, $limit - 3 ) ) . '...' : $value;
	}
}

DTB_GuideContentController::register();
