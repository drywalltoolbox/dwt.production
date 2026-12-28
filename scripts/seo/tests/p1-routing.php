<?php
/** Verify public static sitemap URLs without a WordPress installation. */
define( 'ABSPATH', __DIR__ . '/' );
function home_url( $path ) { return 'https://example.test' . $path; }
function sanitize_title( $value ) { return $value; }
function get_posts( $args ) { return []; }
require __DIR__ . '/../../../drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapUrlRepository.php';
$urls = array_column( DTB_SitemapUrlRepository::static_urls(), 'loc' );
if ( 1 !== count( array_keys( $urls, 'https://example.test/catalogues', true ) ) || in_array( 'https://example.test/catalogues/', $urls, true ) ) {
    throw new RuntimeException( 'Catalogue sitemap URL must use the no-slash canonical exactly once.' );
}
echo "Catalogue sitemap contract passed.\n";
