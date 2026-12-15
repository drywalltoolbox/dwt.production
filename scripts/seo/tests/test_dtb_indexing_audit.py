"""Offline regression tests. The only network traffic is to a loopback fixture."""
import contextlib
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dtb_indexing_audit as audit


class Fixture(BaseHTTPRequestHandler):
    seen = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        self.seen.append(self.path)
        base = f"http://127.0.0.1:{self.server.server_port}"
        status, typ, body, headers = 200, "text/html", "", []
        if path == "/robots.txt":
            typ = "text/plain"
            body = f"User-agent: Googlebot\nDisallow: /repairs/\nUser-agent: *\nDisallow: /private/\nSitemap: {base}/sitemap.xml\n"
        elif path == "/sitemap.xml":
            typ = "application/xml"
            body = f"<sitemapindex><sitemap><loc>{base}/pages.xml</loc></sitemap></sitemapindex>"
        elif path == "/pages.xml":
            typ = "application/xml"
            body = "<urlset>" + "".join(f"<url><loc>{base}{p}</loc></url>" for p in
                ["/", "/products/box/", "/repairs/", "/checkout/?token=secret"]) + "</urlset>"
        elif path == "/bad.xml":
            typ, body = "application/xml", '<!DOCTYPE x [<!ENTITY a "bad">]><urlset>&a;</urlset>'
        elif path == "/product/box/":
            status, headers = 301, [("Location", "/products/box/")]
        elif path == "/redirect-private":
            status, headers = 302, [("Location", "/checkout/?token=secret")]
        elif path == "/loop":
            status, headers = 302, [("Location", "/loop")]
        elif path == "/challenge":
            body = "<title>Just a moment</title><div>challenge-form</div>"
        elif path == "/limited":
            status = 429
        elif path == "/temporary":
            status = 502 if self.seen.count(self.path) == 1 else 200
        elif path == "/app.js":
            typ, body = "application/javascript", "document.querySelector('h1').textContent='Rendered';"
        elif path == "/":
            body = f'<html><head><title>Home</title><link rel="canonical" href="{base}/"></head><body><main><h1>Home</h1><a href="/products/box/">Box</a><a href="/repairs/">Repairs</a><a href="/checkout/?token=secret">Checkout</a></main><script src="/app.js"></script></body></html>'
        elif path in ("/products/box/", "/repairs/"):
            headers = [("X-Robots-Tag", "otherbot: noindex"), ("X-Robots-Tag", "index, follow")]
            body = f'<html><head><title>{path}</title><link rel="canonical" href="{base}{path}"></head><body><main><h1>Tool</h1>Professional drywall tool details</main></body></html>'
        else:
            status, body = 404, "Not found"
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(data)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        Fixture.seen.clear()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.args = SimpleNamespace(url=self.base, out=str(Path(self.tmp.name) / "out"),
            seed=[], sitemap=[], delay=.25, retries=0, infrastructure=False, max_requests=500, max_sitemaps=20,
            max_bytes=1_000_000, max_inventory=1000, max_edges=1000, max_urls=100, no_render=True, simulate_googlebot=False,
            bot_limit=5, render_limit=1, render_wait=.1, browser_requests=20, browser_deadline=75,
            chromium_executable=os.environ.get("DTB_TEST_CHROMIUM"),
            legacy_limit=5, resource_limit=5)
        self.audit = audit.Audit(self.args)
        self.addCleanup(self.audit.session.close)
        def fast_reserve(instance):
            if instance.stop:
                raise ValueError("stopped")
            if instance.requests >= instance.a.max_requests:
                instance.stop = "HTTP request budget exhausted"
                raise ValueError("budget")
            instance.requests += 1
        self.patch = patch.object(audit.Audit, "reserve", fast_reserve)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_url_and_query_scope(self):
        self.assertTrue(self.audit.public(self.base + "/products/box/?page=2"))
        for path in ["/checkout/", "/?add-to-cart=1", "/?token=secret",
                     "/%2e%2e/private/", "/a%2fb", "/wp-json/foo", "/cart/"]:
            self.assertFalse(self.audit.public(self.base + path), path)
        self.assertFalse(self.audit.resource_allowed(self.base + "/wp-cron.php"))
        self.assertFalse(self.audit.resource_allowed(self.base + "/delete"))
        self.assertFalse(self.audit.allowed("https://example.org/"))
        self.assertFalse(audit.normalize("https://user:pass@example.org/"))
        self.assertFalse(audit.page_query("page=1&page=2"))
        self.assertFalse(audit.urljoin(self.base, "http://[broken"))

    def test_robots_separates_google_and_audit(self):
        url = self.base + "/repairs/"
        self.assertEqual(self.audit.policy(url), (False, True))
        row = self.audit.inspect(url, expected=True)
        self.assertEqual(row["status"], 200)
        self.assertFalse(row["noindex"])
        self.assertIn("robots_blocks_googlebot", [f["code"] for f in self.audit.findings])

    def test_redirects_cannot_escape_scope(self):
        row, _ = self.audit.fetch(self.base + "/redirect-private")
        self.assertTrue(row["error"])
        self.assertNotIn("/checkout/?token=secret", Fixture.seen)
        row, _ = self.audit.fetch(self.base + "/loop")
        self.assertEqual(row["error"], "redirect loop")

    def test_budget_and_challenge(self):
        self.args.max_requests = 1
        self.audit.fetch(self.base + "/", check=False)
        row, _ = self.audit.fetch(self.base + "/", check=False)
        self.assertTrue(row["error"])
        self.assertIn("budget", self.audit.stop)
        self.audit.stop = ""
        self.args.max_requests = 10
        row, _ = self.audit.fetch(self.base + "/challenge", check=False)
        self.assertTrue(row["error"])
        self.assertIn("challenge", self.audit.stop)

    def test_transient_retry_and_rate_limit_stop(self):
        self.args.retries = 1
        with patch.object(audit.time, "sleep"):
            row, _ = self.audit.fetch(self.base + "/temporary", check=False)
        self.assertEqual((row["status"], row["attempts"]), (200, 2))
        row, _ = self.audit.fetch(self.base + "/limited", check=False)
        self.assertEqual(row["attempts"], 1)
        self.assertIn("429", self.audit.stop)

    def test_inventory_budget(self):
        self.args.max_inventory = 1
        self.assertTrue(self.audit.discover(self.base + "/", "seed"))
        self.assertFalse(self.audit.discover(self.base + "/other/", "link"))
        self.assertIn("inventory", self.audit.stop)

    def test_sitemap_entity_rejected(self):
        self.args.sitemap = [self.base + "/bad.xml"]
        self.assertFalse(self.audit.sitemap())
        self.assertTrue(any(f["code"] == "declared_sitemap_failed" for f in self.audit.findings))

    def test_challenge_header_and_canonical_relations(self):
        self.assertTrue(audit.challenge_reason({"cf-mitigated": "challenge"}))
        self.assertFalse(audit.challenge_reason({"cf-cache-status": "HIT"}))
        links = audit.canonical_links(
            '</style.css>; rel="stylesheet", </products/box/>; rel="alternate canonical"',
            self.base + "/")
        self.assertEqual(links, [self.base + "/products/box/"])

    def test_head_metadata_and_cycle_detection(self):
        parsed = audit.parse_html(
            '<html><head><title>A</title><title>B</title></head>'
            '<body><link rel="canonical" href="/wrong/"></body></html>', self.base + "/")
        self.assertEqual(parsed["title_count"], 2)
        self.assertEqual(parsed["body_canonical_count"], 1)
        a, b = self.base + "/a/", self.base + "/b/"
        self.audit.pages = {
            a: {"canonical": [b], "header_canonical": [], "error": ""},
            b: {"canonical": [a], "header_canonical": [], "error": ""},
        }
        self.audit.correlate({})
        self.assertEqual(sum(f["code"] == "canonical_cycle" for f in self.audit.findings), 2)

    def test_edge_budget_reports_limited_graph(self):
        self.args.max_edges = 1
        self.audit.add_edges({"final": self.base + "/", "links": [
            (self.base + "/a/", False), (self.base + "/b/", False)]}, "html")
        self.assertTrue(self.audit.graph_limited)
        self.assertEqual(len(self.audit.edges), 1)

    def test_partial_graph_does_not_report_orphans(self):
        target = self.base + "/products/box/"
        self.audit.discover(self.base + "/", "seed")
        self.audit.discover(target, "sitemap")
        self.audit.pages[target] = {
            "title": "Box", "canonical": [], "header_canonical": [], "error": ""
        }
        self.audit.correlate({target: ["sitemap"]})
        self.assertFalse(any(f["code"] in ("no_observed_html_inlinks", "not_reached_from_home_html")
                             for f in self.audit.findings))

    def test_full_report_and_privacy(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result = self.audit.run()
        self.assertEqual(result, 1)  # Googlebot blocked for a sitemap URL.
        out = Path(self.args.out)
        self.assertTrue((out / "pages.csv").exists())
        evidence = json.loads((out / "evidence.json").read_text())
        self.assertEqual(evidence["coverage"]["eligible_sitemap_urls"], 3)
        self.assertEqual(evidence["coverage"]["sitemap_successful_html"], 3)
        self.assertNotIn("token=secret", (out / "evidence.json").read_text())
        self.assertFalse(any("checkout" in path for path in Fixture.seen))
        self.assertIn("/product/box/", Fixture.seen)

    def test_browser_when_requested(self):
        if not os.environ.get("DTB_TEST_CHROMIUM"):
            self.skipTest("Set DTB_TEST_CHROMIUM to run the Chromium integration test")
        row = self.audit.inspect(self.base + "/", expected=True)
        with contextlib.redirect_stdout(io.StringIO()):
            self.audit.render([row])
        self.assertFalse(self.audit.render_error)
        rendered = self.audit.rendered[self.base + "/"]
        self.assertFalse(rendered["error"], rendered)
        self.assertEqual(rendered["h1"], ["Rendered"])
        self.assertIn("/app.js", Fixture.seen)
        self.assertGreater(self.audit.requests, 2)


if __name__ == "__main__":
    unittest.main()
