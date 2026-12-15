# Google Search and ecommerce SEO reference review

Reviewed 15 December 2026. This review covers the 20 supplied URLs, with supporting Google documentation consulted for disputed or incomplete claims. Google describes its systems selectively and does not disclose a complete weighting model. Third-party articles are useful for ideas and hypotheses, with varying evidence quality. The conclusions below distinguish documented behavior, practical recommendations and unverified claims.

## Executive findings

* Search discovery, crawling, rendering, indexing, canonical selection, ranking and result presentation are different stages. A successful HTTP response, sitemap entry or valid structured data does not guarantee indexing or ranking.
* Relevance to the query and usefulness to the searcher are central. Google uses many interacting signals with query-dependent weights. Page-level systems coexist with site-wide signals.
* Ecommerce discovery depends on reachable links, durable URLs and accurate product data. A search box, a load-more button or a sitemap alone does not replace a navigable catalog.
* Treat product identity, price, availability and reviews as factual data. Align visible content, structured data and feeds with their owners. Rich result eligibility is not a promise of display or a general ranking boost.
* Prioritize broken access, incorrect canonicalization and missing content before experiments with copy. Measure outcomes by query and page type, with search demand and seasonality in mind.
* No universal word count, keyword density, backlink quota, domain score, click depth or SEO timeline is established by Google.

## Source review

### 1. [Maintaining your website's SEO](https://developers.google.com/search/docs/fundamentals/get-started)

Primary operational guidance for sites already on Google. It covers duplicate URLs, crawl access, robots rules, sitemaps, migrations, internationalization, content guidelines, user experience and Search Console. Robots.txt controls crawling and can leave a URL known to Google. A noindex directive must be accessible to be read. Private content requires access control. Sitemaps aid discovery without compelling indexing. Google does not use the priority or changefreq fields. Use permanent redirects for actual moves and update links and sitemaps. Verify Google-rendered content and resources with URL Inspection. Its older references to sitemap update frequency should be read with the sitemap specification and current Google guidance on lastmod.

### 2. [Automatically generating and ranking results](https://www.google.com/search/howsearchworks/how-search-works/ranking-results/)

Primary high-level explanation of meaning, relevance, quality, usability and context. Query terms, language, location and settings can change results. Freshness matters differently for news and stable definitions. Links and source reputation can contribute to quality assessment. Google describes automated systems and query-dependent weighting. This is a conceptual model and does not specify a per-factor score or a universal ordering. The organic result is separate from advertising.

### 3. [SEO.com ranking factors](https://www.seo.com/basics/how-search-engines-work/ranking-factors/)

The article labels factors confirmed, likely and unlikely and gives impact ratings. These are the publisher's classifications. The strongest useful material concerns PageRank, helpful content, title elements, crawl controls, structured data and page experience. Its list mixes ranking systems, indexing mechanisms, result presentation and user context. For example canonical tags and robots rules govern URL handling, and a sitemap assists discovery. They are not interchangeable ranking bonuses. E-E-A-T is a quality framework, not a single score. The article quotes historical statements about a site-wide helpful content system. Google's current ranking guide places it within core systems since March 2024. Do not treat the article's high or medium ratings as Google measurements.

### 4. [Backlinko ranking factors](https://backlinko.com/google-ranking-factors)

The numbered list spans domain, page, site, link, interaction, brand and spam claims. It explicitly includes speculation. Its numbering exceeds the advertised 200. The visible update label says May 2025 while the introduction refers to 2026, so individual claims require independent checking.

Link analysis and PageRank are documented. Titles, relevant page text, descriptive links and original content are useful. Page experience and Core Web Vitals matter in context. Spam policies address manipulative link schemes and doorway abuse. Google documents query-dependent freshness, deduplication and site diversity.

The list also proposes domain registration length, WHOIS privacy, link IP diversity, external authority scores, LSI keywords, exact keyword placement, word counts, site updates, social activity and interaction metrics. Patents, old quotes and correlations cannot establish current ranking use or weight. Google does not publish a universal keyword density or word-count target. Domain Authority and similar vendor scores are third-party estimates. Search Console and Analytics are measurement tools, and installing them does not establish a ranking benefit. Avoid buying links or changing domain registration for speculative gains.

### 5. [Backlinko ranking higher](https://backlinko.com/rank-high-on-google)

The useful editorial advice is to answer the question promptly, use descriptive headings, support claims with examples, link related pages, choose an appropriate format and earn relevant coverage. Topic clusters can help navigation when each page meets a distinct need. Passage ranking helps Google evaluate a page through relevant sections. It does not imply that every passage is an independently indexed page. The article's assertions about bounce-back, unlinked mentions, AI citations and general domain-wide topical gains go beyond what its examples establish. Search engagement research and individual SERP screenshots do not prove a controllable causal lever. Use visuals where they explain something, and avoid creating redundant pages to fill a cluster.

### 6. [OneOnic ecommerce guide](https://oneonic.com/how-to-rank-ecommerce-store-on-google/)

A practical sequence covering research, technical access, category and product content, editorial content, links and measurement. Its Shopify setting differs from DTB's WordPress and React composition. Descriptive titles, accurate product attributes, mobile performance, HTTPS and useful category introductions transfer well. The specified 100–200 category words, 200 product words, 60-character titles, 100-word thin-content threshold and forecast ranking timelines lack universal support. Manufacturer copy can be accurate and useful, with original compatibility or service information adding value. Review markup requires genuine eligible reviews. Paid sponsorships and compensated placements require appropriate link qualification. Its revenue-per-spend forecast is unverified.

### 7. [Entrepreneur ecommerce tips](https://www.entrepreneur.com/growing-a-business/6-ecommerce-seo-tips-to-help-you-rank-on-google/468806)

A 2024 contributor article covering keyword research, competitor analysis, architecture, product and category pages, blogging and links. Research competitors for unmet needs and develop original material. Its 37.5% traffic statistic is a historical third-party aggregate and cannot forecast DTB traffic. Three clicks is a heuristic, not a Google limit. The suggested 1,000-word descriptions, repeated keywords and five to fifteen monthly backlinks have no established universal basis. Avoid keyword stuffing, misleading discounts and paid niche edits that pass ranking credit. Publish when there is useful material to add.

### 8. [Google Search ranking hub](https://developers.google.com/search/docs/ranking)

Primary navigation and governance source. It points to ranking principles, system descriptions, status updates and traffic-drop diagnostics. Organic ranking cannot be purchased. The hub is a starting point for investigation and does not supply an exhaustive list of weights.

### 9. [Our principles for ranking results](https://developers.google.com/search/docs/ranking/principles-for-ranking-results)

Primary policy framing. Google prioritizes usefulness for the query across ordinary links, images, videos and AI experiences. It describes testing and independent quality raters. Rater guidelines describe evaluation standards and individual ratings do not directly determine a page's position. No result format receives unconditional preference. Policies and legal obligations can affect removal. Treat this as a statement of design objectives, not proof of a particular page's ranking.

### 10. [Guide to ranking systems](https://developers.google.com/search/docs/ranking/ranking-systems-guide)

Primary catalog of notable systems. BERT, neural matching and RankBrain relate words and concepts to intent. Passage ranking identifies relevant sections within pages. Link analysis includes an evolved PageRank. Freshness systems apply where queries warrant fresh material. Original content systems, deduplication, exact-match domain adjustment, reliable information systems, reviews systems, site diversity and spam detection address different needs. MUM is described as used for specific applications rather than general ranking. Site diversity generally limits same-site listings with exceptions. The former helpful content, Panda and Penguin systems are historical names with changes incorporated into core systems. This guide is non-exhaustive and does not give weights. A review of a product is distinct from a merchant's product page or customer ratings.

### 11. [Pagination and incremental loading](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading)

Google generally discovers links through anchor hrefs and does not click buttons or trigger user actions. Give each paginated page a unique URL and link sequentially. Each page should have its own canonical URL rather than canonicalizing the sequence to page one. Page numbers can use query parameters. Google no longer uses rel=next and rel=prev for this purpose. Load more and infinite scroll may serve shoppers well if a crawlable paginated path also exists. Avoid indexing every sort and filter combination. A sitemap or Merchant Center feed can supplement discovery.

### 12. [Ecommerce site structure](https://developers.google.com/search/docs/specialty/ecommerce/help-google-understand-your-ecommerce-site-structure)

Navigation links from menus to categories, subcategories and products convey relationships. Google generally infers site structure from links, including depth and the number of links to a page, more than from URL path nesting. Link to all products intended for indexing. Googlebot generally does not submit internal searches. Promote important categories and products with relevant links. Use sitemap or feed discovery where links cannot expose every URL.

### 13. [Ecommerce best practices](https://developers.google.com/search/docs/specialty/ecommerce)

This is a navigation hub covering surfaces, product data sharing, structured data, launches, reviews, URL design, site structure and pagination. Follow the individual guides for implementation details. The hub is a reference map.

### 14. [Ecommerce surfaces](https://developers.google.com/search/docs/specialty/ecommerce/where-ecommerce-data-can-appear-on-google)

Search, Images, Lens, Shopping, Business Profile and Maps have different eligibility and data paths. Merchant Center product submissions and opt-in are relevant to Shopping and Lens guidance. Business Profiles and local inventory data have distinct requirements. Product descriptions, category descriptions, service policies, authentic customer reviews, merchant reviews and educational material serve different shopping needs. Eligibility does not guarantee placement. Local inventory must reflect actual location-level data.

### 15. [Ecommerce URL design](https://developers.google.com/search/docs/specialty/ecommerce/designing-a-url-structure-for-ecommerce-sites)

Keep stable, descriptive URLs and minimize duplicate paths and irrelevant parameters. Use key=value query parameters and unique pagination URLs. Fragments do not identify separately indexed content. Variants should be identifiable by separate URLs, through path or query parameters. Google recommends a canonical product URL on variant pages, and omission of optional variant query parameters from the canonical when applicable. Align links, sitemaps and canonical tags. An empty category can use noindex, or 404 when removed from browse and search. Determine the actual lifecycle before changing status codes.

### 16. [Large sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/large-sitemaps)

Split sitemaps that exceed 50,000 URLs or 50 MB uncompressed. A sitemap index can list up to 50,000 sitemap locations and must satisfy size rules. Referenced sitemaps generally share the site and sit in the same or a lower directory, with cross-site submission exceptions. Nested sitemap indexes are unsupported. Google permits up to 500 index files per site in Search Console. Index lastmod refers to the child sitemap file, while URL lastmod refers to the page. Use real modification times. Sitemaps are discovery hints.

### 17. [Crawlable links](https://developers.google.com/search/docs/crawling-indexing/links-crawlable)

Use real anchor elements with resolvable hrefs. JavaScript may insert those anchors. Event-only navigation and non-anchor elements are unreliable for crawling. Use concise descriptive anchor text or image alt text and surrounding context. Link relevant pages naturally, with no ideal link count. Qualify paid links with sponsored or nofollow and user-generated links with ugc or nofollow as appropriate. Ordinary editorial links need no blanket nofollow.

### 18. [URL structure](https://developers.google.com/search/docs/crawling-indexing/url-structure)

Follow URI conventions, percent-encode where appropriate, use hyphens between words, and keep unnecessary parameters out. Case can distinguish URLs, so normalize consistently only if the server treats variants as equivalent. Do not use fragments to change indexable content. Additive filters and irrelevant tracking parameters can multiply URLs. Keep locale URL strategy consistent with actual language or regional content. A short URL is a usability recommendation without a demonstrated universal ranking advantage.

### 19. [Developer guide](https://developers.google.com/search/docs/fundamentals/get-started-developers)

Inspect what Google can fetch and render with URL Inspection and the Rich Results Test. Give each distinct screen a URL, use crawlable links and semantic text in the DOM, and expose descriptive titles and descriptions. JavaScript rendering has limitations. Submit sitemaps and inspect server errors when troubleshooting discovery. Consolidate duplicates, manage indexing with noindex or access control, and distinguish robots.txt from index prevention. Structured data can enable eligible rich results. Test both initial HTML and rendered output.

### 20. [Redirects](https://developers.google.com/search/docs/crawling-indexing/301-redirects)

Permanent server-side 301 and 308 redirects signal the target as canonical. Temporary 302, 303 and 307 redirects do not provide the same canonical signal. Instant meta refresh can be interpreted as permanent, while delayed refresh is temporary. JavaScript redirects depend on rendering and are a fallback when server redirects are unavailable. Redirect old URLs to relevant replacements, update internal links and sitemaps, and avoid chains. Unrelated redirects can be treated as soft 404s. A redirect is a signal and Google may temporarily retain alternate URL names.


## Evidence review of disputed ranking claims

The confidence labels below describe the claim stated in each row. They do not imply a known ranking weight. A documented system, observed association and controlled intervention support different conclusions.

| Claim | Assessment | Practical interpretation |
| --- | --- | --- |
| Links contribute to ranking | High confidence | Google documents PageRank and link analysis. An independent Ahrefs study of one million US keywords found a 0.255 Spearman association between referring domains and top-20 rankings. The association varies by query and can reflect exposure and brand popularity. Earn relevant editorial links. |
| More links always improve rank | Unsupported as a universal rule | Link quality, relevance, spam handling and other signals matter. Ahrefs reports a limited disavow intervention with declines, which supports a link effect in that setting. It cannot establish a fixed gain per link. |
| Click and query data influence Google ranking | High confidence at system level | US antitrust trial evidence describes Navboost using query and click data. The UK competition regulator also describes it as a core model. This does not establish that a site's Analytics bounce rate, dwell time or raw CTR is a direct controllable input. |
| Increasing CTR or dwell time directly raises a page | Unproven as stated | Search interaction data can be informative, but position and presentation themselves influence clicks. Controlled research on click logs shows presentation bias. Track CTR for search appearance and intent, and avoid click manipulation. |
| Domain authority matters | Mixed, depends on definition | Link-based and site-wide signals exist. Vendor Domain Authority and Domain Rating are independently calculated proxies. A site-wide signal does not establish that a vendor score is used or that every page inherits a fixed boost. Internal documentation reported in 2024 names siteAuthority, but an attribute name cannot reveal current weighting or use. |
| E-E-A-T and topical authority | Useful quality concepts | First-hand evidence, expertise, attribution and trustworthy business information can improve usefulness. E-E-A-T is not a single ranking factor. Site focus may correlate with success, but publishing many pages on a topic does not prove a site-wide boost. |
| More words, keyword density, LSI or fixed heading counts improve rank | Low confidence or contradicted | Google says word count alone does not matter and there is no ideal heading count. Keyword meta tags are unused in web ranking. Semantic matching is documented, but the SEO notion of a required LSI keyword list is unsupported. Use natural terminology and answer the question fully. |
| Titles and snippets affect discovery and clicks | High confidence for presentation, limited for fixed ranking effects | Descriptive titles help identify page topics and can inform title links. Meta descriptions may supply snippets. Google may rewrite both. Exact length limits and keyword placement rules have no established universal ranking payoff. |
| Structured data improves ranking | High confidence for eligibility, unsupported as a general boost | Product and merchant listing markup can enable eligible search features. Accurate visible content, required properties and policies matter. No guaranteed rich display or generic ranking increase follows. |
| Core Web Vitals matter | Documented, context dependent | Google recommends good CWV and describes page experience in its core systems. Good field targets at the 75th percentile are LCP at most 2.5 seconds, INP at most 200 ms and CLS at most 0.1. Excellent scores cannot compensate for irrelevant content. |
| Freshness improves every page | Conditional | Freshness systems apply to queries where recent information is expected. Update changed product facts or policies. Artificial date changes and routine publishing do not establish a benefit. |
| Duplicate content causes a blanket penalty | Misleading | Google deduplicates and selects canonicals. Similar URLs can waste crawling and split signals. Consolidate real duplicates and preserve meaningful variants. Scaled content abuse and deceptive duplication can separately violate spam policies. |
| URL keywords, length, domain age, TLD and registration | Limited or speculative | Descriptive URLs help people and crawling. Google says URL or domain keywords alone have little effect. Country domains can help regional targeting. Domain age, registration duration and WHOIS privacy lack compelling causal evidence for routine optimization. Patents show possible techniques, not deployment. |
| Social signals, brand mentions and branded searches | Indirect value plausible, direct effect uncertain | Exposure can generate demand and links. Social counts and unlinked mentions do not establish a direct ranking boost. Correlations with branded queries are confounded by brand popularity. |
| Backlink velocity, IP diversity, anchor ratios and link quotas | Unsupported as targets | Spam systems can detect manipulative links. No safe universal ratio, IP diversity target or monthly quota is established. Avoid paid links that pass ranking credit and artificial link schemes. |
| Crawling, sitemap inclusion, canonicals and redirects | High confidence for discovery and consolidation | These mechanisms influence which URLs are found or selected. They are not interchangeable with ranking boosts. A sitemap does not guarantee indexing. A canonical is a hint, and conflicting signals can lead to another selection. |
| Mobile, security, speed and usability | Strong operational value | Google uses mobile content for indexing and recommends secure, usable pages. Field experience matters to customers. A specific conversion or rank gain requires measurement. |
| Patents and leaked attributes prove a factor is active | Low confidence without corroboration | Patents and API schemas show designs or stored attributes. They may be historical, unused or used for other purposes. The 2024 documentation reports are informative but do not reveal live weights or causality. |

### Independent evidence and limits

* [US Department of Justice trial exhibit](https://www.justice.gov/d9/2023-10/417254.pdf) collects internal material and testimony concerning click-based systems. This is litigation evidence, with historical context and advocacy considerations. The [UK Competition and Markets Authority decision](https://assets.publishing.service.gov.uk/media/68e8b643cf65bd04bad76724/Final_decision_-_strategic_market_status_investigation_into_Google_s_general_search_services.pdf) discusses NavBoost in paragraph 5.200. Neither establishes a webmaster's optimal CTR.
* [Ahrefs 2025 link study](https://ahrefs.com/blog/links-matter-less-but-still-matter/) compares top 20 results for one million high-volume US keywords. Its reported correlations include 0.248 for backlinks, 0.255 for referring domains and 0.131 for its Domain Rating. These are vendor measurements, not Google's weights. The sample underrepresents low-volume queries and cannot isolate causation. The author's disavow experiment is limited and carries risks if copied.
* [Click preference research](https://arxiv.org/abs/cs/0605037) explains why presentation can bias click logs and tests randomization methods under assumptions. [Query-specific position bias research](https://arxiv.org/abs/1003.2458) further examines bias. These studies support caution when interpreting clicks and do not reveal the present Google algorithm.
* [Search Engine Land reporting on the 2024 documentation leak](https://searchengineland.com/google-search-document-leak-ranking-442617) identifies attributes including siteAuthority. The reported schema does not demonstrate which fields are actively used, their direction or importance. Treat conclusions about Chrome data and authority as hypotheses unless corroborated.
* [Semrush 2024 study](https://seventy2digital.com/wp-content/uploads/2024/01/2024-Google-Ranking-Factors-Study-By-Semrush-English.pdf) analyzes associations between measured properties and ranking positions. Ranking can itself cause traffic and links. Observational correlations cannot establish that changing a metric will improve position.

## Supporting Google guidance

* [SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide) covers helpful content, title links, words, links and common misconceptions.
* [Helpful content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content) explains experience, expertise, authority and trust and the importance of trust for consequential topics.
* [Canonicalization](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls) distinguishes redirects, canonical annotations and sitemap signals.
* [JavaScript SEO](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics) describes crawling, rendering and indexing. Critical content should be available in the rendered HTML, with reliable status codes.
* [Faceted navigation](https://developers.google.com/search/docs/crawling-indexing/crawling-managing-faceted-navigation) addresses crawl explosion and controlling filter URLs.
* [Product structured data](https://developers.google.com/search/docs/appearance/structured-data/product) and [merchant listings](https://developers.google.com/search/docs/appearance/structured-data/merchant-listing) describe distinct eligibility and property requirements.
* [Spam policies](https://developers.google.com/search/docs/essentials/spam-policies) cover link spam, doorway abuse, scaled content abuse and other manipulative practices.
* [Core Web Vitals](https://developers.google.com/search/docs/appearance/core-web-vitals) and [PageSpeed Insights](https://developers.google.com/speed/docs/insights/v5/about) distinguish field experience and diagnostic testing.
* [AI features](https://developers.google.com/search/docs/appearance/ai-features) describes eligibility for Google's generative search surfaces. No special AI markup is required for eligibility.
* [Meta descriptions](https://developers.google.com/search/docs/appearance/snippet) can inform snippets, with no universal display length. [Keywords meta tag](https://developers.google.com/search/blog/2009/09/google-does-not-use-keywords-meta-tag) is not used in web ranking.


## Applying the reference findings to Drywall Toolbox

This is an architecture application plan, not a claim that every route has been audited or is currently indexed. The source map below reflects the repository implementation; it does not establish what is deployed. The [15 December remediation](2026-12-15-remediation.md) and [deployment follow-up](2026-12-15-p1-p2-deployment.md) remain separate evidence records.

### Keep SEO behavior with its current owners

* `dtb-platform` owns the public route shell, canonical sitemap, robots sitemap declaration, and server projections in `drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php`, `SitemapUrlRepository.php`, and `SitemapService.php`. Extend those contracts instead of adding another sitemap or route authority.
* `dtb-marketing` owns product SEO metadata such as `_dtb_seo_title`, `_dtb_seo_description`, `_dtb_seo_canonical`, and `_dtb_seo_noindex` through `drywalltoolbox/wp/wp-content/mu-plugins/dtb-marketing/Seo/ProductSeoController.php`.
* WooCommerce owns runtime product, offer, and stock facts. DTB catalog and schematic data provide protected identifiers and verified relationships. React owns presentation, navigation, and hydrated head updates; it must not become a second product or compatibility authority.

### Recommended storefront work, in priority order

1. **Make route eligibility and canonicals auditable as one contract.** Maintain a route matrix for product, category, brand, schematic, guide, search/filter, and private/session routes: expected HTTP status, canonical URL, robots policy, sitemap membership, and intended internal links. The current source separates canonical sitemap generation from the storefront route renderer; `frontend/src/components/shared/SEOHead.jsx` also applies sensitive-route exclusions to hydrated head state. Preserve one policy across the server response and React hydration. Keep arbitrary search/filter variants out of indexable inventory, canonicalize known tracking parameters to the clean route, and keep account/cart/checkout surfaces non-indexable while leaving appropriate public detail pages crawlable.

2. **Build a crawlable path through catalog discovery.** `SitemapUrlRepository.php` supplies sitemap URLs and bounded link projections; `StorefrontRouteRenderer.php` emits server-side links for product, category, brand, and schematic routes. React's `ProductsCategorySelector.jsx` uses route links, and `Pagination.jsx` can render URL-backed page controls. Keep the destinations identical across server HTML and hydrated UI. Verify actual `href` targets, not just click handlers, for the homepage, `/products`, categories, brands, schematics, and later catalog pages. The sitemap helps discovery but should not be the only path to products. Account for bounded projections such as the 12 homepage product links and 1,000-item repository page size as the catalog grows.

3. **Connect the schematic-to-part journey with verified identity.** A high-value contractor task is moving from a tool model and schematic callout to the exact purchasable part. Use stable schematic IDs, SKU/MPN, and approved compatibility relationships from the owning catalog/schematic systems. Render the same canonical detail URL in the initial server projection and React interaction. Do not make fuzzy request-time matching authoritative. Measure whether a user can reach the matching product from a schematic and return to the relevant diagram without losing model context.

4. **Keep product content and structured data aligned across rendering stages.** Product pages should answer the real selection question with accurate manufacturer/part identity, verified fitment, useful specifications, included items, and service links where supported. `StorefrontRouteRenderer.php` emits initial Product/ProductGroup JSON-LD from WooCommerce; `ProductDetailPage.jsx` refreshes the product entity after data loads, while `SEOHead.jsx` adds page-level schema. Preserve one product entity and compare initial HTML with hydrated JSON-LD. Validate its name, URL, SKU/MPN, image, price, currency, availability, and any review fields against visible content and their authoritative sources. Do not add rating claims without genuine reviews. Compare Merchant Center feed data separately; feed eligibility is not an organic ranking result.

5. **Give useful taxonomies stable landing pages and contain facets.** Use category and brand URLs when they represent distinct, maintained shopping needs; their server-rendered pages should expose real product links and meaningful descriptions. Keep arbitrary filter permutations out of the index, and do not redirect unrelated products to a generic category. The current `taxonomy_pagination_policy()` and `has_noncanonical_catalog_query()` in `StorefrontRouteRenderer.php` already encode pagination and query exclusions; treat changes to that policy as a route-contract change and validate page-one, later-page, filtered, and invalid-query behavior together.

6. **Improve page experience by template and task.** Prioritize useful product imagery and readable specifications where they help identify a tool or part. Assess mobile field Core Web Vitals by product, category, brand, and schematic templates when there is enough field data; use lab runs to diagnose a measured issue. No field data is inconclusive, not a passing score. Keep guides connected to verified products and schematics when that helps complete a repair or buying task.

### Practical validation sequence

1. Select representative product, category, brand, schematic, and guide routes, including later pagination and query variants.
2. Compare each route's direct response with its hydrated page: status, title, description, robots, canonical, visible primary content, structured data, and ordinary links to the next useful pages.
3. Confirm sitemap inclusion matches the indexability policy and the same canonical URL used in links. Inspect redirects and `lastmod` after representative content or visibility changes.
4. Use Search Console URL Inspection for Google's indexed state and Google-selected canonical, separately from a live fetch. Review Performance by page/query cohort, device, and country. Attribute conversion and revenue through the commerce analytics owner.
5. For changes, record the page cohort, baseline, hypothesis, observation window, stock/promotion/release context, and rollback. Treat low-volume movement as inconclusive and avoid attributing a change to one ranking signal without evidence.

## Measurement and research practice

1. Define the page cohort, query intent, baseline period and intended outcome before changing content. Separate brand searches, part-number searches and broad category searches.
2. Track impressions, clicks, CTR and position by page, query, device and country in Search Console. Average position changes with the query mix and result features. Record organic conversions and revenue separately using the commerce analytics owner.
3. Where practical, compare a changed cohort with similar unchanged pages. Account for seasonality, stock changes, promotions, algorithm updates and concurrent releases. Allow time for recrawling. Treat low-volume results as inconclusive.
4. For each hypothesis record the expected mechanism, evidence, change, observation window and rollback. Avoid extrapolating from a single ranking movement. Report uncertainty when the sample cannot distinguish a change from noise.
5. Recheck primary guidance and independent studies when decisions depend on changing search systems. Treat vendor studies as observations with sampling and commercial limitations. A patent, internal field name or rater guideline alone cannot establish current causal weight.

## Boundaries

The review covers the supplied pages and selected supporting sources. It does not claim access to Google's complete production algorithm. No storefront code, catalog records, live services or Search Console settings were changed. No new live crawl, ranking experiment or deployment was performed for this reference review.

