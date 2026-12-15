# SEO root-cause audit

`seo_root_cause_audit.py` is a local, read-only Python CLI for tracing public URL discovery and crawl behavior across sitemap, raw HTTP, rendered DOM, Search Console exports, and production access logs. It does not emulate Googlebot or infer index status from missing performance rows.

## Requirements

Raw HTTP crawling and offline evidence correlation use the Python standard library. Browser rendering is optional and uses Playwright:

```powershell
python -m pip install -r scripts/launch-readiness/seo_root_cause_audit.requirements.txt
python -m playwright install chromium
```

## Run a bounded local capture

From the repository root:

```powershell
python scripts/launch-readiness/seo_root_cause_audit.py `
  --limit 20 `
  --discover-links `
  --link-depth 1 `
  --link-max-urls 100 `
  --workers 4 `
  --out docs/work/seo-root-cause-audit/local-sample
```

`--limit 0` (the default) fetches every URL found in the sitemap index. Link discovery is a separate bounded same-origin crawl; its sitemap overlap calculation uses the complete sitemap inventory, even when the source-page fetch has a limit. Add `--render-browser` for Playwright-rendered DOM and link evidence. Add `--render-limit N` to bound the render pass independently. `--user-agent-compare` compares header strings only; it does not verify Googlebot. `--probe-not-found` checks one generated unknown route for HTTP 404 versus possible soft-404 behavior.

The collector writes `summary.json`, `url-evidence.jsonl`, and `infrastructure-probe.json`. Optional passes write their own evidence and summary files. A partial `--limit` run reports only its fetched source-page population; it must not be described as a complete site audit.

## Correlate saved evidence offline

The correlation pass makes no site requests. It accepts normalized performance JSON (`start_date`, `end_date`, `captured_at_utc`, `rows`) or the saved Site Kit JSON shape (`query` plus `performance.rows`):

```powershell
python scripts/launch-readiness/seo_root_cause_audit.py `
  --correlate-only `
  --input-url-evidence docs/work/seo-root-cause-audit/local-sample/url-evidence.jsonl `
  --input-rendered-links docs/work/seo-root-cause-audit/local-sample/rendered-link-discovery.jsonl `
  --input-gsc-performance docs/work/seo-root-cause-audit/search-console-page-performance.json `
  --input-gsc-inspection docs/work/seo-root-cause-audit/url-inspection.jsonl `
  --input-access-log docs/work/seo-root-cause-audit/siteground-access.log `
  --out docs/work/seo-root-cause-audit/correlation
```

Only supply evidence files that exist. Omit `--input-gsc-inspection` or `--input-access-log` when unavailable; the output explicitly labels those checks `not_tested`. A request refused by Search Console is recorded as `request_refused`, distinct from a check that was never attempted. A missing Search Console performance row is never interpreted as an indexing verdict.

Search Console export ZIPs are accepted directly: pass the Performance ZIP to `--input-gsc-performance`, the Coverage ZIP to `--input-gsc-coverage-summary`, and the Coverage Drilldown ZIP to `--input-gsc-coverage-drilldown`. The importer preserves `Filters.csv`, joins drilldown URLs against the sitemap crawl, and records archive hashes. Coverage exports provide a report date but no time-of-day timestamp; `Last crawled` is preserved, and `1969-12-31` is labeled as an export sentinel rather than a verified crawl time. Summary counts without URL drilldowns remain report-level counts and are not assigned invented URL identities.

The correlation pass writes `systemic-findings.json`. It groups URL-level signals such as HTTP failures, robots exclusions, sitemap/noindex policy conflicts, canonical mismatches, exact duplicate response bodies, raw-versus-rendered content gaps, rendered routes without incoming anchors, anchors added only after rendering, missing page-performance rows, Google-selected canonical conflicts, and verified Googlebot HTTP errors. Findings include the affected URL count and percentage, timestamps, HTTP response/headers, extracted raw HTML, rendered DOM evidence when captured, expected and observed behavior, suspected owner, confidence, and outstanding verification. A pattern that needs complete rendered coverage stays `not_tested` when the anchor list is missing or the population is partial.

### Search Console input

Page performance JSON must contain rows with `keys: ["https://…"]`, `clicks`, `impressions`, `ctr`, and `position`. A saved Site Kit response may be passed directly when it contains `query.start_date`, `query.end_date`, and `performance.rows`. URL Inspection is JSONL, one observation per line, with a fully qualified `inspection_url`, an `observed_at_utc` timestamp, and either an `inspectionResult` payload or a `tool_error`/`error` field. Do not replace an access refusal with an empty successful response.

### Production access logs

Use Apache/Nginx combined format or JSONL with client IP, timestamp, request URL/target, status, and User-Agent fields. JSONL accepts `client_ip`/`remote_addr`, `timestamp_utc`/`timestamp`, `request_url`/`url`/`request_target`, `status`, `user_agent`/`http_user_agent`, optional `method`, `bytes`, and `cache_status`. The script counts Googlebot requests only when both the source IP is in Google's published common-crawler ranges and the User-Agent contains `Googlebot`. It redacts sensitive query parameter values in persisted URLs. Pass `--google-ip-ranges path/to/common-crawlers.json` to use a saved range file; otherwise it fetches Google's current published range document when log correlation is requested.

## Local validation

Run the offline parser and input-contract tests with:

```powershell
python -m unittest discover -s scripts/launch-readiness/tests -p 'test_seo_root_cause_audit.py' -v
```

The tests use synthetic Search Console and access-log fixtures. They validate parsing and classification only; they are not production Google evidence.
