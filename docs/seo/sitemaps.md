# DTB Sitemap Service

## Ownership

DTB MU Plugins own sitemap routing, URL selection, XML rendering, cache invalidation, and the sitemap contract exposed to crawlers. The React storefront owns customer-facing route shapes. WordPress and WooCommerce remain the systems of record for published products and taxonomies.

The canonical public entry point is:

`/sitemap.xml`

The service disables the WordPress core sitemap provider to prevent duplicate sitemap authority.

There is no separately generated frontend sitemap. Production WordPress owns
the only sitemap authority. The staging React surface shares production data
but remains noindex and does not publish or advertise a staging sitemap.

## Sitemap topology

### Public content route tree

```text
/
├── /help                           Help Center (support and self-service)
│   ├── ?view=faqs                 FAQ interaction state; noindex, not sitemap
│   └── ?view=search               Search state; noindex, not sitemap
└── /resource-center/              Resource Center (learning and tool library)
    └── /{blog-slug}/              Published managed DTB Blog article

Resource Center links to these existing peer routes (they do not become nested
URLs under /resource-center/):
  /parts                            Tool schematics and replacement parts
  /calculators                      Project calculators
  /catalogues/                      Manufacturer product catalogues
```

Help Center and Resource Center are peer destinations with distinct purposes.
Help Center is for FAQs, order and service assistance, and contacting support.
Resource Center is the broader learning and tool library; blog articles are one
part of it. Article breadcrumbs and canonical URLs begin at the Resource Center
root. The URL tree above describes public navigation; the XML sitemap remains a
flat set of canonical URLs partitioned into bounded child sitemaps.

The index emits only child sitemaps that currently contain eligible URLs:

- `/sitemaps/static-1.xml`
- `/sitemaps/blog-{page}.xml` when published, managed DTB Blog posts are eligible for indexing
- `/sitemaps/products-{page}.xml`
- `/sitemaps/product-variants-{page}.xml` for published, uniquely routable child variations with an authoritative SKU
- `/sitemaps/product-categories-{page}.xml`
- `/sitemaps/product-brand-categories-{page}.xml` when eligible brand/category product combinations exist
- `/sitemaps/parts-brands-{page}.xml` when published replacement-part brands have eligible catalog records
- `/sitemaps/schematics-{page}.xml` when public schematic detail routes are enabled and eligible routes exist
- `/sitemaps/brands-{page}.xml` when a supported brand taxonomy is registered

Each child is bounded to 1,000 records. Product, variation, and taxonomy pagination is deterministic by record ID or term ID; schematic URLs are derived from the public schematic projection and sliced into bounded pages.

## Canonical storefront routes

The service maps records to the active React route contract:

- Products: `/products/{product-slug}`
- Product variations: `/products/{product-slug}/{sku-slug}` when a published child SKU maps to exactly one variation under an indexable parent
- Product variations: `/products/{product-slug}/{sku-slug}` when the published child SKU maps to exactly one variation under an indexable parent
- Product categories: `/category/{term-slug}`
- Brands: `/products/brands/{term-slug}`
- Brand/category product landing pages: `/products/brands/{brand-slug}/{category-slug}` when the published, visible catalog contains matching products; the route has distinct server-rendered content, a self-canonical, a brand/category breadcrumb, and a sitemap entry. Legacy `/products/brands/{brand-slug}/categories/{category-slug}` and `/category/{category-slug}?brand={brand-slug}` links permanently redirect to this clean route when the URL contains only that single brand filter and optional tracking parameters.
- Replacement-part brand landing routes: `/parts/brands/{brand-slug}` are indexable when published replacement parts exist for the brand and are included in the parts-brand sitemap
- Replacement-parts brand hubs: `/parts/{brand}-parts`
- Replacement-parts category hubs: `/parts/{brand}-parts/{category}` as crawlable navigation state, parent-canonical and not a sitemap landing
- Schematic families: `/parts/{brand}-parts/{category}/{tool}-parts` when the published schematic has one public page
- Multi-page schematics: `/parts/{brand}-parts/{category}/{tool}-parts/{page-label}` with one self-canonical URL per published sheet; the page label comes from the authoritative schematic page record, or the unique official SKU when the sheet represents a distinct SKU
- Single-page schematic options: `/parts/{brand}-parts/{category}/{tool}-parts/{sku-slug}` when a published option has a unique official SKU
- 07TT taper body and taper head retain their established separate URLs: `/parts/tapetech-parts/tapetech-taper-body-parts` and `/parts/tapetech-parts/tapetech-taper-header-parts`
- Static routes: the explicit public allowlist in `DTB_SitemapUrlRepository::static_routes()`, excluding `/catalogues` while its no-slash request redirects instead of returning 200
- Help Center: `/help` is the standalone customer support and self-service hub.
- Resource Center: `/resource-center/` is a separate editorial landing page. Published, managed, non-password-protected DTB Blog posts that are not marked noindex use `/resource-center/{slug}/`. Help Center may link to Resource Center, but it is not a parent route or breadcrumb level. See `docs/marketing/blog/dtb-blog-integration.md`.

Legacy schematic-brand overview URLs of the form `/parts?schematic_brand={brand}` permanently redirect to the matching canonical replacement-parts brand landing. Legacy schematic detail URLs redirect to the current brand/category/tool route. Multi-page schematic sheets use clean, self-canonical sheet paths. A schematic option with an official SKU uses its SKU slug as the final path segment, with no `/variant/` marker, and is included in the schematic sitemap only when the route resolves unambiguously against the published schematic record. Old `/variant/{sku-slug}` and `?variant=` links redirect to that clean path after the option is verified against the public schematic record. Category-filter query states remain navigation state and are not emitted as indexable landing URLs. Other catalog filters remain crawlable with `noindex,follow` so crawlers can follow their links without indexing duplicate result sets.

Production Apache routes the homepage and indexable public content paths
through the WordPress front controller before serving the React shell. The
platform route renderer supplies route-specific title, description, canonical,
and useful initial HTML from the versioned `storefront-public-routes.json`
build artifact. That artifact contains editorial copy only; it does not own
catalog records.
Product and taxonomy detail pages are rendered from published WooCommerce
products and active product taxonomies. `/products` includes a bounded catalog
directory generated from the same eligible products and taxonomies used by the
sitemap, so those canonical URLs have crawlable internal links without adding
a second sitemap or catalog authority. React hydrates the same route for
interactive filtering and commerce behavior.

The homepage initial HTML includes its primary heading and ordinary links to
the product, parts, schematic, and repair surfaces from the route manifest. It
also links to a bounded sample of 12 eligible products and up to 18 non-empty
product categories and brands, selected from the same WooCommerce records and
canonical route conventions as the sitemap. This gives crawlers direct paths
into the catalog without turning the homepage into an unbounded product list.

If the public manifest or shell is unavailable, the renderer returns a
temporary server error instead of serving a misleading homepage response. A
confirmed missing or empty product/taxonomy route returns 404; an upstream
catalog request failure remains temporary and is not reclassified as missing.

Customer, checkout, cart, order, account, tracking, preview, operator, and redirect-alias routes remain excluded. Clean SKU variation routes are included only under the product eligibility rules below.

## Product eligibility

Only published WooCommerce products intended for indexing are included. Parent products are excluded when assigned the WooCommerce `exclude-from-catalog` visibility term or when the DTB SEO flag `_dtb_seo_noindex` is enabled.

Published child variations with a non-empty SKU receive `/products/{parent-slug}/{sku-slug}` only when SKU slug resolution is unique within the parent, the parent is indexable, and the parent’s canonical remains the family route. The parent detail page links directly to these child routes; each child route displays the matching variation and emits self-canonical Product data. Variations without a usable unique SKU remain selectable on the family page and are not separate sitemap URLs. Only no-slash product routes are canonical. Trailing-slash detail URLs permanently redirect to the no-slash form. Legacy `/product/{slug}` requests permanently redirect to `/products/{slug}`. Old `/products/{slug}/variations/{id}` and query `?variant={id}` requests redirect to the clean SKU route after the published child is confirmed to belong to that parent. Redirect-only paths are never emitted in the sitemap.

Known historical `/products/{old-slug}` paths may redirect directly to a renamed product only when an explicit alias maps to its current slug and the published target still matches the recorded SKU or MPN. Unknown aliases, missing targets, or identifier mismatches remain 404s. These compatibility paths are not sitemap entries.

Product and variation sitemap cache invalidation is tied to product and variation saves, SKU changes, visibility changes, and product SEO metadata changes.

## Help Center and Resource Center eligibility

`/help` and `/resource-center/` are distinct static sitemap entries. `/help`
owns FAQs, order and service assistance, and contact links; `/resource-center/`
is the broader learning and tool library, linking to the existing schematics,
calculator, and catalogue routes as well as its editorial library. These links
do not create nested URL paths. Published, managed DTB Blog posts are emitted at
`/resource-center/{slug}/` only when they are not password-protected or marked
noindex. Drafts, unmanaged WordPress posts, and excluded posts are omitted.
Legacy `/help/guides/` links are compatibility redirects into the Resource
Center and are not separate sitemap destinations. Resource Center breadcrumbs
start at Home and proceed directly to Resource Center; Help Center is a related
destination, not an ancestor.

## Brand taxonomy detection

The repository detects the first registered taxonomy in this allowlist:

1. `product_brand`
2. `pwb-brand`
3. `pa_brand`

No arbitrary taxonomy name is accepted from a request.

## Routing and rewrite lifecycle

The service registers explicit WordPress rewrite rules for the index and paginated child files. A versioned option (`dtb_sitemap_rewrite_version`) causes one soft rewrite flush after a route-contract deployment. Rewrite rules are not flushed on every request.

Because the public document root is a React SPA while WordPress core lives under `/wp/`, the canonical Apache routing sources also contain explicit internal bridges:

- `^sitemap\.xml$` → `wp/index.php?dtb_sitemap=index`
- `^sitemaps/...\.xml$` → `wp/index.php?dtb_sitemap=...`

These rules must execute before the generic missing-static-asset `.xml` 404
guard. `frontend/scripts/assert-build-routing.cjs` enforces that ordering for
production builds. This keeps the MU-plugin service authoritative while making
its public XML endpoints reachable through the storefront document root.

Unknown sitemap types and out-of-range pages return HTTP 404 with an XML error body.

## Security and response policy

Sitemap endpoints are intentionally public read-only resources. They expose only published public URLs and accept no writable fields.

Generated URLs are:

- created from `home_url()` so staging and production domains/mount paths remain environment-owned;
- restricted to HTTP or HTTPS;
- validated against the configured home host;
- XML escaped before output.

Responses include XML content type, ETag support, shared-cache directives, `Vary: Accept-Encoding`, and `X-Robots-Tag: noindex, follow` for the sitemap documents themselves.

## Cache and invalidation

Generated XML is cached in WordPress transients for one hour. Cache keys include:

- the configured site URL;
- sitemap type;
- page number;
- sitemap generation.

The generation option (`dtb_sitemap_generation`) is advanced once per request when a relevant product or taxonomy mutation occurs. Old generations expire naturally without unbounded delete scans.

The full Cache Tools workflow clears WordPress transient storage and therefore removes generated sitemap XML. Product and operations caches remain separate authorities.

## Robots integration

The WordPress virtual `robots.txt` filter removes duplicate `Sitemap:` declarations and appends the environment-derived `/sitemap.xml` URL.

The production React robots source permits the exact public, read-only
`/wp-json/dtb/v1/design/config` resource used to render published storefront
tokens and `/wp-json/dtb/v1/schematics`, which supplies published schematic
pages and their callouts to the React viewer. Managed Blog content is consumed
by the read-only `/wp-json/wp/v2/posts` endpoint, which is explicitly allowed
through the broader REST crawl disallow so crawlers can discover the feed when
rendering the Resource Center. The Blog controller is configured to mark that
REST response noindex; confirm the header against production because Blog hook
activation is a separate runtime verification item. The REST endpoint itself
is never a sitemap URL.
These public data responses are
marked `X-Robots-Tag: noindex, follow`; the broader `/wp-json/` disallow remains
in place for cart, account, session, and operator routes. Other public REST
resources are not opened to crawlers without a rendering need and an explicit
review of their response data.

Client-side account, cart, checkout, order, repair/return/support status, preview,
and error routes emit `noindex, follow` through the shared frontend SEO policy.
They remain crawlable so search engines can read that directive; robots.txt is
not used as an index-removal mechanism or as access control. The application
shell defaults to `noindex, follow`, while the server route renderer explicitly
sets indexable metadata for its allowlisted public route, product, taxonomy,
brand, and schematic documents.

The React build also contains `frontend/public/robots.txt`. Index-enabled
production builds emit the root sitemap declaration. Staging builds emit
`Allow: /` so authorized tools such as Semrush can crawl the staging surface,
but emit no staging sitemap declaration. A physical `robots.txt` takes
precedence over WordPress virtual robots output.

A `robots.txt` served from `/staging/robots.txt` is not the origin-level
robots authority; standard crawler policy is read from `/robots.txt` at the
origin root. The root policy therefore does not disallow the staging mount.
Staging index protection instead uses the React `noindex, nofollow` head policy
and the canonical Apache `X-Robots-Tag: noindex, nofollow` response header. This
allows crawling for audits without allowing search indexing.

For Semrush Site Audit on staging, verify ownership in Semrush and enable its
restriction-bypass option so SiteAuditBot may audit the environment despite
robots and robots-meta/header restrictions. Use an explicit staging crawl URL;
do not publish or submit a staging sitemap.

## Staging contract

The staging mount is `https://drywalltoolbox.com/staging/`. It shares the
production WordPress/WooCommerce runtime but is not a canonical search surface.
Its build permits crawling, its Apache responses emit
`X-Robots-Tag: noindex, nofollow`, and it does not advertise a sitemap. The only
canonical sitemap entry point remains `https://drywalltoolbox.com/sitemap.xml`.

## Admin diagnostics

The DTB SEO Tools sitemap status view checks the same canonical `/sitemap.xml` entry point exposed to crawlers. Admin diagnostics must not introduce alternate sitemap authorities such as `/sitemap_index.xml` or `/wp-sitemap.xml`.

## Route audit contract

The sitemap is an allowlist, not a mirror of every React Router route. The current indexable route families are:

- `/`
- `/products`
- `/products/brands`
- `/products/brands/{brand-slug}`
- `/products/brands/{brand-slug}/{category-slug}` for each non-empty, publicly visible brand/category intersection
- `/products/{product-slug}`
- `/parts`
- `/parts/{brand}-parts`
- `/parts/{brand}-parts/{category}` (crawlable navigation state; parent-canonical and not a sitemap landing)
- `/parts/{brand}-parts/{category}/{tool}-parts` for single-page schematic families
- `/parts/{brand}-parts/{category}/{tool}-parts/{page-label-or-sku}` for each distinct public sheet or uniquely routable SKU option, after the matching frontend route release
- `/category/{term-slug}`
- `/catalogues`
- `/repairs`
- `/repairs/packages`
- `/help`
- `/resource-center/`
- `/resource-center/{slug}/` for published, managed, indexable DTB Blog posts
- `/calculators`
- `/shipping-policy`
- `/return-policy`
- `/policies`
- `/terms-of-service`
- `/privacy-policy`
- `/contact`

The following route families are deliberately outside the sitemap contract even when they exist in React Router:

- noncanonical filter combinations, including sorting, search, pagination controls, and multi-facet states on brand/category landing routes; these remain navigation states, are not sitemap entries, and follow the route's query noindex/canonical policy;
- non-SKU product options and `?variant=` states; legacy SKU query states redirect to their clean route;
- `/catalogues/{slug}` manufacturer flipbook views, which are noindex because they expose image-based publisher catalogues with little unique searchable text; the indexable `/catalogues` landing page links users to the viewers and directly to shopable brand pages;
- legacy `/product/{slug}` requests and `/products/{slug}/variations/{id}` links, which redirect to canonical product URLs and are never sitemap entries;
- repair, return, support, order, and tracking status URLs;
- repair intake (`/repairs/start`) and return request portal (`/returns`), which are noindex transactional workflows;
- cart and checkout routes;
- login, registration, password reset, dashboard, account, settings, rewards, and redirect aliases;
- preview and explicit error routes; unmatched paths return 404 and are not sitemap entries.

## Deployment validation

After deploying staging or production:

1. Visit production `/sitemap.xml` and confirm HTTP 200 with a `<sitemapindex>` document.
2. Open every child listed by the index and confirm HTTP 200 with `<urlset>`.
3. Confirm every sitemap URL remains on `https://drywalltoolbox.com/` and never uses the staging mount.
4. Confirm private and utility routes are absent.
5. Confirm product URLs use `/products/{slug}` and qualifying variation URLs use `/products/{slug}/{sku-slug}`, both resolving through the storefront.
5d. Confirm every published schematic page has exactly one clean route, a self-canonical, one sitemap entry, and a crawlable internal link from its replacement-parts brand/category landing; multi-page sheet URLs must not use `?page=` or `?variant=`. SKU options use a final SKU path segment without `/variant/` only when that slug resolves uniquely.
5a. Inspect raw HTML before JavaScript for route-specific metadata and useful content on static, product, brand, and category pages.
5b. Confirm `/products` contains internal links to eligible product and taxonomy URLs from the canonical catalog source.
5c. Confirm the homepage's initial HTML contains one main heading and ordinary links to products, categories, brands, parts, and repairs before React runs.
6. Confirm products carrying `_dtb_seo_noindex = 1` are absent from product sitemaps.
7. Confirm WooCommerce `exclude-from-search` products are absent.
8. Confirm only uniquely routable published SKU variations are present in `product-variants` sitemaps, and legacy `/product/{slug}`, `/products/{slug}/variations/{id}`, and `?variant={id}` requests permanently redirect to their clean destinations.
9. Confirm `/robots.txt` advertises exactly one environment-correct sitemap URL where the origin-level robots policy is deployed.
10. Run a product update and verify a subsequent sitemap request reflects the change.
11. Confirm the DTB SEO Tools sitemap status view checks `/sitemap.xml`.
12. On staging, confirm both the HTML robots meta and `X-Robots-Tag` response header keep indexing disabled, then configure Semrush to bypass those restrictions for the authorized audit.
13. Only after production launch, when DTB is ready to enable search indexing, use the production `/sitemap.xml` for search-engine submission.

## Operational limits

The service does not generate image, video, news, multilingual, alternate-language, or faceted-navigation sitemap extensions. Those should be added only when their canonical data ownership and frontend rendering contracts are established.
