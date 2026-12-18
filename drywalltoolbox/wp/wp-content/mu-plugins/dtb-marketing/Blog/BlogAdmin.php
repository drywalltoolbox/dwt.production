<?php
/**
 * DTB Blog custom HTML library and publishing workflow.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

if ( class_exists( 'DTB_BlogAdmin' ) ) {
	return;
}

final class DTB_BlogAdmin {
	private const PAGE = 'dtb-blog-library';
	private const MAX_HTML_BYTES = 524288;

	public static function register(): void {
		// The marketing module loads after the platform registry. Register this
		// page immediately so AdminMenuRegistry always sees it when admin_menu
		// runs, rather than depending on a later hook to populate the registry.
		self::register_menu();
		add_action( 'admin_enqueue_scripts', [ self::class, 'enqueue_assets' ] );
		add_action( 'admin_post_dtb_blog_save', [ self::class, 'save' ] );
		add_action( 'admin_post_dtb_blog_trash', [ self::class, 'trash' ] );
	}

	public static function register_menu(): void {
		if ( ! function_exists( 'dtb_register_admin_page' ) ) {
			return;
		}

		dtb_register_admin_page( [
			'library'      => 'tools',
			'slug'         => self::PAGE,
			'title'        => __( 'DTB Blog', 'drywall-toolbox' ),
			'menu_title'   => __( 'DTB Blog', 'drywall-toolbox' ),
			'capability'   => 'edit_posts',
			'callback'     => [ self::class, 'render' ],
			'position'     => 20,
			'template'     => 'tool',
			'section'      => 'Editorial',
			'menu_visible' => true,
		] );
	}

	public static function enqueue_assets( string $hook ): void {
		$page = isset( $_GET['page'] ) ? sanitize_key( wp_unslash( $_GET['page'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification.Recommended
		if ( self::PAGE !== $page ) { return; }
		wp_enqueue_media();
		wp_enqueue_script( 'jquery' );
		wp_register_style( 'dtb-blog-admin', false, [], '1.0.0' );
		wp_enqueue_style( 'dtb-blog-admin' );
		$script = <<<'JS'
(function(){
  const picker = document.querySelector('[data-dtb-blog-pick]');
  const imageId = document.querySelector('#dtb-blog-featured-id');
  const imagePreview = document.querySelector('#dtb-blog-featured-preview');
  if (picker && window.wp && wp.media) {
    picker.addEventListener('click', function(event) {
      event.preventDefault();
      const frame = wp.media({ title: 'Choose blog post card image', button: { text: 'Use image' }, library: { type: 'image' }, multiple: false });
      frame.on('select', function() {
        const item = frame.state().get('selection').first().toJSON();
        imageId.value = item.id;
        imagePreview.src = item.url;
        imagePreview.hidden = false;
        imagePreview.alt = item.alt || '';
      });
      frame.open();
    });
  }
  const content = document.querySelector('#dtb-blog-html');
  const file = document.querySelector('#dtb-blog-import');
  if (content && file) file.addEventListener('change', async function() {
    const selected = file.files && file.files[0];
    if (!selected) return;
    if (selected.size > 524288) { window.alert('The HTML file must be 512 KB or smaller.'); file.value = ''; return; }
    const source = await selected.text();
    const documentHtml = new DOMParser().parseFromString(source, 'text/html');
    documentHtml.querySelectorAll('script, iframe, object, embed, form, link, base').forEach((node) => node.remove());
    content.value = documentHtml.body ? documentHtml.body.innerHTML : source;
    content.dispatchEvent(new Event('input', { bubbles: true }));
  });
  const previewButton = document.querySelector('[data-dtb-blog-preview]');
  const preview = document.querySelector('#dtb-blog-preview');
  if (previewButton && preview && content) previewButton.addEventListener('click', function() {
    const safeShell = '<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src https://drywalltoolbox.com data:; style-src \'unsafe-inline\'; font-src https://drywalltoolbox.com"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{font:16px/1.6 system-ui,sans-serif;padding:24px;color:#15243b}img{max-width:100%;height:auto}</style></head><body>';
    preview.srcdoc = safeShell + content.value + '</body></html>';
    preview.hidden = false;
    preview.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
})();
JS;
		wp_add_inline_script( 'jquery', $script, 'after' );
		wp_add_inline_style( 'dtb-blog-admin', '.dtb-blog-wrap{max-width:1180px}.dtb-blog-grid{display:grid;grid-template-columns:minmax(0,2fr) minmax(260px,1fr);gap:24px}.dtb-blog-panel{background:#fff;border:1px solid #dcdcde;border-radius:8px;padding:20px;margin:16px 0}.dtb-blog-panel label{font-weight:600;display:block;margin:0 0 6px}.dtb-blog-panel input[type=text],.dtb-blog-panel input[type=url],.dtb-blog-panel textarea,.dtb-blog-panel select{width:100%;max-width:none}.dtb-blog-panel textarea{font-family:Consolas,monospace;min-height:420px}.dtb-blog-preview{width:100%;min-height:700px;border:1px solid #8c8f94;background:#fff}.dtb-blog-image-preview{display:block;max-width:260px;height:auto;margin:12px 0}.dtb-blog-actions{display:flex;gap:8px;align-items:center;margin:16px 0}.dtb-blog-help{color:#646970}.dtb-blog-table{width:100%}@media(max-width:900px){.dtb-blog-grid{grid-template-columns:1fr}}' );
	}

	public static function render(): void {
		if ( ! current_user_can( 'edit_posts' ) ) { wp_die( esc_html__( 'You do not have permission to manage the DTB Blog.', 'drywall-toolbox' ) ); }
		$post_id = isset( $_GET['post'] ) ? absint( $_GET['post'] ) : 0;
		$post = $post_id > 0 ? get_post( $post_id ) : null;
		if ( $post_id > 0 && ( ! $post instanceof WP_Post || 'post' !== $post->post_type || ! current_user_can( 'edit_post', $post_id ) || ! (bool) get_post_meta( $post_id, DTB_BlogContentController::META_MANAGED, true ) ) ) {
			wp_die( esc_html__( 'This blog post is unavailable or cannot be edited by your account.', 'drywall-toolbox' ) );
		}
		$editing = $post instanceof WP_Post;
		$featured_id = $editing ? absint( get_post_thumbnail_id( $post_id ) ) : 0;
		$image = $featured_id > 0 ? wp_get_attachment_image_src( $featured_id, 'medium' ) : false;
		$notice = isset( $_GET['dtb_blog_notice'] ) ? sanitize_key( wp_unslash( $_GET['dtb_blog_notice'] ) ) : '';
		?>
		<div class="wrap dtb-blog-wrap">
			<h1><?php echo esc_html( $editing ? 'Edit DTB Blog post' : 'DTB Blog' ); ?></h1>
			<p>Author and publish custom-designed blog HTML. WordPress stores the post; DTB Blog controls its public Resource Center route, SEO fields, and sitemap eligibility.</p>
			<?php self::render_notice( $notice ); ?>
			<?php if ( ! $editing && ( 'new' !== ( $_GET['action'] ?? '' ) ) ) : self::render_list(); else : self::render_editor( $post, $featured_id, is_array( $image ) ? (string) $image[0] : '' ); endif; ?>
		</div>
		<?php
	}

	private static function render_notice( string $notice ): void {
		$messages = [
			'saved' => [ 'success', 'Blog post saved.' ],
			'draft-hero' => [ 'warning', 'Blog post saved as a draft. The featured image needs descriptive alt text and dimensions of at least 1200 × 675 pixels.' ],
			'draft-heading' => [ 'warning', 'Blog post saved as a draft. Add exactly one H1 that matches the blog post title before publishing.' ],
			'error' => [ 'error', 'The blog post could not be saved. Check required fields and try again.' ],
			'trashed' => [ 'success', 'Blog post moved to Trash.' ],
		];
		if ( isset( $messages[ $notice ] ) ) {
			[ $type, $message ] = $messages[ $notice ];
			echo '<div class="notice notice-' . esc_attr( $type ) . ' is-dismissible"><p>' . esc_html( $message ) . '</p></div>';
		}
	}

	private static function render_list(): void {
		$page = max( 1, absint( $_GET['paged'] ?? 1 ) );
		$query = new WP_Query( [
			'post_type' => 'post', 'post_status' => [ 'publish', 'draft', 'pending', 'future', 'private' ],
			'posts_per_page' => 25, 'paged' => $page, 'orderby' => [ 'modified' => 'DESC', 'ID' => 'DESC' ],
			'no_found_rows' => false, 'meta_query' => [ [ 'key' => DTB_BlogContentController::META_MANAGED, 'value' => '1', 'compare' => '=' ] ],
		] );
		$url = admin_url( 'admin.php?page=' . self::PAGE );
		echo '<p><a class="page-title-action" href="' . esc_url( add_query_arg( 'action', 'new', $url ) ) . '">Create blog post</a></p>';
		echo '<div class="dtb-blog-panel"><table class="widefat striped dtb-blog-table"><thead><tr><th>Title</th><th>Status</th><th>Modified</th><th>Public URL</th><th></th></tr></thead><tbody>';
		if ( empty( $query->posts ) ) { echo '<tr><td colspan="5">No DTB Blog posts yet.</td></tr>'; }
		foreach ( $query->posts as $item ) {
			$edit = add_query_arg( [ 'action' => 'edit', 'post' => $item->ID ], $url );
			$public = 'publish' === $item->post_status ? home_url( '/resource-center/' . rawurlencode( $item->post_name ) . '/' ) : '';
			$trash = wp_nonce_url( admin_url( 'admin-post.php?action=dtb_blog_trash&post=' . $item->ID ), 'dtb_blog_trash_' . $item->ID );
			echo '<tr><td><strong><a href="' . esc_url( $edit ) . '">' . esc_html( get_the_title( $item ) ?: '(untitled)' ) . '</a></strong></td><td>' . esc_html( ucfirst( $item->post_status ) ) . '</td><td>' . esc_html( get_post_modified_time( get_option( 'date_format' ), false, $item ) ) . '</td><td>' . ( $public ? '<a href="' . esc_url( $public ) . '" target="_blank" rel="noopener">View</a>' : '—' ) . '</td><td><a href="' . esc_url( $trash ) . '" onclick="return confirm(\'Move this post to Trash?\')">Trash</a></td></tr>';
		}
		echo '</tbody></table></div>';
		if ( $query->max_num_pages > 1 ) {
			echo '<div class="tablenav"><div class="tablenav-pages">' . wp_kses_post( paginate_links( [ 'base' => add_query_arg( 'paged', '%#%', $url ), 'current' => $page, 'total' => (int) $query->max_num_pages, 'type' => 'plain' ] ) ) . '</div></div>';
		}
		wp_reset_postdata();
	}

	private static function render_editor( ?WP_Post $post, int $featured_id, string $image_url ): void {
		$id = $post instanceof WP_Post ? $post->ID : 0;
		$title = $post instanceof WP_Post ? $post->post_title : '';
		$slug = $post instanceof WP_Post ? $post->post_name : '';
		$excerpt = $post instanceof WP_Post ? $post->post_excerpt : '';
		$html = $post instanceof WP_Post ? $post->post_content : '';
		$status = $post instanceof WP_Post ? $post->post_status : 'draft';
		$seo_title = $id > 0 ? (string) get_post_meta( $id, DTB_BlogContentController::META_SEO_TITLE, true ) : '';
		$seo_desc = $id > 0 ? (string) get_post_meta( $id, DTB_BlogContentController::META_SEO_DESCRIPTION, true ) : '';
		$noindex = $id > 0 && (bool) get_post_meta( $id, DTB_BlogContentController::META_NOINDEX, true );
		?>
		<p><a href="<?php echo esc_url( admin_url( 'admin.php?page=' . self::PAGE ) ); ?>">← All DTB Blog posts</a></p>
		<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
			<input type="hidden" name="action" value="dtb_blog_save" />
			<input type="hidden" name="post_id" value="<?php echo esc_attr( (string) $id ); ?>" />
			<?php wp_nonce_field( 'dtb_blog_save_' . $id, 'dtb_blog_nonce' ); ?>
			<div class="dtb-blog-grid">
				<section class="dtb-blog-panel">
					<p><label for="dtb-blog-title">Article title</label><input id="dtb-blog-title" name="post_title" type="text" required maxlength="240" value="<?php echo esc_attr( $title ); ?>" /></p>
					<p><label for="dtb-blog-slug">URL slug</label><input id="dtb-blog-slug" name="post_name" type="text" maxlength="200" value="<?php echo esc_attr( $slug ); ?>" /><span class="dtb-blog-help">Public URL: /resource-center/{slug}/</span></p>
					<p><label for="dtb-blog-excerpt">Search and card description</label><textarea id="dtb-blog-excerpt" name="post_excerpt" rows="3" maxlength="500"><?php echo esc_textarea( $excerpt ); ?></textarea></p>
					<p><label for="dtb-blog-html">Custom blog post HTML</label><input id="dtb-blog-import" type="file" accept=".html,text/html" /><span class="dtb-blog-help">Import a local .html file or paste a blog post body. Scripts, forms, iframes, and unsafe markup are removed when saved. Use one H1 matching the blog post title.</span><textarea id="dtb-blog-html" name="post_content" required><?php echo esc_textarea( $html ); ?></textarea></p>
					<div class="dtb-blog-actions"><button type="button" class="button" data-dtb-blog-preview>Preview custom HTML</button><span class="dtb-blog-help">Preview runs in a sandbox with scripts disabled.</span></div>
					<iframe id="dtb-blog-preview" class="dtb-blog-preview" title="Custom blog post HTML preview" sandbox hidden></iframe>
				</section>
				<aside>
					<section class="dtb-blog-panel">
						<p><label for="dtb-blog-status">Publishing status</label><select id="dtb-blog-status" name="post_status"><option value="draft" <?php selected( $status, 'draft' ); ?>>Draft</option><option value="pending" <?php selected( $status, 'pending' ); ?>>Pending review</option><option value="publish" <?php selected( $status, 'publish' ); ?>>Published</option></select></p>
						<p><label>Optional featured image for Resource Center card</label><input id="dtb-blog-featured-id" name="featured_media" type="hidden" value="<?php echo esc_attr( (string) $featured_id ); ?>" /><img id="dtb-blog-featured-preview" class="dtb-blog-image-preview" src="<?php echo esc_url( $image_url ); ?>" alt="" <?php echo $image_url ? '' : 'hidden'; ?> /><button type="button" class="button" data-dtb-blog-pick>Choose image</button><span class="dtb-blog-help">If selected, the image needs descriptive alt text and dimensions of at least 1200 × 675 pixels.</span></p>
						<p><label for="dtb-blog-seo-title">SEO title</label><input id="dtb-blog-seo-title" name="seo_title" type="text" maxlength="160" value="<?php echo esc_attr( $seo_title ); ?>" /></p>
						<p><label for="dtb-blog-seo-description">SEO description</label><textarea id="dtb-blog-seo-description" name="seo_description" rows="4" maxlength="320"><?php echo esc_textarea( $seo_desc ); ?></textarea></p>
						<p><label><input name="noindex" type="checkbox" value="1" <?php checked( $noindex ); ?> /> Keep out of search and the sitemap</label></p>
						<div class="dtb-blog-actions"><button class="button button-primary" type="submit">Save blog post</button><?php if ( $id > 0 ) : ?><a class="button" href="<?php echo esc_url( home_url( '/resource-center/' . rawurlencode( $slug ) . '/' ) ); ?>" target="_blank" rel="noopener">Open public URL</a><?php endif; ?></div>
					</section>
				</aside>
			</div>
		</form>
		<?php
	}

	public static function save(): void {
		$post_id = absint( $_POST['post_id'] ?? 0 );
		$capability = $post_id > 0 ? current_user_can( 'edit_post', $post_id ) : current_user_can( 'edit_posts' );
		check_admin_referer( 'dtb_blog_save_' . $post_id, 'dtb_blog_nonce' );
		$existing = $post_id > 0 ? get_post( $post_id ) : null;
		if ( ! $capability || ( $post_id > 0 && ( ! $existing instanceof WP_Post || 'post' !== $existing->post_type || ! (bool) get_post_meta( $post_id, DTB_BlogContentController::META_MANAGED, true ) ) ) ) { wp_die( esc_html__( 'You do not have permission to edit this blog post.', 'drywall-toolbox' ) ); }
		$title = sanitize_text_field( substr( wp_unslash( (string) ( $_POST['post_title'] ?? '' ) ), 0, 240 ) );
		$slug = sanitize_title( substr( wp_unslash( (string) ( $_POST['post_name'] ?? '' ) ), 0, 200 ) );
		if ( '' === $slug ) { $slug = sanitize_title( $title ); }
		$excerpt = sanitize_textarea_field( substr( wp_unslash( (string) ( $_POST['post_excerpt'] ?? '' ) ), 0, 2000 ) );
		$raw_html = wp_unslash( (string) ( $_POST['post_content'] ?? '' ) );
		$requested_status = sanitize_key( wp_unslash( (string) ( $_POST['post_status'] ?? 'draft' ) ) );
		$featured_id = absint( $_POST['featured_media'] ?? 0 );
		if ( '' === $title || ! DTB_BlogContentController::has_valid_slug( $slug ) || strlen( $raw_html ) > self::MAX_HTML_BYTES || ! in_array( $requested_status, [ 'draft', 'pending', 'publish' ], true ) ) { self::redirect( 'error', $post_id ); }
		$content = wp_kses_post( $raw_html );
		$notice = 'saved';
		$status = $requested_status;
		if ( 'publish' === $status ) {
			$heading_ok = DTB_BlogContentController::has_valid_article_heading( $content, $title );
			$image_error = DTB_BlogContentController::validate_featured_image( $featured_id, $post_id );
			if ( ! $heading_ok || $image_error instanceof WP_Error ) {
				$status = 'draft';
				$notice = ! $heading_ok ? 'draft-heading' : 'draft-hero';
			} elseif ( ! current_user_can( 'publish_posts' ) ) {
				$status = 'pending';
			}
		}
		$postarr = [ 'post_type' => 'post', 'post_status' => $status, 'post_title' => $title, 'post_name' => $slug, 'post_excerpt' => $excerpt, 'post_content' => $content ];
		if ( $post_id > 0 ) { $postarr['ID'] = $post_id; }
		$saved_id = $post_id > 0 ? wp_update_post( wp_slash( $postarr ), true ) : wp_insert_post( wp_slash( $postarr ), true );
		if ( is_wp_error( $saved_id ) || (int) $saved_id < 1 ) { self::redirect( 'error', $post_id ); }
		$saved_id = (int) $saved_id;
		update_post_meta( $saved_id, DTB_BlogContentController::META_MANAGED, true );
		update_post_meta( $saved_id, DTB_BlogContentController::META_SEO_TITLE, sanitize_text_field( substr( wp_unslash( (string) ( $_POST['seo_title'] ?? '' ) ), 0, 640 ) ) );
		update_post_meta( $saved_id, DTB_BlogContentController::META_SEO_DESCRIPTION, sanitize_textarea_field( substr( wp_unslash( (string) ( $_POST['seo_description'] ?? '' ) ), 0, 1280 ) ) );
		update_post_meta( $saved_id, DTB_BlogContentController::META_NOINDEX, isset( $_POST['noindex'] ) && '1' === (string) $_POST['noindex'] );
		if ( $featured_id > 0 ) { set_post_thumbnail( $saved_id, $featured_id ); } else { delete_post_thumbnail( $saved_id ); }
		self::redirect( $notice, $saved_id );
	}

	public static function trash(): void {
		$post_id = absint( $_GET['post'] ?? 0 );
		check_admin_referer( 'dtb_blog_trash_' . $post_id );
		$post = get_post( $post_id );
		if ( ! $post instanceof WP_Post || 'post' !== $post->post_type || ! (bool) get_post_meta( $post_id, DTB_BlogContentController::META_MANAGED, true ) || ! current_user_can( 'delete_post', $post_id ) ) {
			wp_die( esc_html__( 'You do not have permission to trash this blog post.', 'drywall-toolbox' ) );
		}
		wp_trash_post( $post_id );
		self::redirect( 'trashed' );
	}

	private static function redirect( string $notice, int $post_id = 0 ): void {
		$url = admin_url( 'admin.php?page=' . self::PAGE );
		if ( $post_id > 0 && 'trashed' !== $notice ) { $url = add_query_arg( [ 'action' => 'edit', 'post' => $post_id ], $url ); }
		wp_safe_redirect( add_query_arg( 'dtb_blog_notice', sanitize_key( $notice ), $url ) );
		exit;
	}
}

DTB_BlogAdmin::register();
