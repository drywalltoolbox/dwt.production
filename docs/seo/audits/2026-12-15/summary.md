# DTB technical indexing audit

Target: https://drywalltoolbox.com
Started: 2026-12-15T07:12:42.532748+00:00
Finished: 2026-12-15T07:12:50.216081+00:00

## Coverage

- sitemap_urls: 777
- eligible_sitemap_urls: 777
- sitemap_attempted: 3
- sitemap_successful_html: 1
- discovered: 778
- html_attempted: 3
- html_successful: 1
- public_unattempted: 775
- render_requested: False
- render_attempted: 0
- render_successful: 0
- render_scope_limited: 0
- render_error: 
- bot_simulation_attempted: 0
- resource_checks: 0
- http_requests: 11
- stop_reason: Three consecutive HTTP 5xx responses
- sitemap_discovery_complete: True
- graph_limited: False
- inventory_limited: False
- final_response_ms_median: 157
- final_response_ms_p95: 157

## Findings by distinct URL

| Severity | Finding | URLs | Suspected owner |
|---|---|---:|---|
| high | expected_non_200 | 2 | routing |
| high | http_access_failure | 2 | hosting/routing |

## Coverage by URL family

| Family | Inventory | Sitemap | HTML attempted | HTML documents | Render attempted |
|---|---:|---:|---:|---:|---:|
| calculators | 1 | 1 | 0 | 0 | 0 |
| catalog | 1 | 1 | 1 | 0 | 0 |
| category | 30 | 30 | 0 | 0 | 0 |
| contact | 1 | 1 | 0 | 0 | 0 |
| help | 4 | 4 | 1 | 0 | 0 |
| home | 1 | 1 | 1 | 1 | 0 |
| parts | 59 | 59 | 0 | 0 | 0 |
| policies | 1 | 1 | 0 | 0 | 0 |
| privacy-policy | 1 | 1 | 0 | 0 | 0 |
| product_or_catalog | 673 | 673 | 0 | 0 | 0 |
| repairs | 3 | 2 | 0 | 0 | 0 |
| return-policy | 1 | 1 | 0 | 0 | 0 |
| shipping-policy | 1 | 1 | 0 | 0 | 0 |
| terms-of-service | 1 | 1 | 0 | 0 | 0 |

## Priority investigations

- expected_non_200 — inspect routing. Example https://drywalltoolbox.com/help.
- http_access_failure — inspect hosting/routing. Example https://drywalltoolbox.com/help.

## Interpretation limits

- This audit cannot determine Google's indexing or ranking decisions.
- Googlebot simulation, if enabled, does not verify Googlebot access.
- Browser rendering uses a restricted, rate-limited same-origin transport. Blocked resources and timing can affect results.
- Thin content, duplicate content, soft 404 and missing-link findings are candidates for review.
- Structured data is checked for JSON parsing and type/field inventory, not rich-result eligibility.
- Samples and untested URLs are not passes. Suspected owners require source tracing.
- Use Search Console and verified server logs for actual search-engine evidence.
- Response timings cover the final HTTP attempt, excluding pacing and retries. They are local measurements, not Core Web Vitals.
- Missing sitemap entries and schema presence are review candidates. Confirm intended page eligibility and route type.
