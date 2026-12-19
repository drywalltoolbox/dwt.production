# DTB Blog integration

## Ownership and content source

WordPress native `post` records are the single durable content store. DTB Blog is the editorial authoring surface; it supports custom HTML body fragments, drafts, pending review, publication, SEO metadata, featured media, and search exclusion. It is not a second custom post type or a second copy of blog content. The legacy Guide controller remains in the repository but is no longer loaded by `dtb-marketing`; no live Guide records were present during integration planning.

## Authoring and security

The admin menu is **DTB Blog**. It hides the native Posts editor and provides a custom library UI. HTML imports are treated as source text, only the body fragment is placed in the editor, and server saves pass through `wp_kses_post`. The preview runs in a sandboxed iframe with scripts disabled. Full HTML documents, arbitrary scripts, iframes, forms, and unsafe markup are not executable content. Publishing requires a single H1 matching the post title. A featured image is optional; when supplied, it must be public, wide, and have descriptive alt text. Users without `publish_posts` can save as pending review. Every edit/trash action checks a nonce and post-level capability.

## Routes, rendering, and indexation

Published DTB Blog posts use `/resource-center/{slug}/`; the hub is `/resource-center/`. Help Center `/help` remains a separate peer route for support and self-service; a Help Center link to the Resource Center does not make it a child route. Managed native `/{year}/{month}/{slug}/` permalinks redirect to the Resource Center URL. Legacy `/help/guides/` paths redirect to their Resource Center equivalents where the matching blog post exists. Public HTML and REST output are sanitized. Article pages return canonical, metadata, BlogPosting structured data, and the configured noindex state.

The REST collection is `/wp-json/wp/v2/posts`. Query `dtb_blog=true` restricts results to DTB Blog records; `dtb_indexable=true` further restricts results to records eligible for the public listing/sitemap. For managed posts, public `content.rendered` is built from the saved custom HTML fragment and sanitized with `wp_kses_post` before it is returned. Do not sanitize WordPress's already-rendered `content.rendered` a second time: `the_content` filters can rewrite images to lazy-load placeholders, and a second KSES pass can strip the placeholder scheme and truncate the article body. This projection keeps the storefront REST response and PHP fallback route on the same complete, safe source. The registered `_dtb_blog_*` metadata is REST-visible only to users who can edit the specific post. The MCP DTB administrator can use the existing post CRUD and REST write tools; no site-wide permission expansion or new credentials are required.

The existing sitemap index uses `/sitemaps/blog-{page}.xml` as its single Blog sitemap family. It lists every published, managed, non-noindex post at its canonical Resource Center URL; featured images are not an indexing requirement. Changes to managed-post fields, featured media, status, or deletion invalidate the sitemap cache. WordPress posts outside DTB Blog are excluded from this feed.

## Frontend contract

The React Resource Center uses the same `/wp/v2/posts` source through `frontend/src/api/blog.js`. Listing requests use both query flags; article requests include noindex posts so preview/editorial state is not accidentally presented as indexable. Public article routes remain client-rendered after PHP emits its route metadata and static fallback content. The frontend build and production publish remain owned by the site's Git production workflow.

## Deployment and verification record

Backend PHP changes are deployed by MCP DTB with managed-file backups and exact-path readback. Verify `/resource-center/`, one published article route, the posts REST collection, and `/sitemaps/blog-1.xml` after deployment. No sample article is created as a deployment fixture.
