#!/usr/bin/env python3
"""Local, read-only Google Search Console research and marketing reports."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import re
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo

import google.auth
from google.auth.transport.requests import AuthorizedSession
from google.auth.exceptions import DefaultCredentialsError, RefreshError
from requests import RequestException

API = "https://searchconsole.googleapis.com"
READ_SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
WRITE_SCOPE = "https://www.googleapis.com/auth/webmasters"
DEFAULT_PROPERTY = "sc-domain:drywalltoolbox.com"
DEFAULT_BRAND_TERMS = ("drywall toolbox", "drywalltoolbox")
MAX_ROWS = 25_000


class GscError(RuntimeError):
    pass


def gsc_session(write: bool = False) -> AuthorizedSession:
    scopes = [READ_SCOPE]
    if write:
        scopes.append(WRITE_SCOPE)
    try:
        credentials, _ = google.auth.default(scopes=scopes)
        return AuthorizedSession(credentials)
    except (DefaultCredentialsError, RefreshError) as exc:
        raise GscError(
            "Google ADC credentials were not found or could not refresh. Run "
            "gcloud auth application-default login, then retry."
        ) from exc


def api(session: AuthorizedSession, method: str, path: str, *, params=None, body=None):
    try:
        response = session.request(method, API + path, params=params, json=body, timeout=45)
    except RefreshError as exc:
        raise GscError("ADC could not refresh. Re-run gcloud auth application-default login and retry.") from exc
    except RequestException as exc:
        raise GscError(f"Search Console request failed ({type(exc).__name__}). Check the network and retry.") from exc
    if not response.ok:
        detail = ""
        try:
            detail = response.json().get("error", {}).get("message", "")
        except (ValueError, AttributeError):
            pass
        # Keep errors useful while avoiding accidental output of authorization headers or token values.
        detail = re.sub(r"(?i)(bearer\s+)\S+", r"\1[redacted]", detail)[:600]
        if response.status_code == 403 and "insufficient authentication scopes" in detail.lower():
            detail += (
                " For sitemap submission, reauthorize ADC with the webmasters write scope; "
                "read-only commands need only webmasters.readonly."
            )
        raise GscError(f"Search Console API returned HTTP {response.status_code}: {detail or response.reason}")
    if not response.content:
        return {}
    try:
        return response.json()
    except ValueError as exc:
        raise GscError("Search Console returned an unexpected non-JSON response.") from exc


def path_property(property_name: str) -> str:
    return quote(property_name, safe="")


def property_path(property_name: str) -> str:
    return f"/webmasters/v3/sites/{path_property(property_name)}"


def validate_inspection_url(url: str, property_name: str):
    try:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme.lower() != "https" or not host or parsed.username or parsed.password:
            raise ValueError
        if property_name.startswith("sc-domain:"):
            domain = property_name.removeprefix("sc-domain:").lower().rstrip(".")
            if host != domain and not host.endswith("." + domain):
                raise ValueError
            return
        prop = urlsplit(property_name)
        prop_host = (prop.hostname or "").lower().rstrip(".")
        if (prop.scheme.lower() != "https" or host != prop_host
                or not parsed.path.startswith(prop.path or "/")):
            raise ValueError
    except (ValueError, UnicodeError) as exc:
        raise GscError(f"URL must be HTTPS and belong to the selected Search Console property: {property_name}") from exc


def sites(session):
    return api(session, "GET", "/webmasters/v3/sites").get("siteEntry", [])


def recent_window(days: int, compare: bool):
    today_local = dt.datetime.now(ZoneInfo("America/Chicago")).date()
    end = today_local - dt.timedelta(days=3)  # Avoid the freshest, often incomplete days.
    start = end - dt.timedelta(days=days - 1)
    previous_end = start - dt.timedelta(days=1)
    previous_start = previous_end - dt.timedelta(days=days - 1)
    return (start, end, previous_start, previous_end) if compare else (start, end, None, None)


def query_rows(session, prop, start, end, dimensions, limit=MAX_ROWS):
    path = property_path(prop) + "/searchAnalytics/query"
    collected = []
    offset = 0
    while len(collected) < limit:
        page_size = min(MAX_ROWS, limit - len(collected))
        body = {
            "startDate": start.isoformat(),
            "endDate": end.isoformat(),
            "type": "web",
            "dataState": "final",
            "dimensions": dimensions,
            "rowLimit": page_size,
            "startRow": offset,
        }
        page = api(session, "POST", path, body=body).get("rows", [])
        collected.extend(page)
        if len(page) < page_size:
            return collected, False
        offset += len(page)
    return collected, True


def csv_safe(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value
    text = "" if value is None else str(value)
    if text.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def write_csv(path: Path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: csv_safe(row.get(key)) for key in fields})


def row_dicts(rows, dimensions):
    output = []
    for row in rows:
        item = {key: value for key, value in zip(dimensions, row.get("keys", []))}
        item.update({"clicks": row.get("clicks", 0), "impressions": row.get("impressions", 0),
                     "ctr": row.get("ctr", 0), "position": row.get("position", 0)})
        output.append(item)
    return output


def metrics(rows):
    clicks = sum(r.get("clicks", 0) for r in rows)
    impressions = sum(r.get("impressions", 0) for r in rows)
    return {"clicks": clicks, "impressions": impressions,
            "ctr": clicks / impressions if impressions else 0,
            "position": (sum(r.get("position", 0) * r.get("impressions", 0) for r in rows) / impressions
                         if impressions else 0)}


def period_comparison(current, previous):
    before = metrics(previous)
    after = metrics(current)
    for key in ("clicks", "impressions", "ctr", "position"):
        after[key + "_change"] = after[key] - before[key]
        after[key + "_change_pct"] = (
            (after[key] - before[key]) / before[key] * 100 if before[key] else None
        )
    return before, after


def change_rows(current, previous, dimensions):
    def keyed(rows):
        return {tuple(row.get(key, "") for key in dimensions): row for row in rows}

    current_by_key, previous_by_key = keyed(current), keyed(previous)
    changes = []
    for identity in current_by_key.keys() | previous_by_key.keys():
        now = current_by_key.get(identity, {})
        before = previous_by_key.get(identity, {})
        item = {key: value for key, value in zip(dimensions, identity)}
        for metric in ("clicks", "impressions", "ctr", "position"):
            new_value, old_value = now.get(metric, 0), before.get(metric, 0)
            item[metric + "_current"] = new_value
            item[metric + "_previous"] = old_value
            item[metric + "_change"] = new_value - old_value
        item["change_read"] = (
            "Newly observed" if not before else "No longer observed" if not now else
            "Growing" if item["clicks_change"] > 0 or item["impressions_change"] > 0 else
            "Declining" if item["clicks_change"] < 0 or item["impressions_change"] < 0 else "Stable"
        )
        changes.append(item)
    return sorted(changes, key=lambda row: (row["clicks_change"], row["impressions_change"]), reverse=True)


def median_ctr_by_position(rows):
    buckets = defaultdict(list)
    for row in rows:
        pos = row.get("position", 0)
        if row.get("impressions", 0) >= 10 and pos > 0:
            bucket = min(10, max(1, math.ceil(pos / 3)))
            buckets[bucket].append(row.get("ctr", 0))
    return {bucket: statistics.median(values) for bucket, values in buckets.items() if len(values) >= 5}


def opportunity_rows(rows, dimension, minimum_impressions=100):
    baselines = median_ctr_by_position(rows)
    found = []
    for row in rows:
        pos, impressions = row.get("position", 0), row.get("impressions", 0)
        bucket = min(10, max(1, math.ceil(pos / 3))) if pos > 0 else 0
        baseline = baselines.get(bucket)
        if baseline is None or impressions < minimum_impressions or row.get("ctr", 0) >= baseline:
            continue
        gap = baseline - row.get("ctr", 0)
        record = {"impressions": impressions,
                      "clicks": row.get("clicks", 0), "ctr_pct": round(row.get("ctr", 0) * 100, 2),
                      "position": round(pos, 1), "peer_median_ctr_pct": round(baseline * 100, 2),
                      "estimated_click_gap": round(impressions * gap, 1),
                      "interpretation": "CTR trails this report's position-band median; review snippet relevance and intent match."}
        if dimension == "query-page":
            record.update({"query": row.get("query", ""), "page": row.get("page", "")})
        else:
            record[dimension] = row.get(dimension, "")
        found.append(record)
    return sorted(found, key=lambda row: row["estimated_click_gap"], reverse=True)


def query_brand_split(rows, brand_terms):
    terms = tuple(term.casefold() for term in brand_terms if term.strip())
    buckets = {"branded": [], "non_branded": []}
    for row in rows:
        query = row.get("query", "").casefold()
        bucket = "branded" if any(term in query for term in terms) else "non_branded"
        buckets[bucket].append(row)
    return {name: metrics(group) for name, group in buckets.items()}


def label_for_query(row):
    pos = row.get("position", 0)
    ctr = row.get("ctr", 0)
    if row.get("impressions", 0) >= 100 and 4 <= pos <= 20:
        return "SEO opportunity: visible but outside top results; assess intent match and page depth"
    if row.get("impressions", 0) >= 100 and pos <= 10 and ctr < 0.02:
        return "Snippet opportunity: meaningful impressions with low CTR; review title and description"
    if row.get("clicks", 0) >= 10:
        return "Proven demand: protect the landing page and improve its next-step conversion"
    return "Research: inspect the query intent and the page currently receiving impressions"


def query_intent(query, brand_terms):
    value = query.casefold()
    if any(term.casefold() in value for term in brand_terms if term.strip()):
        return "branded"
    if re.search(r"\b(repair|repairs|service|servicing|fix|technician|quote)\b", value):
        return "service / repair"
    if re.search(r"\b(buy|shop|price|cost|order|replacement|for sale|tool|kit|parts?)\b", value):
        return "commercial / product"
    if re.search(r"\b(how|what|why|guide|best|review|vs|compatible|compatibility)\b", value):
        return "informational / research"
    return "general / needs review"


def report_dir(value, label="report"):
    if value:
        return Path(value).resolve()
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    return Path("scripts/reports/search-console") / f"{stamp}-{label}"


def fmt_pct(value):
    return f"{value * 100:.2f}%"


def command_status(args, session):
    entries = sites(session)
    print(f"Accessible Search Console properties: {len(entries)}")
    for entry in entries:
        print(f"  {entry.get('siteUrl')}  [{entry.get('permissionLevel')}]")


def command_sitemaps(args, session):
    payload = api(session, "GET", property_path(args.property) + "/sitemaps")
    rows = payload.get("sitemap", [])
    print(f"Sitemaps recorded for {args.property}: {len(rows)}")
    if not rows:
        print("No submitted sitemap entries were returned for this property.")
        return
    for row in rows:
        print(f"- {row.get('path')} | pending={row.get('isPending')} | errors={row.get('errors', 0)} "
              f"| warnings={row.get('warnings', 0)} | downloaded={row.get('lastDownloaded', 'unknown')}")


def command_inspect(args, session):
    validate_inspection_url(args.url, args.property)
    result = api(session, "POST", "/v1/urlInspection/index:inspect", body={
        "inspectionUrl": args.url, "siteUrl": args.property, "languageCode": "en-US"})
    data = result.get("inspectionResult", {})
    status = data.get("indexStatusResult", {})
    mobile = data.get("mobileUsabilityResult", {})
    rich = data.get("richResultsResult", {})
    print(f"URL: {args.url}")
    print(f"Verdict: {status.get('verdict', 'unknown')}")
    print(f"Coverage: {status.get('coverageState', 'unknown')}")
    print(f"Robots: {status.get('robotsTxtState', 'unknown')} | page indexing: {status.get('indexingState', 'unknown')}")
    print(f"Google canonical: {status.get('googleCanonical', 'not reported')}")
    print(f"Last crawl: {status.get('lastCrawlTime', 'not reported')} | fetch: {status.get('pageFetchState', 'unknown')}")
    print(f"Mobile usability: {mobile.get('verdict', 'not reported')} | rich results: {rich.get('verdict', 'not reported')}")
    print("Evidence is from Google's indexed version. Use URL Inspection in the web UI for live test and Request indexing.")
    if args.json:
        output = Path(args.json)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Inspection JSON saved: {output}")


def command_performance(args, session):
    start, end, prev_start, prev_end = recent_window(args.days, args.compare)
    dimensions = ["query", "page"] if args.dimension == "query-page" else [args.dimension]
    current_raw, current_truncated = query_rows(session, args.property, start, end, dimensions, args.limit)
    current = row_dicts(current_raw, dimensions)
    previous, previous_truncated = [], False
    if args.compare:
        raw, previous_truncated = query_rows(session, args.property, prev_start, prev_end, dimensions, args.limit)
        previous = row_dicts(raw, dimensions)

    out = report_dir(args.out, args.dimension)
    out.mkdir(parents=True, exist_ok=True)
    fields = dimensions + ["clicks", "impressions", "ctr", "position"]
    write_csv(out / f"{args.dimension}-current.csv", current, fields)
    if args.compare:
        write_csv(out / f"{args.dimension}-previous.csv", previous, fields)

    before, after = period_comparison(current, previous) if args.compare else ({}, metrics(current))
    changes = change_rows(current, previous, dimensions) if args.compare else []
    if args.compare:
        change_fields = dimensions + [metric + suffix for metric in ("clicks", "impressions", "ctr", "position")
                                      for suffix in ("_current", "_previous", "_change")] + ["change_read"]
        write_csv(out / "period-changes.csv", changes, change_fields)
    opportunities = opportunity_rows(current, args.dimension)
    opportunity_fields = (["query", "page"] if args.dimension == "query-page" else [args.dimension]) + [
        "impressions", "clicks", "ctr_pct", "position", "peer_median_ctr_pct", "estimated_click_gap", "interpretation"]
    write_csv(out / f"{args.dimension}-ctr-opportunities.csv", opportunities,
              opportunity_fields)
    if args.dimension == "query":
        terms = args.brand_term or list(DEFAULT_BRAND_TERMS)
        annotated = [dict(row, intent=query_intent(row.get("query", ""), terms),
                          marketing_read=label_for_query(row)) for row in current]
        write_csv(out / "query-marketing-review.csv", annotated, fields + ["marketing_read"])
        split = query_brand_split(current, terms)
        intent_summary = {}
        for intent in sorted({row["intent"] for row in annotated}):
            intent_summary[intent] = metrics([row for row in annotated if row["intent"] == intent])
        write_csv(out / "query-intent-summary.csv",
                  [dict(intent=intent, **values) for intent, values in intent_summary.items()],
                  ["intent", "clicks", "impressions", "ctr", "position"])
    else:
        split = None
        intent_summary = None

    summary = {
        "property": args.property, "search_type": "web", "dimension": args.dimension,
        "date_selection_timezone": "America/Chicago",
        "search_console_reporting_timezone": "America/Los_Angeles",
        "current_date_range": {"start": start.isoformat(), "end": end.isoformat()},
        "previous_date_range": ({"start": prev_start.isoformat(), "end": prev_end.isoformat()} if args.compare else None),
        "current": after, "previous": before if args.compare else None,
        "rows_returned": len(current), "current_truncated_at_limit": current_truncated,
        "previous_truncated_at_limit": previous_truncated,
        "notes": ["Search Console reports finalized Web search data in Pacific Time.",
                  "CTR peer comparison is a directional heuristic within this returned dataset, not a ranking promise.",
                  "Totals grouped by query may not reconcile with page totals because Google anonymizes some queries and applies reporting limits."]
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [f"# Search Console {args.dimension.title()} Review", "",
             f"Property: `{args.property}`  ", f"Search type: Web  ",
             f"Current date range: {start} to {end} (window selected using America/Chicago calendar)  ",
             (f"Comparison date range: {prev_start} to {prev_end}  " if args.compare else "Comparison: off  "),
             "Search Console daily aggregation uses America/Los_Angeles date boundaries.", "",
             "## Performance", "",
             f"Clicks: {after['clicks']:.0f}" + (f" ({after['clicks_change_pct']:+.1f}%)" if args.compare and after['clicks_change_pct'] is not None else ""),
             f"Impressions: {after['impressions']:.0f}" + (f" ({after['impressions_change_pct']:+.1f}%)" if args.compare and after['impressions_change_pct'] is not None else ""),
             f"CTR: {fmt_pct(after['ctr'])}" + (f" ({after['ctr_change'] * 100:+.2f} pp)" if args.compare else ""),
             f"Average position: {after['position']:.1f}" + (f" ({after['position_change']:+.1f}; negative is better)" if args.compare else ""), "",
             "## Review priorities", ""]
    if changes:
        positive = [row for row in changes if row["change_read"] in {"Growing", "Newly observed"}]
        negative = [row for row in changes if row["change_read"] == "Declining"]
        lines += ["## Period movers", ""]
        for label, candidates in (("Growing", positive[:5]), ("Declining", sorted(negative, key=lambda row: row["clicks_change"])[:5])):
            if candidates:
                lines.append(f"**{label}**")
                for row in candidates:
                    target = " | ".join(str(row.get(dimension, "")) for dimension in dimensions)
                    lines.append(f"- `{target}` — clicks {row['clicks_change']:+.0f}, impressions {row['impressions_change']:+.0f}.")
                lines.append("")
    if opportunities:
        for item in opportunities[:10]:
            target = (" | ".join(str(item.get(dimension, "")) for dimension in dimensions)
                      if args.dimension == "query-page" else item[args.dimension])
            lines.append(f"- **{target}** — {item['impressions']:.0f} impressions, "
                         f"{item['ctr_pct']:.2f}% CTR vs {item['peer_median_ctr_pct']:.2f}% peer median, "
                         f"position {item['position']:.1f}. {item['interpretation']}")
    else:
        lines.append("No CTR opportunities met the minimum evidence threshold in this returned sample.")
    if split is not None:
        lines += ["", "## Branded and non-branded demand", "",
                  f"Brand terms used: {', '.join(terms)}", "",
                  f"- Branded: {split['branded']['clicks']:.0f} clicks / {split['branded']['impressions']:.0f} impressions ({fmt_pct(split['branded']['ctr'])} CTR)",
                  f"- Non-branded: {split['non_branded']['clicks']:.0f} clicks / {split['non_branded']['impressions']:.0f} impressions ({fmt_pct(split['non_branded']['ctr'])} CTR)",
                  "", "Branded classification is a configurable text match against query strings; check the terms before interpreting this split."]
        lines += ["", "## Search intent mix", ""]
        for intent, totals in sorted(intent_summary.items(), key=lambda entry: entry[1]["impressions"], reverse=True):
            lines.append(f"- **{intent}** — {totals['clicks']:.0f} clicks / {totals['impressions']:.0f} impressions ({fmt_pct(totals['ctr'])} CTR)")
        lines.append("Intent groups use lightweight query-word rules; review `query-marketing-review.csv` before making campaign or content decisions.")
    lines += ["", "## Files", "", f"- `{args.dimension}-current.csv`",
              (f"- `{args.dimension}-previous.csv`" if args.compare else ""),
              f"- `{args.dimension}-ctr-opportunities.csv`",
              ("- `query-marketing-review.csv` and `query-intent-summary.csv`" if args.dimension == "query" else ""),
              ("- `period-changes.csv`" if args.compare else ""), "- `summary.json`", "",
              ("The API may return only its top rows; this report marks when the requested row limit was reached. "
               "Opportunity estimates are directional prioritization aids, not guaranteed traffic gains.")]
    (out / "review.md").write_text("\n".join(line for line in lines if line is not None) + "\n", encoding="utf-8")
    print(f"{args.dimension.title()} report saved to: {out}")
    print(f"{start} to {end} (date window selected in America/Chicago; GSC reporting dates use America/Los_Angeles) | "
          f"{after['clicks']:.0f} clicks | {after['impressions']:.0f} impressions | {fmt_pct(after['ctr'])} CTR | avg position {after['position']:.1f}")
    if args.compare:
        c = after['clicks_change_pct']
        i = after['impressions_change_pct']
        print("vs prior period: clicks " + (f"{c:+.1f}%" if c is not None else "n/a (no baseline)") +
              ", impressions " + (f"{i:+.1f}%" if i is not None else "n/a (no baseline)"))
    print(f"CTR review opportunities: {len(opportunities)} | returned rows: {len(current)}" +
          (" (limit reached; output may be incomplete)" if current_truncated else ""))
    if split:
        print(f"Brand split ({', '.join(terms)}): {split['branded']['clicks']:.0f} branded / {split['non_branded']['clicks']:.0f} non-branded clicks")


def command_audit(args, session):
    if args.urls_file:
        urls = [line.strip() for line in Path(args.urls_file).read_text(encoding="utf-8-sig").splitlines()
                if line.strip() and not line.lstrip().startswith("#")]
    else:
        urls = [args.url]
    urls = list(dict.fromkeys(urls))[:args.limit]
    if not urls:
        raise GscError("No URLs provided. Pass --url or --urls-file.")
    for url in urls:
        validate_inspection_url(url, args.property)
    out = report_dir(args.out, "url-audit")
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for index, url in enumerate(urls, 1):
        print(f"[{index}/{len(urls)}] Inspecting {url}")
        try:
            result = api(session, "POST", "/v1/urlInspection/index:inspect", body={
                "inspectionUrl": url, "siteUrl": args.property, "languageCode": "en-US"})
            item = result.get("inspectionResult", {})
            state = item.get("indexStatusResult", {})
            rows.append({"url": url, "verdict": state.get("verdict", "unknown"),
                         "coverage_state": state.get("coverageState", ""),
                         "robots_txt_state": state.get("robotsTxtState", ""),
                         "indexing_state": state.get("indexingState", ""),
                         "page_fetch_state": state.get("pageFetchState", ""),
                         "google_canonical": state.get("googleCanonical", ""),
                         "last_crawl_time": state.get("lastCrawlTime", ""),
                         "mobile_verdict": item.get("mobileUsabilityResult", {}).get("verdict", ""),
                         "rich_results_verdict": item.get("richResultsResult", {}).get("verdict", ""),
                         "error": ""})
        except GscError as exc:
            rows.append({"url": url, "verdict": "error", "error": str(exc)})
        if index < len(urls):
            time.sleep(args.pause)
    fields = ["url", "verdict", "coverage_state", "robots_txt_state", "indexing_state", "page_fetch_state",
              "google_canonical", "last_crawl_time", "mobile_verdict", "rich_results_verdict", "error"]
    write_csv(out / "url-inspection.csv", rows, fields)
    counts = defaultdict(int)
    for row in rows:
        counts[row["verdict"]] += 1
    print("URL inspection review saved to:", out / "url-inspection.csv")
    print("Verdicts:", ", ".join(f"{key}={value}" for key, value in sorted(counts.items())))
    print("This inspects the indexed version. For live tests and per-URL Request indexing, use the Search Console UI.")


def command_submit_sitemap(args):
    expected = f"SUBMIT {args.sitemap}"
    if args.confirm != expected:
        raise GscError(f"Sitemap submission changes Search Console state. Re-run with --confirm '{expected}'.")
    session = gsc_session(write=True)
    path = property_path(args.property) + "/sitemaps/" + quote(args.sitemap, safe="")
    api(session, "PUT", path)
    print(f"Submitted sitemap for processing: {args.sitemap}")
    print("Submission requests processing; it does not guarantee crawl or indexing.")


def parser():
    p = argparse.ArgumentParser(description="Research, analyze and audit Drywall Toolbox Search Console data.")
    p.add_argument("--property", default=DEFAULT_PROPERTY, help=f"Search Console property (default: {DEFAULT_PROPERTY})")
    commands = p.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="List Search Console properties available to ADC")
    commands.add_parser("sitemaps", help="Review submitted sitemap processing status")

    inspect = commands.add_parser("inspect", help="Inspect Google's indexed version of one URL")
    inspect.add_argument("url")
    inspect.add_argument("--json", help="Optional path to save the raw inspection response")

    perf = commands.add_parser("performance", help="Analyze current and prior Web search performance")
    perf.add_argument("--dimension", choices=("page", "query", "date", "device", "country", "query-page"), default="page")
    perf.add_argument("--days", type=int, default=28, help="Days in each comparison window (1-365; default 28)")
    perf.add_argument("--limit", type=int, default=5000, help="Maximum rows per period (1-25000; default 5000)")
    perf.add_argument("--compare", action=argparse.BooleanOptionalAction, default=True, help="Compare with previous equal-length period")
    perf.add_argument("--brand-term", action="append", help="Brand query substring; repeat to add terms")
    perf.add_argument("--out", help="Output directory; default is an ignored timestamped scripts/reports folder")

    audit = commands.add_parser("audit", help="Inspect a bounded list of URLs (indexed-version data)")
    group = audit.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", help="Inspect one URL")
    group.add_argument("--urls-file", help="Text file with one public URL per line")
    audit.add_argument("--limit", type=int, default=25, help="Maximum inspection requests (default 25)")
    audit.add_argument("--pause", type=float, default=0.5, help="Seconds between inspection requests")
    audit.add_argument("--out", help="Output directory; default is an ignored timestamped scripts/reports folder")

    submit = commands.add_parser("submit-sitemap", help="Explicitly submit a sitemap URL for processing")
    submit.add_argument("sitemap", help="Full public sitemap URL")
    submit.add_argument("--confirm", required=True, help="Must exactly equal: SUBMIT followed by the sitemap URL")
    return p


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    if hasattr(args, "days") and not 1 <= args.days <= 365:
        p.error("--days must be between 1 and 365")
    if hasattr(args, "limit"):
        max_limit = 25 if args.command == "audit" else MAX_ROWS
        if not 1 <= args.limit <= max_limit:
            p.error(f"--limit must be between 1 and {max_limit}")
    if hasattr(args, "pause") and not 0 <= args.pause <= 30:
        p.error("--pause must be between 0 and 30 seconds")
    try:
        if args.command == "submit-sitemap":
            command_submit_sitemap(args)
        else:
            session = gsc_session()
            {"status": command_status, "sitemaps": command_sitemaps, "inspect": command_inspect,
             "performance": command_performance, "audit": command_audit}[args.command](args, session)
    except GscError as exc:
        print(f"GSC: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nStopped by user.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
