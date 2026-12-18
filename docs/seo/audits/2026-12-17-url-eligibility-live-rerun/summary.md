# DTB technical indexing audit

Target: https://drywalltoolbox.com
Started: 2026-12-17T23:30:19.431510+00:00
Finished: 2026-12-17T23:49:55.734602+00:00

## Coverage

- sitemap_urls: 1129
- eligible_sitemap_urls: 1129
- sitemap_attempted: 1129
- sitemap_successful_html: 1126
- discovered: 1226
- html_attempted: 1226
- html_successful: 1223
- public_unattempted: 0
- render_requested: False
- render_attempted: 0
- render_successful: 0
- render_scope_limited: 0
- render_error: 
- bot_simulation_attempted: 0
- resource_checks: 50
- http_requests: 1335
- stop_reason: 
- sitemap_discovery_complete: True
- graph_limited: False
- inventory_limited: False
- final_response_ms_median: 937
- final_response_ms_p95: 1219

## Findings by distinct URL

| Severity | Finding | URLs | Suspected owner |
|---|---|---:|---|
| high | expected_non_200 | 3 | routing |
| high | http_access_failure | 3 | hosting/routing |
| high | canonical_target_problem | 2 | SEO metadata |
| warning | thin_or_shell | 2 | rendering/content |
| warning | redirecting_internal_link | 1 | frontend/navigation |
| info | product_schema_not_observed | 26 | SEO metadata |
| info | linked_self_canonical_not_in_sitemap | 16 | SEO/sitemap |

## Coverage by URL family

| Family | Inventory | Sitemap | HTML attempted | HTML documents | Render attempted |
|---|---:|---:|---:|---:|---:|
| calculators | 1 | 1 | 1 | 1 | 0 |
| catalog | 1 | 1 | 1 | 0 | 0 |
| catalogues | 3 | 1 | 3 | 3 | 0 |
| category | 56 | 30 | 56 | 56 | 0 |
| contact | 1 | 1 | 1 | 1 | 0 |
| help | 4 | 4 | 4 | 3 | 0 |
| home | 1 | 1 | 1 | 1 | 0 |
| parts | 120 | 79 | 120 | 120 | 0 |
| policies | 1 | 1 | 1 | 1 | 0 |
| privacy-policy | 1 | 1 | 1 | 0 | 0 |
| product_or_catalog | 1030 | 1004 | 1030 | 1030 | 0 |
| repairs | 3 | 2 | 3 | 3 | 0 |
| return-policy | 1 | 1 | 1 | 1 | 0 |
| returns | 1 | 0 | 1 | 1 | 0 |
| shipping-policy | 1 | 1 | 1 | 1 | 0 |
| terms-of-service | 1 | 1 | 1 | 1 | 0 |

## Priority investigations

- expected_non_200 — inspect routing. Example https://drywalltoolbox.com/help.
- http_access_failure — inspect hosting/routing. Example https://drywalltoolbox.com/help.
- canonical_target_problem — inspect SEO metadata. Example https://drywalltoolbox.com/repairs/start.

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
