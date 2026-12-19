<?php
/**
 * DTB Blog custom HTML library and publishing workflow.
 *
 * @package drywall-toolbox
 */

defined( 'ABSPATH' ) || exit;

if ( class_exists( 'DTB_BlogAdmin', false ) ) {
	DTB_BlogAdmin::register();
	return;
}

final class DTB_BlogAdmin {
	private const PAGE = 'dtb-blog-library';
	private const MAX_HTML_BYTES = 524288;
	private const MAX_INLINE_IMAGE_COUNT = 12;
	private const MAX_INLINE_IMAGE_BYTES = 524288;

	public static function register(): void {
		// Match the DTB Tool Library contract: register page metadata during init,
		// before AdminMenuRegistry builds menus at admin_menu priority 20.
		add_action( 'init', [ self::class, 'register_menu' ], 15 );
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
		wp_enqueue_script( 'media-views' );
		wp_register_style( 'dtb-blog-admin', false, [], '1.0.0' );
		wp_enqueue_style( 'dtb-blog-admin' );
		$script = <<<'JS'
(function(){
function initializeDtbBlogControls(){
  const picker = document.querySelector('[data-dtb-blog-pick]');
  const imageId = document.querySelector('#dtb-blog-featured-id');
  const imageAlt = document.querySelector('#dtb-blog-featured-alt');
  const imagePreview = document.querySelector('#dtb-blog-featured-preview');
  const imageStatus = document.querySelector('#dtb-blog-image-status');
  if (picker) {
    picker.addEventListener('click', function(event) {
      event.preventDefault();
      if (!window.wp || typeof wp.media !== 'function') {
        if (imageStatus) imageStatus.textContent = 'The WordPress media library did not load. Refresh this page and try again.';
        return;
      }
      const frame = wp.media({ title: 'Choose blog post card image', button: { text: 'Use image' }, library: { type: 'image' }, multiple: false });
      frame.on('select', function() {
        const selected = frame.state().get('selection').first();
        if (!selected) return;
        const item = selected.toJSON();
        if (!imageId || !imageAlt || !imagePreview || !item.id || !item.url) return;
        imageId.value = String(item.id);
        imageAlt.value = item.alt || '';
        imagePreview.src = item.url;
        imagePreview.hidden = false;
        imagePreview.alt = item.alt || '';
        if (imageStatus) imageStatus.textContent = 'Featured image selected.';
      });
      frame.open();
    });
  }
  const content = document.querySelector('#dtb-blog-html');
  const file = document.querySelector('#dtb-blog-import');
  const importStatus = document.querySelector('#dtb-blog-import-status');
  if (content && file) file.addEventListener('change', function() {
    const selected = file.files && file.files[0];
    if (!selected) return;
    if (selected.size > 524288) { window.alert('The HTML file must be 512 KB or smaller.'); file.value = ''; return; }
    const reader = new FileReader();
    if (importStatus) importStatus.textContent = 'Reading HTML file…';
    reader.onload = function() {
      try {
        const source = String(reader.result || '');
        const documentHtml = new DOMParser().parseFromString(source, 'text/html');
        documentHtml.querySelectorAll('script, iframe, object, embed, form, link, base').forEach((node) => node.remove());
        const hadInlineStyles = documentHtml.querySelectorAll('style').length > 0;
        documentHtml.querySelectorAll('style').forEach((node) => node.remove());
        content.value = documentHtml.body ? documentHtml.body.innerHTML : source;
        content.dispatchEvent(new Event('input', { bubbles: true }));
        if (importStatus) importStatus.textContent = hadInlineStyles
          ? 'HTML imported. Inline CSS is removed; use the storefront DTB Blog article design system. Embedded images are added to the WordPress Media Library when saved. Review before saving.'
          : 'HTML imported. Embedded images are added to the WordPress Media Library when saved. Review before saving.';
      } catch (error) {
        if (importStatus) importStatus.textContent = 'Could not read this HTML file. Try another .html file or paste the content.';
      }
    };
    reader.onerror = function() {
      if (importStatus) importStatus.textContent = 'Could not read this HTML file. Try another .html file or paste the content.';
    };
    reader.readAsText(selected);
  });
  const previewButton = document.querySelector('[data-dtb-blog-preview]');
  const preview = document.querySelector('#dtb-blog-preview');
  const previewStatus = document.querySelector('#dtb-blog-preview-status');
  if (previewButton && preview && content) previewButton.addEventListener('click', function() {
    try {
      const safeShell = `<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src https://drywalltoolbox.com data:; style-src 'unsafe-inline'; font-src https://drywalltoolbox.com"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{font:16px/1.6 system-ui,sans-serif;padding:24px;color:#15243b}img{max-width:100%;height:auto}</style></head><body>`;
      preview.srcdoc = safeShell + content.value + '</body></html>';
      preview.hidden = false;
      if (previewStatus) previewStatus.textContent = 'Preview updated below. Scripts remain disabled.';
      preview.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (error) {
      if (previewStatus) previewStatus.textContent = 'The preview could not be rendered. Check the HTML and try again.';
    }
  });
}
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initializeDtbBlogControls, { once: true });
} else {
  initializeDtbBlogControls();
}
})();
JS;
		wp_add_inline_script( 'media-views', $script, 'after' );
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
			'inline-image' => [ 'error', 'The post was not saved because an embedded image is invalid or could not be added to the WordPress Media Library. Replace it with a supported PNG, JPEG, or WebP image and try again.' ],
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
					<p><label for="dtb-blog-html">Custom blog post HTML</label><input id="dtb-blog-import" type="file" accept=".html,text/html" /><span id="dtb-blog-import-status" class="dtb-blog-help" role="status" aria-live="polite">Import a local .html file or paste a blog post body. Scripts, forms, iframes, and unsafe markup are removed when saved. Use one H1 matching the blog post title.</span><textarea id="dtb-blog-html" name="post_content" required><?php echo esc_textarea( $html ); ?></textarea></p>
					<div class="dtb-blog-actions"><button type="button" class="button" data-dtb-blog-preview>Preview custom HTML</button><span id="dtb-blog-preview-status" class="dtb-blog-help" role="status" aria-live="polite">Preview runs in a sandbox with scripts disabled.</span></div>
					<iframe id="dtb-blog-preview" class="dtb-blog-preview" title="Custom blog post HTML preview" sandbox hidden></iframe>
				</section>
				<aside>
					<section class="dtb-blog-panel">
						<p><label for="dtb-blog-status">Publishing status</label><select id="dtb-blog-status" name="post_status"><option value="draft" <?php selected( $status, 'draft' ); ?>>Draft</option><option value="pending" <?php selected( $status, 'pending' ); ?>>Pending review</option><option value="publish" <?php selected( $status, 'publish' ); ?>>Published</option></select></p>
						<p><label>Optional featured image for Resource Center card</label><input id="dtb-blog-featured-id" name="featured_media" type="hidden" value="<?php echo esc_attr( (string) $featured_id ); ?>" /><img id="dtb-blog-featured-preview" class="dtb-blog-image-preview" src="<?php echo esc_url( $image_url ); ?>" alt="" <?php echo $image_url ? '' : 'hidden'; ?> /><button type="button" class="button" data-dtb-blog-pick>Choose image</button><span id="dtb-blog-image-status" class="dtb-blog-help" role="status" aria-live="polite">If selected, the image needs descriptive alt text and dimensions of at least 1200 × 675 pixels.</span><label for="dtb-blog-featured-alt">Featured image alt text</label><input id="dtb-blog-featured-alt" name="featured_image_alt" type="text" maxlength="500" value="<?php echo esc_attr( $featured_id > 0 ? (string) get_post_meta( $featured_id, '_wp_attachment_image_alt', true ) : '' ); ?>" /><span class="dtb-blog-help">Saved to this image’s WordPress media alt text. Required when publishing with a featured image.</span></p>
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
		$featured_alt = sanitize_text_field( substr( wp_unslash( (string) ( $_POST['featured_image_alt'] ?? '' ) ), 0, 500 ) );
		if ( '' === $title || ! DTB_BlogContentController::has_valid_slug( $slug ) || strlen( $raw_html ) > self::MAX_HTML_BYTES || ! in_array( $requested_status, [ 'draft', 'pending', 'publish' ], true ) ) { self::redirect( 'error', $post_id ); }
		if ( $featured_id > 0 ) {
			if ( ! wp_attachment_is_image( $featured_id ) || ! current_user_can( 'edit_post', $featured_id ) ) { self::redirect( 'error', $post_id ); }
			update_post_meta( $featured_id, '_wp_attachment_image_alt', $featured_alt );
			if ( $featured_alt !== (string) get_post_meta( $featured_id, '_wp_attachment_image_alt', true ) ) { self::redirect( 'error', $post_id ); }
		}
		$prepared_images = self::prepare_inline_images( $raw_html );
		if ( is_wp_error( $prepared_images ) ) { self::redirect( 'inline-image', $post_id ); }
		$content = wp_kses_post( $prepared_images['content'] );
		$inline_image_ids = $prepared_images['attachment_ids'];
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
		if ( is_wp_error( $saved_id ) || (int) $saved_id < 1 ) {
			self::delete_inline_images( $inline_image_ids );
			self::redirect( 'error', $post_id );
		}
		$saved_id = (int) $saved_id;
		foreach ( $inline_image_ids as $attachment_id ) {
			wp_update_post( [ 'ID' => $attachment_id, 'post_parent' => $saved_id ] );
		}
		update_post_meta( $saved_id, DTB_BlogContentController::META_MANAGED, true );
		update_post_meta( $saved_id, DTB_BlogContentController::META_SEO_TITLE, sanitize_text_field( substr( wp_unslash( (string) ( $_POST['seo_title'] ?? '' ) ), 0, 640 ) ) );
		update_post_meta( $saved_id, DTB_BlogContentController::META_SEO_DESCRIPTION, sanitize_textarea_field( substr( wp_unslash( (string) ( $_POST['seo_description'] ?? '' ) ), 0, 1280 ) ) );
		update_post_meta( $saved_id, DTB_BlogContentController::META_NOINDEX, isset( $_POST['noindex'] ) && '1' === (string) $_POST['noindex'] );
		if ( $featured_id > 0 ) { set_post_thumbnail( $saved_id, $featured_id ); } else { delete_post_thumbnail( $saved_id ); }
		self::redirect( $notice, $saved_id );
	}

	/** Move small, explicitly supported data-URI images into the Media Library before KSES strips their scheme. */
	private static function prepare_inline_images( string $html ): array|WP_Error {
		$attachment_ids = [];
		$image_count = 0;
		$failure = false;
		$prepared = preg_replace_callback(
			'~<img\b[^>]*>~is',
			static function ( array $tag_match ) use ( &$attachment_ids, &$image_count, &$failure ): string {
				$tag = $tag_match[0];
				if ( ! preg_match( '~\bsrc\s*=\s*(["\'])\s*(data:image/(png|jpeg|jpg|webp);base64,([a-z0-9+/=\r\n]+))\1~i', $tag, $source_match ) ) {
					return $tag;
				}
				if ( $failure || ++$image_count > self::MAX_INLINE_IMAGE_COUNT ) {
					$failure = true;
					return $tag;
				}

				$bytes = base64_decode( preg_replace( '/\s+/', '', $source_match[4] ), true );
				if ( ! is_string( $bytes ) || '' === $bytes || strlen( $bytes ) > self::MAX_INLINE_IMAGE_BYTES ) {
					$failure = true;
					return $tag;
				}

				$expected_mime = 'jpg' === strtolower( $source_match[3] ) ? 'image/jpeg' : 'image/' . strtolower( $source_match[3] );
				$image_info = @getimagesizefromstring( $bytes ); // phpcs:ignore WordPress.PHP.NoSilencedErrors.Discouraged
				if ( ! is_array( $image_info ) || empty( $image_info['mime'] ) || $expected_mime !== $image_info['mime'] ) {
					$failure = true;
					return $tag;
				}

				$extension = 'image/webp' === $expected_mime ? 'webp' : ( 'image/png' === $expected_mime ? 'png' : 'jpg' );
				$upload = wp_upload_bits( 'dtb-blog-inline-' . wp_generate_uuid4() . '.' . $extension, null, $bytes );
				if ( ! is_array( $upload ) || ! empty( $upload['error'] ) || empty( $upload['file'] ) || empty( $upload['url'] ) ) {
					$failure = true;
					return $tag;
				}

				$attachment_id = wp_insert_attachment(
					[ 'post_mime_type' => $expected_mime, 'post_title' => 'DTB Blog inline image', 'post_status' => 'inherit' ],
					$upload['file'],
					0,
					true
				);
				if ( is_wp_error( $attachment_id ) || (int) $attachment_id < 1 ) {
					wp_delete_file( $upload['file'] );
					$failure = true;
					return $tag;
				}

				$attachment_id = (int) $attachment_id;
				$attachment_ids[] = $attachment_id;
				$metadata = wp_generate_attachment_metadata( $attachment_id, $upload['file'] );
				if ( is_array( $metadata ) ) { wp_update_attachment_metadata( $attachment_id, $metadata ); }
				if ( preg_match( '~\balt\s*=\s*(["\'])(.*?)\1~is', $tag, $alt_match ) ) {
					update_post_meta( $attachment_id, '_wp_attachment_image_alt', sanitize_text_field( html_entity_decode( $alt_match[2], ENT_QUOTES | ENT_HTML5, 'UTF-8' ) ) );
				}

				$url = wp_get_attachment_url( $attachment_id );
				if ( ! is_string( $url ) || '' === $url ) {
					$failure = true;
					return $tag;
				}
				return str_replace( $source_match[0], 'src=' . $source_match[1] . esc_url( $url ) . $source_match[1], $tag );
			},
			$html
		);

		if ( ! is_string( $prepared ) || $failure ) {
			self::delete_inline_images( $attachment_ids );
			return new WP_Error( 'dtb_blog_inline_image_invalid', 'An embedded article image could not be saved.' );
		}

		return [ 'content' => $prepared, 'attachment_ids' => $attachment_ids ];
	}

	/** Remove attachments created by a failed post save. */
	private static function delete_inline_images( array $attachment_ids ): void {
		foreach ( $attachment_ids as $attachment_id ) {
			wp_delete_attachment( absint( $attachment_id ), true );
		}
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
