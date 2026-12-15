# Controlled request profile check

**Observed:** 2026-12-14 16:59–17:00 UTC  
**Purpose:** Follow up a difference between fresh direct HTTP requests and the earlier successful storefront crawl. These are bounded public GET requests, not a Googlebot test. Production configuration was not changed.

## Exact observations

| Time (UTC) | Request | Result | Relevant response evidence |
|---|---|---|---|
| 16:59:21 | `GET https://drywalltoolbox.com/products/columbia-hot-mud-pump/` with Python `requests` default headers (`python-requests/2.34.2`) | 403, no redirect | `Server: nginx`; `X-SG-CDN: 1`; `X-CE: us-east4-279j`; `X-Proxy-Cache: MISS`; body: `403 - Forbidden | Access to this page is forbidden.` |
| 16:59:23, 16:59:40, 16:59:43 | Same URL using a Chrome 131 desktop User-Agent in Python `requests` | 502 on all 3 attempts, no redirect | `Server: nginx`; `X-SG-CDN: 1`; edge values `us-east4-t9g1` / `us-east4-5q6n`; `X-Proxy-Cache-Info: 0502 NC:000000 UP:`; body is an nginx `502 Bad Gateway` page. |
| 16:59:23, 16:59:42, 16:59:45 | Same URL using `DTB-SEO-Root-Cause-Audit/1.0 (+read-only; contact=engineering@drywalltoolbox.com)` | 301 then 200 on all 3 attempts | 301 target: `https://drywalltoolbox.com/products/columbia-hot-mud-pump`. Final response: `Server: nginx`; `X-SG-CDN: 1`; `SG-F-Cache: HIT`; `X-Proxy-Cache: MISS`; `X-Proxy-Cache-Info: 0 NC:000000 UP:`; route-specific HTML was present. Edge values varied across attempts. |
| 17:00:01 | Actual headless Chromium 140 browser, default browser User-Agent, same plural product URL | 200, final URL without trailing slash | Browser loaded the product title and storefront body; `SG-F-Cache: HIT`; `X-SG-CDN: 1`; `X-Proxy-Cache-Info: 0 NC:000000 UP:`. Browser UA: `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/140.0.7339.16 Safari/537.36`. |
| 17:00:32 | Actual headless Chromium, `GET https://drywalltoolbox.com/product/columbia-hot-mud-pump/?attribute_model=Tall+Boy` | 301 then 200 | Redirect target: `https://drywalltoolbox.com/products/columbia-hot-mud-pump?attribute_model=Tall+Boy`; response metadata declared canonical `https://drywalltoolbox.com/products/columbia-hot-mud-pump`. The immediate DOM snapshot occurred before route content was ready, so its 513-character body and absent H1 are not used as a render result. |
| 17:00:48 | Actual headless Chromium, same legacy singular variant URL, waited for visible H1 | 301 then 200; rendered route content | Final URL: `https://drywalltoolbox.com/products/columbia-hot-mud-pump?variant=36919`; title `Columbia Hot Mud Pump - Tall Boy | Drywall Toolbox`; canonical is the base plural URL; H1 `Columbia Hot Mud Pump - Tall Boy`; `#root` text 2,118 characters; zero page errors. |

## Interpretation

The Python direct-request results show a reproducible response difference for this one product route: default `requests` received 403 once and a Chrome User-Agent sent by `requests` received 502 three times, while the audit User-Agent received redirect-plus-200 three times. Actual Chromium browser navigation succeeded and rendered both the product and its variant. Therefore the 403/502 outcomes are not evidence that a normal browser or Googlebot receives those responses. User-Agent alone has not been isolated from HTTP/TLS client fingerprint, edge routing, cache behavior, or request timing.

The legacy singular URL in this sample redirects to the plural route, and the selected variant view declares the base plural product as canonical. This is observed behavior for one URL only. It does not establish Google's selected canonical or a sitewide legacy-URL defect.

## Search Console legacy URL cohort

The 2026-09-14 through 2026-12-13 Site Kit page-performance result contained 31 singular `/product/` URL rows (52 impressions). Each exact URL from those rows was then opened in actual headless Chromium from 2026-12-14 17:04:07 through 17:05:44 UTC. All 31/31 (100% of this observed cohort) returned a 301 from the singular path to a plural `/products/` path, then a final 200; all had a visible H1, a plural canonical, and zero page errors. Exact per-URL timestamps, redirects, final URL, title, canonical, rendered H1 and text length are recorded in `legacy-url-browser-evidence.jsonl`.

The same GSC period returned 60 plural product page rows with 101 impressions and 3 clicks. After removing variation query strings, those rows represent 54 distinct base product paths, all in the 665-product sitemap inventory. A three-call fixed-window repeat returned the same 99 page-row set, totals, and product path count. The joined URL-level cohort in `gsc-zero-impression-sitemap-products.jsonl` records the other 611 sitemap product URLs (91.88%) that had no page-dimension row in that period, with each URL's exact sitemap HTTP timestamp/status/headers, raw HTML and canonical signals, and settled browser evidence. “No page-dimension row” means no reported impressions in the selected report window; it is not evidence that the URL is absent from Google's index.

The active repository routing source contains `RewriteRule ^product/([^/]+)/?$ /products/$1 [R=301,L]` in both `frontend/.htaccess` and `drywalltoolbox/.htaccess`. Their SHA-256 values matched at inspection (`52D14B3EBBCE23CB820DE09685CC0333FFB930DF4E2B1C3B7260A9C69719DFA7`); `frontend/scripts/assert-build-routing.cjs` checks that the production-emitted rule is aligned with those sources. The live 301 destinations observed for all 31 paths match that rule's intended same-slug redirect. This supports the `/product/` to `/products/` transition as intentional route consolidation, not a demonstrated redirect or render defect. The active live file's hash was not independently read from SiteGround.

These performance rows are not proof that the 31 source URLs are indexed. The redirect pattern makes the plural target the declared current destination, but Google's selected canonical and last crawl for each URL remain unverified pending URL Inspection.

**Suspected owner:** SiteGround CDN / hosting edge or request-profile handling is the next layer to correlate. **Confidence:** High in the recorded responses; low that the observed discrepancy affects Googlebot; root cause remains unconfirmed. The differing `X-CE` edge identifiers and absence of hosting logs prevent causal attribution.

## Verification still required

- Correlate exact request timestamps and source addresses against SiteGround CDN/origin logs to determine why direct Python requests received 403/502.
- Obtain verified Googlebot request records and compare the observed URLs, status, cache/edge behavior, and response variant.
- Inspect the 31 singular product URL rows through Search Console URL Inspection to record Google's crawl and selected canonical, not just the user-declared redirect/canonical.
- Repeat this controlled sample from an authorized external network if provider logs indicate edge or source-IP variance.

