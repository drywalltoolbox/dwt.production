"""Offline contract tests for the local SEO root-cause audit inputs."""
from __future__ import annotations

import importlib.util
import ipaddress
import json
import contextlib
import io
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "seo_root_cause_audit.py"
SPEC = importlib.util.spec_from_file_location("seo_root_cause_audit", SCRIPT)
AUDIT = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(AUDIT)


class SeoRootCauseAuditInputTests(unittest.TestCase):
    def test_search_console_performance_zip_preserves_page_metrics_and_filters(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "drywalltoolbox.com-Performance-on-Search-2026-12-14.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("Pages.csv", "Top pages,Clicks,Impressions,CTR,Position\nhttps://drywalltoolbox.com/a,1,10,10%,2.5\n")
                archive.writestr("Filters.csv", "Filter,Value\nSearch type,Web (text-based)\nDate,Last 12 months\n")
            result = AUDIT.load_gsc_performance(path)
        self.assertEqual(result["rows"][0]["keys"], ["https://drywalltoolbox.com/a"])
        self.assertEqual(result["rows"][0]["clicks"], 1)
        self.assertEqual(result["rows"][0]["impressions"], 10)
        self.assertEqual(result["rows"][0]["ctr"], 0.1)
        self.assertEqual(result["filters"]["Date"], "Last 12 months")

    def test_search_console_coverage_zip_preserves_statuses_and_crawl_sentinel(self):
        with tempfile.TemporaryDirectory() as temp:
            drilldown = Path(temp) / "coverage-drilldown.zip"
            summary = Path(temp) / "coverage.zip"
            with zipfile.ZipFile(drilldown, "w") as archive:
                archive.writestr("Metadata.csv", "Property,Value\nIssue,Discovered - currently not indexed\n")
                archive.writestr("Table.csv", "URL,Last crawled\nhttps://drywalltoolbox.com/a,1969-12-31\n")
            with zipfile.ZipFile(summary, "w") as archive:
                archive.writestr("Metadata.csv", "Property,Value\nSitemap,https://drywalltoolbox.com/sitemap.xml\n")
                archive.writestr("Critical issues.csv", "Reason,Source,Validation,Pages\nExcluded by ‘noindex’ tag,Website,Not Started,1\nDiscovered - currently not indexed,Google systems,Started,1\n")
                archive.writestr("Non-critical issues.csv", "Reason,Source,Validation,Pages\n")
            coverage, urls = AUDIT.load_gsc_coverage(drilldown, summary)
        self.assertEqual(coverage["drilldown_issue"], "Discovered - currently not indexed")
        self.assertEqual(coverage["issue_counts"]["Excluded by noindex tag"]["pages"], 1)
        self.assertEqual(len(urls), 1)
        self.assertIn("sentinel", urls["/a"]["last_crawled_interpretation"])

    def test_rendered_link_coverage_requires_an_explicit_anchor_array(self):
        self.assertFalse(AUDIT.has_complete_rendered_link_snapshot({"url": "https://drywalltoolbox.com/", "route_content_ready": True}))
        self.assertTrue(AUDIT.has_complete_rendered_link_snapshot({"url": "https://drywalltoolbox.com/", "route_content_ready": True, "links": []}))
        self.assertFalse(AUDIT.has_complete_rendered_link_snapshot({"url": "https://drywalltoolbox.com/", "route_content_ready": False, "links": []}))

    def test_systemic_findings_include_evidence_and_keep_incomplete_checks_not_tested(self):
        row = {
            "url": "https://drywalltoolbox.com/products/example",
            "observed": {
                "http_timestamp_utc": "2026-12-14T20:00:00Z", "http_status": 404,
                "final_url": "https://drywalltoolbox.com/products/example", "redirect_chain": [],
                "response_headers": {"Content-Type": "text/html", "X-Robots-Tag": "noindex"},
                "robots_txt_http_status": 200, "robots_allowed_audit_ua": True,
                "canonical": "https://drywalltoolbox.com/products/example", "canonical_matches_requested": True,
                "meta_robots": "noindex", "x_robots_tag": "noindex", "noindex": True,
                "raw_html_title": "Not Found", "raw_html_h1": ["Not Found"], "raw_text_chars": 40,
                "raw_text_sample": "Not Found", "raw_html_excerpt": "<html><title>Not Found</title></html>",
                "raw_html_sha256": "abc", "rendered_dom_capture_status": "not_tested_missing_rendered_source_capture",
            },
            "discovery": {"raw_html_incoming_anchor_count_from_sitemap_pages": 0, "rendered_dom_incoming_anchor_count_from_sitemap_pages": 0, "rendered_dom_incoming_anchor_evidence_status": "not_tested_incomplete_rendered_population", "rendered_dom_source_examples": []},
            "gsc_page_performance": {"status": "no_page_dimension_row", "interpretation": "not an index verdict"},
            "gsc_url_inspection": {"status": "not_tested; no URL Inspection evidence supplied", "observations": []},
            "verified_googlebot_access_logs": {"status": "not_tested; no production access log supplied", "request_count": 0, "requests": []},
        }
        findings = AUDIT.build_systemic_findings([row], False, {"status": "not_tested; no production access log supplied"})
        http = next(item for item in findings if item["pattern"] == "sitemap_url_http_error")
        self.assertEqual(http["affected_url_count"], 1)
        self.assertEqual(http["affected_percent"], 100.0)
        evidence = http["url_observations"][0]
        self.assertEqual(evidence["url"], row["url"])
        self.assertEqual(evidence["observed_at_utc"], "2026-12-14T20:00:00Z")
        self.assertEqual(evidence["observed_behavior"]["http_status"], 404)
        self.assertIn("X-Robots-Tag", evidence["observed_behavior"]["response_headers"])
        self.assertIn("Not Found", evidence["observed_behavior"]["raw_html_excerpt"])
        rendered = next(item for item in findings if item["pattern"] == "sitemap_route_without_rendered_incoming_anchor")
        self.assertEqual(rendered["status"], "not_tested_incomplete_rendered_population")
        self.assertIsNone(rendered["affected_url_count"])
        logs = next(item for item in findings if item["pattern"] == "verified_googlebot_request_http_error")
        self.assertEqual(logs["status"], "not_tested_no_production_access_log")
        empty_log_findings = AUDIT.build_systemic_findings([row], False, {"status": "supplied", "parsed_googlebot_events": 0})
        empty_log = next(item for item in empty_log_findings if item["pattern"] == "verified_googlebot_request_http_error")
        self.assertEqual(empty_log["status"], "no_verified_googlebot_event_in_supplied_log")
        self.assertEqual(empty_log["population_count"], 0)
        self.assertIsNone(empty_log["affected_percent"])

    def test_systemic_findings_detect_selected_canonical_conflicts_and_verified_googlebot_errors(self):
        row = {
            "url": "https://drywalltoolbox.com/products/example",
            "observed": {
                "http_timestamp_utc": "2026-12-14T20:00:00Z", "http_status": 200,
                "final_url": "https://drywalltoolbox.com/products/example", "redirect_chain": [],
                "response_headers": {"Content-Type": "text/html"},
                "canonical": "https://drywalltoolbox.com/products/example", "canonical_matches_requested": True,
                "raw_html_title": "Example", "raw_html_h1": ["Example"], "raw_text_chars": 200,
                "raw_text_sample": "Example product content", "raw_html_excerpt": "<h1>Example</h1>",
                "raw_html_sha256": "different", "rendered_dom_capture_status": "not_tested_missing_rendered_source_capture",
            },
            "discovery": {"raw_html_incoming_anchor_count_from_sitemap_pages": 1, "rendered_dom_incoming_anchor_count_from_sitemap_pages": 1, "rendered_dom_incoming_anchor_evidence_status": "observed_incoming_anchor", "rendered_dom_source_examples": ["https://drywalltoolbox.com/products"]},
            "gsc_page_performance": {"status": "row_present", "impressions": 1},
            "gsc_url_inspection": {"status": "observed", "observations": [{"status": "observed", "observed_at_utc": "2026-12-14T20:01:00Z", "google_canonical": "https://www.drywalltoolbox.com/products/example", "user_canonical": "https://drywalltoolbox.com/products/example"}]},
            "verified_googlebot_access_logs": {"status": "observed", "request_count": 1, "requests": [{"timestamp_utc": "2026-12-14T20:02:00Z", "status": 503, "verification": "IP and User-Agent matched"}]},
        }
        findings = AUDIT.build_systemic_findings([row], True, {"status": "supplied", "parsed_googlebot_events": 1})
        canonical = next(item for item in findings if item["pattern"] == "google_selected_canonical_differs_from_declared")
        self.assertEqual(canonical["affected_url_count"], 1)
        self.assertEqual(canonical["url_observations"][0]["observed_behavior"]["gsc_url_inspection"]["observations"][0]["google_canonical"], "https://www.drywalltoolbox.com/products/example")
        googlebot = next(item for item in findings if item["pattern"] == "verified_googlebot_request_http_error")
        self.assertEqual(googlebot["affected_url_count"], 1)
        self.assertEqual(googlebot["url_observations"][0]["observed_behavior"]["verified_googlebot_access_logs"]["requests"][0]["status"], 503)

    def test_loads_saved_sitekit_shape_and_utf8_bom(self):
        payload = {
            "captured_at_utc": "2026-12-14T20:54:48Z",
            "query": {"start_date": "2026-09-15", "end_date": "2026-12-13"},
            "performance": {"count": 1, "rows": [{"keys": ["https://drywalltoolbox.com/"], "clicks": 1, "impressions": 10}]},
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sitekit.json"
            path.write_text("\ufeff" + json.dumps(payload), encoding="utf-8")
            result = AUDIT.load_gsc_performance(path)
        self.assertEqual(result["start_date"], "2026-09-15")
        self.assertEqual(result["end_date"], "2026-12-13")
        self.assertEqual(result["captured_at_utc"], "2026-12-14T20:54:48Z")
        self.assertEqual(result["rows"][0]["impressions"], 10)

    def test_inspection_parser_preserves_observed_and_refused_states(self):
        rows = [
            {
                "inspection_url": "https://drywalltoolbox.com/products/a",
                "observed_at_utc": "2026-12-14T20:00:00Z",
                "tool_error": "You do not own this site.",
            },
            {
                "inspection_url": "https://drywalltoolbox.com/products/b",
                "observed_at_utc": "2026-12-14T20:00:00Z",
                "inspectionResult": {"indexStatusResult": {"verdict": "PASS", "googleCanonical": "https://drywalltoolbox.com/products/b"}},
            },
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "inspection.jsonl"
            path.write_text("\ufeff" + "\n".join(json.dumps(row) for row in rows), encoding="utf-8")
            result = AUDIT.read_inspection_evidence(path)
        self.assertEqual(result["/products/a"][0]["status"], "request_refused")
        self.assertEqual(result["/products/b"][0]["status"], "observed")
        self.assertEqual(result["/products/b"][0]["google_canonical"], "https://drywalltoolbox.com/products/b")

    def test_googlebot_log_requires_google_ip_and_user_agent_and_redacts_tokens(self):
        lines = [
            '66.249.66.1 - - [14/Dec/2026:20:00:00 +0000] "GET /products/a?token=private HTTP/1.1" 200 123 "-" "Googlebot/2.1"',
            '203.0.113.7 - - [14/Dec/2026:20:00:01 +0000] "GET /products/b HTTP/1.1" 200 123 "-" "Googlebot/2.1"',
            '66.249.66.2 - - [14/Dec/2026:20:00:02 +0000] "GET /products/c HTTP/1.1" 200 123 "-" "Mozilla/5.0"',
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "access.log"
            path.write_text("\n".join(lines), encoding="utf-8")
            events, summary = AUDIT.parse_access_log(path, "drywalltoolbox.com", [ipaddress.ip_network("66.249.64.0/19")])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["verification"], "source IP matched Google's published common-crawler CIDR and user-agent identified Googlebot")
        self.assertIn("token=%5BREDACTED%5D", events[0]["request_url"])
        self.assertEqual(summary["parsed_rows"], 3)
        self.assertEqual(summary["parsed_googlebot_events"], 1)
        self.assertEqual(summary["non_googlebot_or_unverified_rows_excluded"], 2)

    def test_googlebot_log_accepts_normalized_jsonl(self):
        row = {
            "client_ip": "66.249.66.1",
            "timestamp_utc": "2026-12-14T20:00:00Z",
            "request_url": "https://drywalltoolbox.com/products/a",
            "status": 200,
            "user_agent": "Googlebot/2.1",
            "method": "GET",
            "bytes": 120,
            "cache_status": "MISS",
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "access.jsonl"
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            events, summary = AUDIT.parse_access_log(path, "drywalltoolbox.com", [ipaddress.ip_network("66.249.64.0/19")])
        self.assertEqual(summary["format"], "normalized_jsonl")
        self.assertEqual(events[0]["status"], 200)
        self.assertEqual(events[0]["cache_status"], "MISS")

    def test_negative_limit_fails_before_network_access(self):
        output = io.StringIO()
        with patch.object(sys, "argv", [str(SCRIPT), "--limit", "-1"]), contextlib.redirect_stderr(output):
            with self.assertRaises(SystemExit) as raised:
                AUDIT.main()
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("--limit cannot be negative", output.getvalue())


if __name__ == "__main__":
    unittest.main()
