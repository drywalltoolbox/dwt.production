# DTB technical indexing audit

Target: https://drywalltoolbox.com
Started: 2026-12-17T14:05:54.698669+00:00
Finished: 2026-12-17T14:07:40.865910+00:00

## Coverage

- sitemap_urls: 788
- eligible_sitemap_urls: 788
- sitemap_attempted: 106
- sitemap_successful_html: 103
- discovered: 842
- html_attempted: 106
- html_successful: 103
- public_unattempted: 736
- render_requested: True
- render_attempted: 0
- render_successful: 0
- render_scope_limited: 0
- render_error: 
- bot_simulation_attempted: 0
- resource_checks: 0
- http_requests: 116
- stop_reason: Three consecutive HTTP 5xx responses
- sitemap_discovery_complete: True
- graph_limited: False
- inventory_limited: False
- final_response_ms_median: 922
- final_response_ms_p95: 1437

## Findings by distinct URL

| Severity | Finding | URLs | Suspected owner |
|---|---|---:|---|
| high | expected_non_200 | 3 | routing |
| high | http_access_failure | 3 | hosting/routing |
| warning | thin_or_shell | 3 | rendering/content |

## Coverage by URL family

| Family | Inventory | Sitemap | HTML attempted | HTML documents | Render attempted |
|---|---:|---:|---:|---:|---:|
| calculators | 1 | 1 | 1 | 1 | 0 |
| catalog | 1 | 1 | 1 | 0 | 0 |
| catalogues | 3 | 1 | 1 | 1 | 0 |
| category | 33 | 30 | 30 | 30 | 0 |
| contact | 1 | 1 | 1 | 1 | 0 |
| help | 4 | 4 | 4 | 3 | 0 |
| home | 1 | 1 | 1 | 1 | 0 |
| parts | 113 | 65 | 65 | 65 | 0 |
| policies | 1 | 1 | 1 | 1 | 0 |
| privacy-policy | 1 | 1 | 1 | 0 | 0 |
| product_or_catalog | 677 | 677 | 0 | 0 | 0 |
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
