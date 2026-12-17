# DTB technical indexing audit

Target: https://drywalltoolbox.com
Started: 2026-12-17T14:11:49.224871+00:00
Finished: 2026-12-17T14:41:32.138727+00:00

## Coverage

- sitemap_urls: 788
- eligible_sitemap_urls: 788
- sitemap_attempted: 788
- sitemap_successful_html: 785
- discovered: 897
- html_attempted: 897
- html_successful: 870
- public_unattempted: 0
- render_requested: True
- render_attempted: 80
- render_successful: 0
- render_scope_limited: 80
- render_error: 
- bot_simulation_attempted: 0
- resource_checks: 50
- http_requests: 2524
- stop_reason: 
- sitemap_discovery_complete: True
- graph_limited: False
- inventory_limited: False
- final_response_ms_median: 922.0
- final_response_ms_p95: 1453

## Findings by distinct URL

| Severity | Finding | URLs | Suspected owner |
|---|---|---:|---|
| high | broken_internal_link | 6 | frontend/content |
| high | canonical_target_problem | 3 | SEO metadata |
| high | expected_non_200 | 3 | routing |
| high | http_access_failure | 3 | hosting/routing |
| warning | render_title_changed | 55 | React/SEO |
| warning | redirecting_internal_link | 22 | frontend/navigation |
| warning | thin_or_shell | 3 | rendering/content |
| warning | render_canonical_changed | 2 | React/SEO |
| warning | javascript_content_dependency | 1 | React/server HTML |
| info | browser_scope_limited | 80 | audit/rendering |
| info | large_rendered_content_gain | 9 | React/server HTML |
| info | product_schema_not_observed | 8 | SEO metadata |

## Coverage by URL family

| Family | Inventory | Sitemap | HTML attempted | HTML documents | Render attempted |
|---|---:|---:|---:|---:|---:|
| calculators | 1 | 1 | 1 | 1 | 1 |
| catalog | 1 | 1 | 1 | 0 | 0 |
| catalogues | 3 | 1 | 3 | 3 | 3 |
| category | 56 | 30 | 56 | 56 | 21 |
| contact | 1 | 1 | 1 | 1 | 1 |
| help | 4 | 4 | 4 | 3 | 3 |
| home | 1 | 1 | 1 | 1 | 1 |
| parts | 117 | 65 | 117 | 93 | 21 |
| policies | 1 | 1 | 1 | 1 | 1 |
| privacy-policy | 2 | 1 | 2 | 1 | 0 |
| product_or_catalog | 701 | 677 | 701 | 701 | 21 |
| repairs | 4 | 2 | 4 | 4 | 3 |
| return-policy | 1 | 1 | 1 | 1 | 1 |
| returns | 1 | 0 | 1 | 1 | 1 |
| shipping-policy | 1 | 1 | 1 | 1 | 1 |
| terms-of-service | 2 | 1 | 2 | 2 | 1 |

## Priority investigations

- broken_internal_link — inspect frontend/content. Example https://drywalltoolbox.com/parts/columbia-tools-parts/angle-head-parts.
- canonical_target_problem — inspect SEO metadata. Example https://drywalltoolbox.com/privacy-policy/.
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
