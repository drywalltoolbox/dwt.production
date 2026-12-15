# DTB Technical Indexing Audit 3.1

Read-only diagnostics for the public Drywall Toolbox storefront. The audit gathers HTTP, sitemap, robots, canonical, link and optional mobile-rendering evidence. It does not modify WordPress, submit URLs to Google, or establish actual indexing status.

## Install

Use Python 3.10 or newer. Extract the package into a working directory. In PowerShell, from that directory

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

For Chromium rendering, also install the optional dependencies

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-browser.txt
.\.venv\Scripts\python.exe -m playwright install chromium
~~~

On macOS/Linux use .venv/bin/python in place of .\.venv\Scripts\python.exe. Playwright may require additional OS packages on Linux.

## Run

Quick HTTP-only review

~~~powershell
.\.venv\Scripts\python.exe dtb_indexing_audit.py --quick --no-render --out audit-quick
~~~

Standard audit with a bounded mobile sample

~~~powershell
.\.venv\Scripts\python.exe dtb_indexing_audit.py --out audit-standard
~~~

Focused priority routes

~~~powershell
.\.venv\Scripts\python.exe dtb_indexing_audit.py --quick --no-render --seed /products/ --seed /schematics/ --seed /repairs/ --out audit-priority
~~~

Full HTML discovery with a bounded browser sample

~~~powershell
.\.venv\Scripts\python.exe dtb_indexing_audit.py --full --render-limit 30 --delay 1 --out audit-deep
~~~

Use a new output directory for every run. Quick mode permits 100 HTML URLs and 3 rendered samples, standard permits 2,000 and 12, and full permits 25,000 and 80. These are ceilings, not completion guarantees. The global request budget and stop conditions apply to every mode. A quick run can discover more URLs than it can fetch and return 2.

--simulate-googlebot --bot-limit 10 enables an optional user-agent comparison. This does not authenticate Googlebot. --infrastructure adds direct DNS and TLS observations, which may differ from proxy-routed HTTP. --help lists limits and options.

The browser permits a small set of public catalog reads. If a verified read-only REST endpoint is required, repeat --public-api-path with its exact path, without a query or trailing slash. The operator must confirm the endpoint's behavior in active source first. Robots restrictions still apply. No wildcard prefixes are accepted. Use --chromium-executable PATH for a compatible local Chromium installation.

## Safety and interpretation

Requests are paced, size-limited and globally budgeted. Redirects are checked before following. Private, transactional, ambiguous and unsupported query routes are excluded. The audit uses anonymous requests, does not retain cookies and respects the audit client's robots policy. Googlebot policy is reported separately. Unknown robots policies fail closed except a 404/410 robots file.

Transient transport failures and 502/504 responses receive bounded retries. A 429/503, three consecutive 5xx responses or a detected challenge stops the audit. Challenge detection includes cf-mitigated and document markers. No Cloudscraper or automatic challenge solving is used. Ask the site operator to review security logs and approved access if blocked.

Browser contexts are fresh per page. Requests pass through the same guarded transport. External resources, unapproved API calls, WebSockets, service workers and non-read methods are blocked. Only content type is forwarded to the browser, so CSP, cookie-dependent behavior and third-party rendering are outside this diagnostic's scope. Redirected browser requests are blocked. The browser deadline limits admission of new requests, not total wall-clock execution. Critical blocked requests mark the render scope limited. Use an ordinary authorized browser session for full UX verification.

Canonical cycles, missing sitemap entries, duplicate content, soft 404s and thin pages require interpretation. Product schema presence is a heuristic and does not establish rich-result eligibility. Link findings describe the observed graph, which may be incomplete. Response timing percentiles measure the final HTTP attempt without pacing or retries, and do not measure Core Web Vitals. Verify indexing in Search Console and Googlebot access with verified server logs.

## Reports

| File | Contents |
|---|---|
| summary.md | Coverage, findings, URL-family breakdown and priority investigations |
| pages.csv | URL states, metadata, link depth and render status |
| findings.csv | Severity, evidence type, observation and suspected owner |
| links.csv | Observed internal link graph |
| evidence.json | Detailed responses, sitemap and robots evidence, timings and coverage |

Review reports before sharing. They contain public URLs and metadata. CSV fields are escaped against common spreadsheet formula prefixes.

Exit 0 means no high/critical findings in completed configured checks. Exit 1 means high/critical findings. Exit 2 means coverage is incomplete, execution stopped, or a required check failed. Inspect the reports for the reason. Sampling never establishes full-site browser coverage.

## Regression tests

The test suite uses a loopback HTTP fixture. Run it locally after installing the core dependencies

~~~powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
~~~

To include the optional Chromium integration test, install browser dependencies and set DTB_TEST_CHROMIUM to a compatible Chromium executable path before running the tests. The browser test is otherwise skipped.

## Repository placement

This package lives in `scripts/seo/`. Reports should be written to a new directory. Review public URL and metadata evidence before committing or sharing it.

## Verification status

The DTB integration fixes missing canonical destination fields and suppresses orphan findings for incomplete HTML graphs. All 13 local fixture tests passed, including the optional browser test using Edge. A production run may stop early on repeated 5xx responses. Exit 2 indicates incomplete coverage. See `docs/seo/audits/2026-12-15-investigation.md` for the investigation and its limits.

## Search Console URL Inspection

`gsc_inspect.py` reads Google’s stored URL Inspection results using local gcloud application-default credentials. The credentials must have Search Console access. The tool never saves tokens or requests indexing.

```powershell
python scripts/seo/gsc_inspect.py --urls docs/seo/audits/2026-12-15/gsc-inspection-urls.txt --out gsc-sample-new.json --limit 27
```

Use `--workers 1` through `6` for bounded concurrency. The tool writes a JSONL checkpoint alongside the output and stops scheduling after an API error. Use a new output path for each run. Google’s per-site limit is 2,000 inspections per day and 600 per minute. Account for other users of the property.

## Crawler log correlation

`gsc_crawler_logs.py` aggregates combined-format access logs against Google's published common-crawler IP ranges and the saved URL Inspection results. Supply non-overlapping logs with client IPs. Optional PHP errors are matched to server failures by UTC second. The report omits client IPs and query strings.

```powershell
python scripts/seo/gsc_crawler_logs.py --ranges common-crawlers.json --inspection gsc-sitemap-inspection.json --logs access.log --php-errors php_error_log.txt --out crawler-summary-new.json
```

Download the current range list using [Google's verification guidance](https://developers.google.com/crawling/docs/crawlers-fetchers/verify-google-requests). A timestamp match does not prove request-level causation. Keep raw logs outside version control.
