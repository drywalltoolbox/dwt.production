# Google Search Console indexation audit and solution

**Property:** `sc-domain:drywalltoolbox.com`  
**Audit date:** December 15, 2026 (America/Chicago)  
**GSC URL Inspection snapshot:** 2026-12-15 08:18:14 UTC  
**Scope:** Full current sitemap inventory and matching GSC inspection set, sitemap processing, crawl evidence, live response checks, and product-content/link signals.

## Executive finding

The current sitemap is valid and fully crawlable as a sitemap: its index and all five child sitemaps returned HTTP 200, containing **777 unique URLs**. That exact set matches the 777 URLs submitted to the full GSC URL Inspection run.

The indexation gap is concentrated in product detail pages. Of **665** canonical `/products/{slug}` product URLs in the inspected sitemap, **one** was reported “Submitted and indexed,” **393** “Discovered - currently not indexed,” and **271** “URL is unknown to Google.” These are states from the URL Inspection snapshot, not a complete count of every URL Google has ever indexed. Verified Googlebot logs show subsequent successful product fetches for pages still labeled “discovered” or “unknown” in that snapshot, so some labels were already stale by the time those later requests occurred.

The evidence does not point to a sitewide robots block or a sitemap transport failure. The strongest actionable signals are low first-response link coverage in the pre-deployment graph and weak product-level differentiation in the catalog. The right response is to verify the link improvements already deployed, improve verified product information for the affected SKU groups, refresh the sitemap once, and recheck the affected URL cohorts. Do not mass-apply `noindex` or remove valid products based only on these labels.

## Evidence and coverage

### Sitemap and property

- Local ADC access is verified as an owner of `sc-domain:drywalltoolbox.com`.
- A fresh live sitemap fetch returned HTTP 200 for `sitemap.xml` and all five children. The result was **777 URLs, 777 unique**, with no duplicates. The live set exactly matches [`gsc-sitemap-urls.txt`](gsc-sitemap-urls.txt).
- Search Console's sitemap API currently reports **778 submitted**, zero sitemap errors and warnings, and last submitted/downloaded at **2026-12-13 19:39:53 UTC / 19:39:53 UTC**. This is one URL above the current live set and predates this audit. The API does not provide the submitted URL-level set here, so the extra entry cannot be named from this aggregate response alone.
- The same sitemap response reports `indexed: 0`; Google's Search Console API documentation marks that field **deprecated**. It is not a valid indexed-URL count.
- Source of the current sitemap product inventory is `DTB_SitemapUrlRepository::product_urls()` and its bounded published-product query in [`SitemapUrlRepository.php`](../../../../drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapUrlRepository.php). Product queries exclude unpublished and explicitly noindex products.

### Full URL Inspection result

All **777/777** inspection requests returned API HTTP 200 in [`gsc-sitemap-inspection.json`](gsc-sitemap-inspection.json). Search Console returned:

| GSC indexed-version state | URLs | Interpretation |
| --- | ---: | --- |
| Submitted and indexed | 4 | Homepage, `/help`, `/category/drywall-stilts`, and one product detail URL |
| Discovered - currently not indexed | 449 | Google knew these URLs but had not recorded an indexed page in this snapshot |
| URL is unknown to Google | 322 | No indexed-version details were available for these inspected URLs |
| Crawled - currently not indexed | 1 | `/products`, last crawl 2026-12-14; indexing was allowed and the declared canonical matched |
| Excluded by `noindex` | 1 | `/category/automatic-tapers`, last crawled 2026-12-03 |

The sitemap inspection results are indexed-version data, not a live test. For 771 rows the inspection API returned unspecified robots, fetch, and indexing fields; those blanks must not be treated as crawl failures.

### Product detail URL states

The exact product-detail cohort `/products/{slug}` has **665 URLs**. The nearby `/products/brands` directory is a separate hub, not a product:

| State | URLs | Share |
| --- | ---: | ---: |
| Discovered - currently not indexed | 393 | 59.1% |
| URL is unknown to Google | 271 | 40.8% |
| Submitted and indexed | 1 | 0.2% |

Thus **664/665 (99.85%)** were not reported indexed in this snapshot. This is the primary outcome to improve. The `sitemap` association is present on 454 inspected URLs and absent on 323; the absent field is not proof that a URL is absent from the live sitemap, which the direct set comparison disproved.

The separate live catalog-content join covers **677 product records**. It has GSC matches for 665 and 12 records outside the inspection set. A live check of those 12 destinations found eight HTTP 404 responses and four HTTP 200 responses with `noindex`; they are not currently eligible indexation targets. Keep them out of the 665-URL indexation denominator unless their catalog lifecycle or public eligibility changes.

### Crawl evidence after the inspection snapshot

The SiteGround request file [`reports/siteground-access-logs.txt`](../../../../reports/siteground-access-logs.txt) includes verified Googlebot requests after 08:18:14 UTC. For those later requests:

- Googlebot made 18 requests across eight distinct product paths: nine direct HTTP 200 requests and nine HTTP 301 requests.
- The nine successful requests matched seven URLs previously labeled “Discovered” and two previously labeled “URL is unknown to Google.”
- The seven source IPs resolve in reverse DNS to `googlebot.com` hosts and forward-resolve to the same IPs.

This proves Googlebot fetched those product pages after the inspection snapshot; it does not prove they were subsequently indexed. The broader verified-crawler summary also records repeated Googlebot product requests during Dec 7–15. See [`verified-crawler-summary.json`](verified-crawler-summary.json) for the range and its IP-list limitations.

### Live response spot checks

These checks are separate from GSC's indexed-version report:

- Current `/category/automatic-tapers` returns HTTP 200, `index, follow`, and an exact self-canonical. The GSC `noindex` state is based on a Dec 3 crawl and is stale relative to the live response. Do not remove it from the sitemap or change its robots directive based on that old result; run GSC Live Test and request a fresh inspection.
- Current `/products` returns HTTP 200, `index, follow`, a self-canonical, a descriptive H1, and 41 first-response anchors. GSC last crawled it Dec 14 and still reported “Crawled - currently not indexed.” This is an indexing selection/value question, not a current robots or canonical block.
- Four live product examples returned HTTP 200, `index, follow`, and exact self-canonicals. Their extracted main-content samples ranged from 94 to 137 words. This small sample does not establish a sitewide content defect, but it supports a broader review of whether each page has enough useful, SKU-specific information.

### Internal links and search performance

- [`gsc-link-correlation.jsonl`](gsc-link-correlation.jsonl) correlates the product URLs with the audit's prior raw-HTML and rendered link graph. Of the 664 product URLs not reported indexed, **456 had zero incoming raw-HTML links**; all 664 had at least one incoming rendered-link observation. This graph predates the later SEO remediation deployment, so it is a baseline, not proof of the current live link graph.
- The Site Kit Search Analytics query for 2026-09-15 through 2026-12-12 returned **97 page rows, 257 impressions, and 5 clicks**. It includes old singular `/product/` URLs, trailing-slash URLs, and variation-query URLs. Performance rows are not an index inventory and can reflect historical URL variants.

### Catalog content and already-deployed remediation

The live catalog review in [`content-review/summary.json`](content-review/summary.json) covers 677 products. Its description metrics show a median of **42 words**, with **411** descriptions below 50 words and **94** at 100 words or more. **570** products have no WooCommerce product attributes in that inventory. The five-word-shingle comparison flags **46** products at similarity ≥0.75 and **44** at ≥0.90 after removing exact names/SKUs and normalizing numbers; those 44 comprise 24 “Discovered” and 20 “Unknown” URLs. This is a manual-review signal, not an automatic duplicate/canonical decision. For example, exact part numbers FA379 and FA380 have identical normalized description text despite being distinct clip sizes; confirm the differentiating fitment/dimension facts from authoritative product evidence.

Some crawl-graph remediation is already recorded as deployed in [`2026-12-15-remediation.md`](../2026-12-15-remediation.md): raw `/parts` output now links to 58 schematic details; unfiltered category pages 2–100 are self-canonical and indexable with pagination links; and the Columbia and Platinum brand-link aliases were corrected. Live samples passed there, but Google recrawl/indexing impact remains unverified. Do not repeat those changes. A separate local worktree change adds allowlisted technical-spec rows to the product first-response document; the deployment record does not list that change, so it is not counted as live remediation here.

## Diagnosis

1. **There is no single indexation error code affecting all products.** Most product URLs were not in the indexed version as of the snapshot; Search Console did not report a common robots block or canonical mismatch for them.
2. **The sitemap is discoverable but does not ensure crawl or inclusion.** The current URL set is internally consistent, while Search Console's aggregate count is stale by one and its indexed count is deprecated.
3. **The earlier raw link graph underrepresented product links.** It found no raw incoming anchor for 456 unindexed product pages, even though rendered links reached them. Later work improved raw links for schematics and pagination. A post-deployment full graph is still needed before attributing current indexation to the old graph.
4. **Some URL Inspection states are stale.** Googlebot fetched nine product pages after the inspected snapshot, and the one category still labeled `noindex` is currently indexable in the live response.
5. **Product value has measurable differentiation gaps.** The catalog review found short descriptions, missing attributes, and 44 high-similarity records, all among not-indexed states. These findings warrant SKU-level fact review, not generic text expansion or automatic consolidation.

Google explains that crawl discovery and indexing are separate processes; a sitemap helps discovery but does not guarantee indexing. It also recommends crawlable `<a href>` links and notes that JavaScript-rendered links can be discovered later in the rendering process. See [crawling and indexing FAQ](https://developers.google.com/search/help/crawling-index-faq), [crawlable links guidance](https://developers.google.com/search/docs/crawling-indexing/links-crawlable), and [JavaScript SEO basics](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics).

## Solution plan

### 1. Refresh Search Console's sitemap view once

The current live sitemap is valid and matches the inspection URL set, while Search Console's aggregate is dated Dec 13 and says 778 submitted. Submit the current sitemap index once from Search Console after confirming the live fetch still returns 777 unique URLs. Do not repeatedly resubmit an unchanged sitemap. Verify that Google downloads the index and child sitemaps and that the submitted count converges to the live count; do not use the deprecated `indexed` value.

The local ADC setup is read-only (`webmasters.readonly`), and the separate WordPress service-account connection currently lists no accessible GSC properties. Therefore, this audit did not mutate the sitemap submission or issue indexing requests.

### 2. Improve the first-response product link graph

For the 665 canonical product pages:

- Ensure every product has at least one ordinary server-returned `<a href="/products/{slug}">` from a relevant category, brand, replacement-parts, or model/schematic page.
- Make paginated category and parts routes link to every eligible item without requiring filters, clicks, or client-only search state. Preserve bounded pages and ordinary pagination anchors.
- Link compatible parts only when exact catalog or schematic evidence supports the relationship.
- Keep internal links on the canonical `/products/{slug}` URL; retain redirects for old `/product/` and trailing-slash URLs, but do not continue generating those variants internally.
- Re-crawl the full sitemap after the deployed pagination/link changes and require zero eligible product-detail URLs with zero raw incoming links, with product pages reachable within a short, predictable path from a category or brand hub.

### 3. Strengthen unique product value from canonical data

Review the 44 high-similarity records first, then the remaining eligible product pages in batches, beginning with products that have search impressions, valuable tool families, and exact compatibility data. Add or expose only facts supported by the canonical catalog/manufacturer evidence: brand, exact SKU/MPN, what the part is, compatible model/tool and size, physical dimensions where verified, what is included, and replacement context. Keep variation URLs consolidated to the parent canonical unless a distinct, independently useful product page is established. Preserve WooCommerce as the price, stock, and product authority.

For each page, verify a distinct title/H1, useful description, visible SKU/MPN, appropriate image/alt text, product structured data matching visible commerce facts, and a clear link to its relevant category or compatibility path. A page with no distinct public search value should be evaluated for a deliberate canonical/retirement decision; do not blanket-noindex all pages in response to the aggregate counts.

### 4. Recheck the two special routes and request indexing selectively

- In Search Console, run **Test Live URL** for `/category/automatic-tapers`, then request indexing if the live test confirms the current 200, indexable response and self-canonical.
- Inspect `/products` again after confirming its intended role as an indexable category hub. If it remains “Crawled - currently not indexed,” improve its unique directory value and direct category/brand links before requesting another crawl.
- After the link/content work is deployed, request indexing for a small priority cohort of changed canonical product pages and track their later statuses. Don't resubmit all 665 repeatedly; Google says repeated requests do not make crawling happen faster.

The URL Inspection API reports indexed-version status and cannot perform the live test. Its published per-site inspection quota is 2,000 calls per day; the 777-URL baseline used one full pass. Use the Search Console UI Live Test for current response testing. See [URL Inspection API](https://developers.google.com/webmaster-tools/v1/urlInspection.index/inspect), [API usage limits](https://developers.google.com/webmaster-tools/limits), and [Google's recrawl guidance](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl).

### 5. Measure the result by canonical product URL

After deployment, compare the same 665 canonical product URLs against a fresh 777-URL sitemap set and new URL Inspection snapshot. Track weekly:

- indexed product detail URLs and their share of the 665 eligible products;
- `unknown`, `discovered`, `crawled not indexed`, and explicit exclusion counts;
- sitemap submitted count and last download time;
- verified Googlebot first-response status and crawl dates for priority URLs;
- count of eligible product URLs with zero raw incoming links;
- impressions and clicks for canonical URLs, separated from legacy paths and variation parameters.

Success is a sustained rise in canonical product pages moving through discovery and crawl into indexing, with zero accidental noindex or canonical conflicts among the intended indexable cohort. Google controls final inclusion; submission and crawl requests are not guarantees of indexing.

## Audit boundaries

- Full GSC URL Inspection coverage: **777/777 sitemap URLs** from the Dec 15 snapshot.
- Fresh live sitemap check: **777/777 unique URLs**, matching the inspection input set.
- Live page response/content checks: the two special routes plus four product examples; not a 777-page fresh response crawl.
- Googlebot evidence: DNS-verified request entries for the provided SiteGround access log and summarized archived log range; logs establish fetches, not indexation.
- No source, production, sitemap submission, or Search Console indexing state was changed by this audit.
