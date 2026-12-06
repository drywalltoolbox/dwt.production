# Guides publishing integration

## Authority and request flow

WordPress is the editorial source of truth for Guides. The `dtb_guide` custom
post type is registered by `dtb-marketing`, with its standard public read API
at `/wp-json/wp/v2/guides`. Guide topics use the `dtb_guide_topic` taxonomy.
WordPress owns publication status, editorial body, excerpt, featured media,
author, dates, taxonomy, and guide SEO/indexing metadata.

The React storefront owns the visual presentation and client navigation. It
uses the central same-origin API client to read published guides and renders
the sanitized article body inside the existing Guides & Resources surface.
The PHP route renderer reads the same WordPress record before the application
shell and emits the article HTML, canonical metadata, Open Graph metadata,
robots policy, and Article/BreadcrumbList JSON-LD in the initial document.
This preserves the current PHP/WordPress deployment topology; it does not add
a Node runtime or a second backend-for-frontend.

## Public route and indexing behavior

- `/help/guides` renders a bounded set of published, indexable guide links.
- `/help/guides/{slug}` resolves the slug against a published `dtb_guide`.
  Unknown slugs return 404. A known but unpublished guide slug also returns
  404, including when a legacy route manifest entry shares that slug.
- Password-protected and non-published guides are not included in public REST
  collection results or the sitemap.
- The `_dtb_guide_noindex` editor setting keeps a published guide out of the
  indexable collection and sitemap and emits `noindex, follow` on its route.
- The canonical `/sitemap.xml` remains the sole sitemap authority. Eligible
  published guides are emitted in bounded `/sitemaps/guides-{page}.xml`
  children. Guide saves and deletions invalidate the current sitemap cache
  generation.
- Search metadata and related-guide references are registered post meta.
  Public REST responses expose the registered fields; mutation remains behind
  WordPress post capabilities. Public editorial HTML is sanitized with the
  WordPress post-content allowlist.

## Editorial workflow

Editors create a Guide in WP Admin, set its title, body, excerpt, topic,
featured image and descriptive alt text, and optionally set SEO
title/description, noindex, and related guide slugs. Each article must use its
own original hero image; sharing a featured image between guides is rejected.
The image must be a landscape image of at least 1200 × 675 pixels, with a
1.45–2.2 aspect ratio and non-empty alt text. The REST publication boundary
rejects missing, reused, undersized, incorrectly proportioned, or inaccessible
featured images. The public guide collection omits records without qualifying
hero media, and the route renderer does not emit an article page without it.
Use ordinary WordPress Media Library attachments and responsive image sizes;
do not embed data-URI image payloads or a standalone page shell in the body.

The React Help Center uses its distinct generated hero asset for each bundled
article. For WordPress guides, `featured_media` is the per-article image
authority. The frontend validates that it has a public URL, descriptive alt
text, and qualifying dimensions; it does not substitute a category thumbnail
or generic image.

### Generated editorial hero assets

These new, topic-specific hero images are stored as source PNGs and optimized
through `frontend/scripts/responsive-hero-media.json` into responsive WebP
variants. The first two are wired to current static routes and their article
cards. The other four are prepared for the supplied article package and remain
source material until those articles are imported into WordPress.

| Article | Source image |
| --- | --- |
| Automatic taper setup and care | `frontend/src/assets/media/help/articles/automatic-taper-setup-and-care.webp` |
| Replacement part identification | `frontend/src/assets/media/help/articles/replacement-part-identification.webp` |
| Drywall finish levels 0–5 | `frontend/src/assets/media/help/articles/drywall-finish-levels-0-5.webp` |
| Cleaning an automatic drywall taper | `frontend/src/assets/media/help/articles/clean-automatic-drywall-taper.webp` |
| Taping drywall joints | `frontend/src/assets/media/help/articles/tape-drywall-joints.webp` |
| Diagnosing drywall tape failure | `frontend/src/assets/media/help/articles/diagnose-drywall-tape-failure.webp` |

The supplied HTML articles are source material only. They have not been
imported or published, and the live site currently has no published standard
posts or REST-enabled Guides content type. Before import, extract embedded
images into normal Media Library assets, attach the corresponding generated
hero listed above to each Guide, add its descriptive alt text, review article
HTML for correctness and safe markup, and preserve attribution.

## Release and verification boundary

The PHP module and frontend route rewrite must be released as a compatible
change. The PHP renderer and sitemap live under the WordPress MU-plugin source;
React and Apache routing are part of the frontend build. Production frontend
publishing follows the guarded manual production workflow and its backup and
approval requirements. Do not enable guide production URLs until both sides
of the route contract are deployed. Verify the live REST schema, guide index,
published article initial HTML, metadata/schema, missing/unpublished 404,
and sitemap add/remove behavior after deployment.

This integration is additive to the legacy static guide routes. Migrate and
review existing static articles into WordPress before removing their route
manifest entries or React components.
