#!/usr/bin/env python3
"""Read-only DTB public indexing audit. See README.md for setup and limitations."""
from __future__ import annotations

import argparse
import collections as co
import csv
import datetime as dt
import gzip
import hashlib
import io
import ipaddress
import json
import math
import re
import socket
import ssl
import statistics
import sys
import time
import uuid
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urljoin as _urljoin, urlsplit, urlunsplit

import requests
from bs4 import BeautifulSoup
from defusedxml import ElementTree as XML
from defusedxml.common import DefusedXmlException
from protego import Protego

VERSION = "3.1"
MOBILE = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
AUDIT_UA = MOBILE + f" DTB-Audit/{VERSION}"
# Explicit opt-in comparison only. This is never a verified Googlebot request.
BOT_UA = MOBILE + " (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
REDIRECTS = {301, 302, 303, 307, 308}
HEADERS = {"content-type", "content-encoding", "content-length", "x-robots-tag",
           "link", "cache-control", "age", "vary", "server", "x-proxy-cache",
           "x-cache", "retry-after", "location", "cf-cache-status", "cf-mitigated",
           "cf-ray", "x-redirect-by", "x-sg-cdn"}
PRIVATE = re.compile(
    r"(?:^|/)(?:wp-admin|wp-login\.php|wp-json|cart|checkout|my-account|account|"
    r"account-settings|addresses|notifications|rewards|settings|order-pay|order-received|"
    r"orders|dashboard|staging|preview|logout|wc-api|wc-ajax|wc-stripe|admin|payment|callback|"
    r"customer|customers|users|login|register|signup|track-order)(?:/|$)", re.I)
ASSET = re.compile(r"\.(?:jpg|jpeg|png|gif|webp|avif|svg|css|js|mjs|pdf|zip|woff2?|ico|mp4|xml|gz|json|txt|php)$", re.I)
STATIC_RESOURCE = re.compile(r"\.(?:jpg|jpeg|png|gif|webp|avif|svg|css|js|mjs|woff2?|ico|xml|gz)$", re.I)
PAGE_KEYS = {"page", "paged", "pagenum", "product-page"}
ASSET_TYPES = {"script": ("javascript", "ecmascript"), "stylesheet": ("text/css",),
               "image": ("image/",), "font": ("font/", "application/font", "application/octet-stream")}
CHALLENGE = re.compile(rb"(?:/cdn-cgi/challenge-platform/|<title>\s*Just a moment|cf-chl-|challenge-form)", re.I)


def challenge_reason(headers, body=b""):
    if headers.get("cf-mitigated", "").lower().strip() == "challenge":
        return "Cloudflare challenge header"
    if CHALLENGE.search(body[:16000]):
        return "Challenge document marker"
    return ""


def canonical_links(value, base):
    """Extract canonical relations from Link headers, including quoted rel lists."""
    result = []
    for match in re.finditer(r"<([^>]+)>([^<]*?)(?=,\s*<|$)", value):
        rel = re.search(r';\s*rel\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^;,\s]+))', match[2], re.I)
        if rel and "canonical" in next((v for v in rel.groups() if v is not None), "").lower().split():
            result.append(normalize(urljoin(base, match[1])))
    return result


def timestamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def clean(text):
    return " ".join(str(text).split())

def urljoin(base, value):
    try:
        return _urljoin(base, value)
    except (ValueError, TypeError):
        return ""


def normalize(value):
    """Normalize origin and fragments without changing path or query semantics."""
    try:
        if not isinstance(value, str) or re.search(r"[\x00-\x20\\]", value):
            return ""
        p = urlsplit(value)
        if p.scheme.lower() not in {"http", "https"} or not p.hostname or p.username or p.password:
            return ""
        host = p.hostname.encode("idna").decode("ascii").lower()
        port = p.port
        host = f"[{host}]" if ":" in host else host
        authority = host if port is None or (p.scheme.lower(), port) in {("https", 443), ("http", 80)} else f"{host}:{port}"
        return urlunsplit((p.scheme.lower(), authority, p.path or "/", p.query, ""))
    except (ValueError, UnicodeError):
        return ""


def page_query(query):
    if not query:
        return True
    try:
        pairs = parse_qsl(query, keep_blank_values=True, strict_parsing=True, max_num_fields=8)
        return bool(pairs) and len({k for k, _ in pairs}) == len(pairs) and all(
            k in PAGE_KEYS and re.fullmatch(r"[0-9]{1,3}", v) and 0 < int(v) <= 500
            for k, v in pairs)
    except ValueError:
        return False


def safe_path(path):
    # Reject ambiguous encoded separators, traversal and double encoding.
    decoded = unquote(path)
    return (not re.search(r"[\x00-\x1f\\;?#]", decoded)
            and not re.search(r"%(?:2f|5c|25|00)", path, re.I)
            and not any(s in {".", ".."} for s in decoded.split("/")))


def family(url):
    parts = urlsplit(url).path.strip("/").split("/")
    if not parts[0]:
        return "home"
    if parts[0] == "products":
        return "product_or_catalog" if len(parts) > 1 else "catalog"
    return "legacy_product" if parts[0] == "product" else parts[0]


def robots_header(value):
    """Keep only unscoped and Googlebot-scoped directives."""
    scope = ""
    out = []
    for part in value.split(","):
        m = re.match(r"^\s*([\w-]+)\s*:\s*(.*)", part)
        if m and m[1].lower() not in {"max-snippet", "max-image-preview", "max-video-preview", "unavailable_after"}:
            scope, part = m[1].lower(), m[2]
        if scope in {"", "googlebot"}:
            out.append(part.strip())
    return out


def parse_html(body, url):
    soup = BeautifulSoup(body, "html.parser")
    base_tag = soup.find("base", href=True)
    base = urljoin(url, base_tag["href"]) if base_tag else url

    def resolve(value):
        return normalize(urljoin(base, value)) if value else ""

    links, resources, canonical, schemas = [], [], [], []
    body_canonical_count = 0
    title_count = len(soup.find_all("title"))
    metas = co.defaultdict(list)
    for a in soup.find_all("a", href=True):
        target = resolve(a["href"])
        rel = {str(x).lower() for x in a.get("rel", [])}
        if target:
            links.append((target, bool(rel & {"nofollow", "sponsored", "ugc"})))
    for tag in soup.find_all("link", href=True):
        rel = {str(x).lower() for x in tag.get("rel", [])}
        target = resolve(tag["href"])
        if "canonical" in rel:
            if tag.find_parent("head"):
                canonical.append(target)
            else:
                body_canonical_count += 1
        if "stylesheet" in rel and target:
            resources.append((target, "stylesheet"))
    for tag, attr, kind in [("script", "src", "script"), ("img", "src", "image")]:
        for el in soup.find_all(tag, src=True):
            if target := resolve(el[attr]):
                resources.append((target, kind))
    for tag in soup.find_all("meta", attrs={"name": True}):
        metas[tag["name"].lower()].append(tag.get("content", ""))
    invalid = 0
    def walk(obj):
        if isinstance(obj, dict):
            if "@type" in obj:
                types = obj["@type"] if isinstance(obj["@type"], list) else [obj["@type"]]
                schemas.append({"types": [str(t) for t in types], "fields": sorted(obj)})
            for val in obj.values():
                walk(val)
        elif isinstance(obj, list):
            for val in obj:
                walk(val)
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            walk(json.loads(tag.get_text()))
        except (ValueError, TypeError, RecursionError):
            invalid += 1
    title = clean(soup.title.get_text()) if soup.title else ""
    headings = [clean(h.get_text(" ", strip=True)) for h in soup.find_all("h1")]
    missing_alt = sum(not img.has_attr("alt") for img in soup.find_all("img"))
    for tag in soup(["script", "style", "template", "noscript", "header", "footer", "nav"]):
        tag.decompose()
    main = soup.find("main") or soup.find(attrs={"role": "main"}) or soup.body or soup
    text = clean(main.get_text(" ", strip=True))
    return dict(title=title, title_count=title_count, h1=headings, canonical=canonical,
                body_canonical_count=body_canonical_count,
                robots=metas["robots"] + metas["googlebot"], description=metas["description"],
                links=links[:2000], resources=resources[:1000],
                extraction_truncated=len(links) > 2000 or len(resources) > 1000,
                words=len(text.split()), text_hash=sha(text),
                schema=schemas, invalid_jsonld=invalid, missing_alt=missing_alt)


class Audit:
    def __init__(self, args):
        self.a = args
        self.base = normalize(args.url).rstrip("/")
        self.origin = urlsplit(self.base)
        self.origins = {(self.origin.scheme, self.origin.netloc)}
        if self.origin.netloc in {"drywalltoolbox.com", "www.drywalltoolbox.com"}:
            self.origins.update(("https", h) for h in ("drywalltoolbox.com", "www.drywalltoolbox.com"))
        self.session = requests.Session()
        # Respect environment proxy settings, while preventing implicit .netrc credentials.
        self.session.auth = lambda req: req
        self.robots = {}
        self.inventory = co.defaultdict(set)
        self.pages = {}
        self.rows = []
        self.findings = []
        self.edges = set()
        self.maps = []
        self.resources = []
        self.rendered = {}
        self.requests = 0
        self.last = 0.0
        self.stop = ""
        self.started = timestamp()
        self.skips = co.Counter()
        self.render_error = ""
        self.infrastructure = {}
        self.consecutive_5xx = 0
        self.sitemap_complete = True
        self.graph_limited = False
        self.inventory_limited = False
        self.sitemap_aliases = set()

    def allowed(self, url):
        value = normalize(url)
        if not value:
            return False
        p = urlsplit(value)
        return (p.scheme, p.netloc) in self.origins and safe_path(p.path)

    def public(self, url):
        if not self.allowed(url):
            return False
        p = urlsplit(url)
        path = unquote(p.path)
        return not PRIVATE.search(path) and not ASSET.search(path) and page_query(p.query)

    def resource_allowed(self, url, browser=False):
        if not self.allowed(url):
            return False
        p = urlsplit(url)
        path = unquote(p.path)
        if browser and re.fullmatch(
            r"/wp-json/(?:dtb/v1/catalog(?:/(?:products|categories|brands)(?:/[0-9]+)?)?"
            r"|wc/store/v1/products(?:/[0-9]+)?)/?", path
        ):
            return page_query(p.query)
        if browser and path.rstrip("/") in getattr(self.a, "public_api_path", []):
            return page_query(p.query)
        if PRIVATE.search(path):
            return False
        # Do not follow arbitrary GET endpoints, including PHP/cron endpoints,
        # merely because a document references them as assets.
        if not (STATIC_RESOURCE.search(path) or path == "/robots.txt"
                or re.fullmatch(r"/[a-zA-Z0-9_-]*sitemap[a-zA-Z0-9_/-]*", path, re.I)):
            return False
        if re.search(r"\.(?:xml|gz)$", path, re.I) and page_query(p.query):
            return True
        if not p.query:
            return True
        try:
            pairs = parse_qsl(p.query, keep_blank_values=True, strict_parsing=True, max_num_fields=8)
            return bool(ASSET.search(path)) and bool(pairs) and all(
                k in {"ver", "v", "version"} and re.fullmatch(r"[\w.\-]{1,80}", v) for k, v in pairs)
        except ValueError:
            return False

    def finding(self, url, code, severity, observed, expected, owner, kind="observed", mode="html"):
        self.findings.append(dict(url=url, code=code, severity=severity, observed=str(observed)[:1000],
                                  expected=expected, suspected_owner=owner, kind=kind,
                                  mode=mode, timestamp=timestamp()))

    def discover(self, url, source):
        if url not in self.inventory and len(self.inventory) >= self.a.max_inventory:
            self.inventory_limited = True
            self.skips["inventory_budget"] += 1
            self.stop = "Discovered URL inventory budget exhausted"
            return False
        self.inventory[url].add(source)
        return True

    def reserve(self):
        if self.stop:
            raise ValueError("crawl stopped")
        if self.requests >= self.a.max_requests:
            self.stop = "HTTP request budget exhausted"
            raise ValueError("request budget exhausted")
        time.sleep(max(0, self.a.delay - (time.monotonic() - self.last)))
        self.last = time.monotonic()
        self.requests += 1

    def robot(self, url):
        p = urlsplit(url)
        origin = f"{p.scheme}://{p.netloc}"
        if origin not in self.robots:
            r, body = self.fetch(origin + "/robots.txt", scope="robots", check=False)
            text = body.decode("utf-8-sig", "replace")
            status = r["status"]
            if not r["error"] and status == 200 and not text.lstrip().startswith("<") and not CHALLENGE.search(body[:16000]):
                parser = Protego.parse(text)
            elif not r["error"] and status in (404, 410):
                parser = Protego.parse("")
            else:
                parser = None
                self.finding(origin + "/robots.txt", "robots_unknown", "high", status or r["error"],
                             "Readable robots policy", "hosting/robots")
            self.robots[origin] = (parser, r, text if parser else "")
        return self.robots[origin]

    def policy(self, url):
        parser, _, _ = self.robot(url)
        if parser is None:
            return None, None
        return parser.can_fetch(url, "Googlebot"), parser.can_fetch(url, "DTB-Audit")

    def fetch(self, url, ua=AUDIT_UA, scope="page", check=True):
        transient = {"ConnectTimeout", "ReadTimeout", "ConnectionError", "ChunkedEncodingError"}
        for attempt in range(self.a.retries + 1):
            row, body = self._fetch_once(url, ua, scope, check)
            row["attempts"] = attempt + 1
            retryable = row["error"] in transient or (not row["error"] and row["status"] in (502, 504))
            if not retryable or self.stop or attempt == self.a.retries:
                return row, body
            time.sleep(2 ** attempt)

    def _fetch_once(self, url, ua=AUDIT_UA, scope="page", check=True):
        original = url
        chain, headers, body, status, error = [], {}, b"", None, ""
        started = time.monotonic()
        request_started = started
        try:
            for hop in range(6):
                if not self.allowed(url):
                    raise ValueError("destination outside allowed origins")
                valid = (self.public(url) if scope == "page" else
                         self.resource_allowed(url, browser=scope == "browser"))
                if not valid:
                    raise ValueError("excluded route or query")
                if check and self.policy(url)[1] is not True:
                    raise ValueError("audit robots policy blocked or unknown")
                if url in {entry["url"] for entry in chain}:
                    raise ValueError("redirect loop")
                self.reserve()
                # Do not retain cookies or send credentials between requests.
                self.session.cookies.clear()
                request_started = time.monotonic()
                with self.session.get(url, headers={"User-Agent": ua, "Accept": "*/*"},
                                      timeout=(8, 20), allow_redirects=False, stream=True) as res:
                    status = res.status_code
                    self.consecutive_5xx = self.consecutive_5xx + 1 if 500 <= status < 600 else 0
                    if self.consecutive_5xx >= 3:
                        self.stop = "Three consecutive HTTP 5xx responses"
                    headers = {k.lower(): v for k, v in res.headers.items() if k.lower() in HEADERS}
                    raw_tags = res.raw.headers.getlist("X-Robots-Tag")
                    if raw_tags:
                        headers["robots-directives"] = [d for tag in raw_tags for d in robots_header(tag)]
                    # Preserve only public canonical Link targets, never signed URLs.
                    link = headers.pop("link", "")
                    safe_links = []
                    for resolved in canonical_links(link, url):
                        if self.public(resolved):
                            safe_links.append(f'<{resolved}>; rel="canonical"')
                    if safe_links:
                        headers["link"] = ", ".join(safe_links)
                    # Location is stored only after validation; never persist unsafe query strings.
                    location = headers.pop("location", None)
                    chain.append({"url": url, "status": status})
                    if status in (429, 503):
                        self.stop = f"HTTP {status}; stopped to protect origin"
                    if status in REDIRECTS:
                        if not location:
                            raise ValueError("redirect missing Location")
                        url = normalize(urljoin(url, location))
                        continue
                    chunks = bytearray()
                    for chunk in res.iter_content(65536):
                        if len(chunks) + len(chunk) > self.a.max_bytes:
                            raise ValueError("response size limit")
                        if time.monotonic() - started > 90:
                            raise ValueError("response time budget")
                        chunks.extend(chunk)
                    body = bytes(chunks)
                    reason = challenge_reason(headers, body if "html" in headers.get("content-type", "").lower()
                                              or body.lstrip().startswith(b"<") else b"")
                    if reason:
                        self.stop = "Origin bot challenge detected; request operator allowlisting"
                        raise ValueError(reason + "; no automated bypass attempted")
                    break
            else:
                raise ValueError("redirect limit")
        except (requests.RequestException, ValueError) as exc:
            # Request exceptions can contain credentials or sensitive URLs.
            error = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        finally:
            self.session.cookies.clear()
        final = url if self.allowed(url) and (self.public(url) if scope == "page" else self.resource_allowed(url, browser=scope == "browser")) else ""
        return dict(url=original, final=final, status=status, headers=headers, chain=chain,
                    elapsed_ms=round((time.monotonic()-started)*1000), bytes=len(body),
                    final_attempt_ms=round((time.monotonic()-request_started)*1000) if chain else None,
                    error=error, timestamp=timestamp()), body

    def sitemap(self):
        parser, _, _ = self.robot(self.base + "/")
        declared = list(parser.sitemaps) if parser else []
        seeds = self.a.sitemap or declared or [self.base + "/sitemap.xml"]
        queue = co.deque(normalize(urljoin(self.base + "/", u)) for u in seeds)
        seen, entries = set(), co.defaultdict(list)
        while queue and len(seen) < self.a.max_sitemaps and not self.stop:
            url = queue.popleft()
            if not url or url in seen:
                continue
            seen.add(url)
            if not self.allowed(url):
                self.sitemap_complete = False
                self.finding(self.base + "/", "sitemap_outside_scope", "warning", "External sitemap",
                             "Review sitemap scope", "sitemap")
                continue
            if not self.resource_allowed(url):
                self.sitemap_complete = False
                self.finding(self.base + "/", "invalid_sitemap_url", "high",
                             "Excluded unsafe sitemap URL", "Public sitemap URL", "sitemap")
                continue
            row, body = self.fetch(url, scope="sitemap")
            self.maps.append(row)
            try:
                if row["error"] or row["status"] != 200:
                    raise ValueError(row["error"] or f"HTTP {row['status']}")
                if row["final"] in self.sitemap_aliases:
                    row["alias_of"] = row["final"]
                    continue
                if body.startswith(b"\x1f\x8b"):
                    with gzip.GzipFile(fileobj=io.BytesIO(body)) as zipped:
                        body = zipped.read(self.a.max_bytes + 1)
                if len(body) > self.a.max_bytes:
                    raise ValueError("decompressed sitemap size limit")
                root = XML.fromstring(body)
                kind = root.tag.split("}")[-1]
                if kind not in {"sitemapindex", "urlset"}:
                    raise ValueError("not a sitemap")
                self.sitemap_aliases.add(row["final"])
                row.update(kind=kind, entries=len(root))
                for item in root:
                    loc = item.find("{*}loc")
                    if loc is None or not loc.text or not loc.text.strip():
                        self.sitemap_complete = False
                        self.finding(url, "missing_sitemap_loc", "high", "Missing loc",
                                     "Absolute URL in each entry", "sitemap")
                        continue
                    target = normalize(loc.text.strip())
                    if not target or not self.allowed(target):
                        self.sitemap_complete = False
                        self.finding(url, "sitemap_outside_scope", "warning", "Invalid or external URL",
                                     "Review sitemap host", "sitemap")
                    elif not (self.resource_allowed(target) if kind == "sitemapindex" else self.public(target)):
                        self.finding(url, "excluded_sitemap_url", "high",
                                     "Private or unsupported URL omitted", "Public indexable URL", "sitemap")
                    elif kind == "sitemapindex":
                        queue.append(target)
                    else:
                        if not self.discover(target, "sitemap"):
                            self.sitemap_complete = False
                            break
                        entries[target].append(url)
            except (ValueError, OSError, EOFError, XML.ParseError, DefusedXmlException) as exc:
                # defusedxml also raises its own security exceptions.
                row["parse_error"] = type(exc).__name__ + ": " + str(exc)[:200]
                self.sitemap_complete = False
                self.finding(url, "declared_sitemap_failed", "high", row["parse_error"],
                             "Valid accessible sitemap", "sitemap")
        if queue:
            self.sitemap_complete = False
            self.finding(self.base + "/", "sitemap_incomplete", "high", len(queue),
                         "Process all sitemap indexes", "audit coverage")
        if not entries:
            self.sitemap_complete = False
            self.finding(self.base + "/", "no_sitemap_inventory", "high", "No valid entries",
                         "Discoverable public sitemap", "sitemap")
        for url, sources in entries.items():
            if len(sources) > 1:
                self.finding(url, "duplicate_sitemap_entry", "warning", len(sources), "One entry", "sitemap")
            if not self.public(url):
                self.finding(self.base + "/", "excluded_sitemap_url", "high",
                             "Private, asset, or unsupported query omitted", "Public indexable route", "sitemap")
            if family(url) == "legacy_product":
                self.finding(url, "legacy_sitemap_url", "high", url, "Current /products/ URL", "sitemap")
        return entries

    def validate(self, row, mode):
        url, expected = row["url"], row["expected"]
        head = row["headers"]
        # Link headers may contain multiple relations.
        header_canonical = canonical_links(head.get("link", ""), row["final"])
        row["header_canonical"] = header_canonical
        directives = row["robots"] + head.get("robots-directives", robots_header(head.get("x-robots-tag", "")))
        row["noindex"] = any(re.search(r"\b(?:noindex|none)\b", d, re.I) for d in directives)
        row["nofollow"] = any(re.search(r"\b(?:nofollow|none)\b", d, re.I) for d in directives)
        def flag(code, severity, observed, expected_value, owner, kind="observed"):
            self.finding(url, code, severity, observed, expected_value, owner, kind, mode)
        canon = row["canonical"] + header_canonical
        if expected and row["noindex"]:
            flag("expected_noindex", "critical", directives, "Indexable page", "SEO metadata")
        if expected and not canon:
            flag("missing_canonical", "warning", "None", "Consistent canonical", "SEO metadata")
        if len(set(canon)) > 1:
            flag("conflicting_canonical", "high", canon, "Single target", "SEO metadata")
        elif len(canon) > 1:
            flag("repeated_canonical", "info", len(canon), "Review redundant declarations", "SEO metadata")
        if row.get("body_canonical_count"):
            flag("canonical_outside_head", "warning", row["body_canonical_count"],
                 "Declare HTML canonicals in head", "SEO metadata")
        if row.get("title_count", 0) > 1:
            flag("multiple_titles", "warning", row["title_count"], "One title element", "SEO metadata")
        if expected and family(url) == "product_or_catalog" and not any(
            {"Product", "https://schema.org/Product"} & set(item["types"]) for item in row["schema"]
        ):
            flag("product_schema_not_observed", "info", "No Product type",
                 "Review actual route intent and visible product data", "SEO metadata", "heuristic")
        if expected and any(v != row["final"] for v in canon):
            flag("canonical_mismatch", "high", canon, "Self canonical for intended URL", "SEO metadata/sitemap")
        for condition, code, severity, observed, goal in [
            (not row["title"], "missing_title", "warning", "Empty", "Descriptive title"),
            (not row["description"], "missing_description", "info", "Empty", "Useful description"),
            (not row["h1"], "missing_h1", "info", "None", "Meaningful heading")]:
            if expected and condition:
                flag(code, severity, observed, goal, "SEO/content")
        if expected and row["words"] < 30:
            flag("thin_or_shell", "warning", row["words"], "Review main content", "rendering/content", "heuristic")
        if row["invalid_jsonld"]:
            flag("invalid_jsonld", "warning", row["invalid_jsonld"], "Parseable JSON-LD", "SEO metadata")
        if row["missing_alt"]:
            flag("missing_alt_attribute", "info", row["missing_alt"], "Review image accessibility", "frontend")
        if row.get("extraction_truncated"):
            flag("extraction_truncated", "warning", "Link or resource limit reached",
                 "Review crawl coverage", "audit coverage", "heuristic")

    def inspect(self, url, mode="html", expected=False):
        google, audit = self.policy(url)
        row, body = self.fetch(url, BOT_UA if mode == "bot" else AUDIT_UA)
        row.update(mode=mode, family=family(url), expected=expected,
                   googlebot_allowed=google, audit_allowed=audit)
        self.rows.append(row)
        if google is False and expected:
            self.finding(url, "robots_blocks_googlebot", "high", "Disallowed", "Crawlable public page", "robots", mode=mode)
        if row["error"]:
            if "challenge" in row["error"].lower():
                self.finding(url, "anti_bot_challenge", "critical", row["error"],
                             "Review origin security policy and verified crawler logs", "hosting/WAF", mode=mode)
            self.finding(url, "fetch_not_completed", "warning", row["error"], "Completed fetch", "audit/hosting", mode=mode)
            return row
        if row["status"] in (401, 403, 429) or (row["status"] or 0) >= 500:
            self.finding(url, "http_access_failure", "high", row["status"],
                         "Accessible public page", "hosting/routing", mode=mode)
        if expected and row["status"] != 200:
            self.finding(url, "expected_non_200", "high", row["status"], "HTTP 200", "routing", mode=mode)
        if expected and len(row["chain"]) > 1:
            severity = "high" if "sitemap" in self.inventory.get(url, ()) else "info"
            self.finding(url, "expected_redirect", severity, row["final"], "Direct canonical response for sitemap URLs", "routing/sitemap", mode=mode)
        if row["status"] != 200:
            return row
        if "html" not in row["headers"].get("content-type", "").lower():
            if expected:
                self.finding(url, "expected_non_html", "high", row["headers"].get("content-type", ""),
                             "HTML document", "routing", mode=mode)
            return row
        row.update(parse_html(body, row["final"]))
        # Persist only in-scope safe links/resources. Never retain private query strings.
        row["links"] = [(v, n) for v, n in row["links"] if self.public(v)]
        row["resources"] = [(v, k) for v, k in row["resources"] if self.resource_allowed(v)]
        row["canonical"] = [v if self.public(v) else "" for v in row["canonical"]]
        self.validate(row, mode)
        if mode == "html":
            self.add_edges(row, mode)
        return row

    def add_edges(self, row, mode):
        for target, nofollow in row.get("links", []):
            if self.public(target):
                edge = (row["final"], target, mode, nofollow or row.get("nofollow", False))
                if edge in self.edges or len(self.edges) < self.a.max_edges:
                    self.edges.add(edge)
                else:
                    self.graph_limited = True
                    self.skips["edge_budget"] += 1
                self.discover(target, mode + "_link")
        for target in row.get("canonical", []) + row.get("header_canonical", []):
            if self.public(target):
                self.discover(target, "canonical")

    def crawl(self, seeds):
        queue = co.deque(dict.fromkeys(seeds))
        queued = set(queue)
        while queue and len(self.pages) < self.a.max_urls and not self.stop:
            url = queue.popleft()
            if url in self.pages or not self.public(url):
                continue
            row = self.inspect(url, expected=bool({"sitemap", "seed"} & self.inventory[url]))
            self.pages[url] = row
            for target in [v for v, _ in row.get("links", [])] + row.get("canonical", []) + row.get("header_canonical", []):
                if self.public(target) and target not in queued and target not in self.pages:
                    queue.append(target)
                    queued.add(target)
            if len(self.pages) % 50 == 0:
                print(f"HTML {len(self.pages)} / discovered {len(self.inventory)}", flush=True)

    def select(self, rows, limit):
        groups = co.defaultdict(co.deque)
        # Preserve family diversity while prioritizing the home page and suspect responses.
        priority = lambda r: (
            0 if r["family"] == "home" else 1,
            0 if "seed" in self.inventory.get(r["url"], ()) else 1,
            0 if r.get("noindex") or r.get("words", 100) < 30 or
                 (r.get("canonical") and r["canonical"] != [r.get("final")]) else 1
        )
        for row in sorted(rows, key=priority):
            groups[row["family"]].append(row)
        out = []
        while groups and len(out) < limit:
            for key in list(groups):
                if len(out) >= limit:
                    break
                out.append(groups[key].popleft())
                if not groups[key]:
                    del groups[key]
        return out

    def inspect_infrastructure(self):
        """Optional direct DNS/TLS observations; these do not traverse HTTP proxies."""
        host = self.origin.hostname
        port = self.origin.port or (443 if self.origin.scheme == "https" else 80)
        try:
            self.infrastructure["dns_addresses"] = sorted({
                item[4][0] for item in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            })
        except OSError as exc:
            self.infrastructure["dns_error"] = type(exc).__name__
        if self.origin.scheme == "https":
            try:
                with socket.create_connection((host, port), timeout=8) as sock:
                    with ssl.create_default_context().wrap_socket(sock, server_hostname=host) as tls:
                        self.infrastructure["tls"] = {
                            "protocol": tls.version(), "expires": tls.getpeercert().get("notAfter")
                        }
            except OSError as exc:
                self.infrastructure["tls_error"] = type(exc).__name__

    def render(self, rows):
        """Render anonymous pages with fresh contexts and the guarded HTTP transport."""
        if not rows:
            return
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as playwright:
                launch = {"executable_path": self.a.chromium_executable} if self.a.chromium_executable else {}
                browser = playwright.chromium.launch(**launch)
                try:
                    for raw in rows:
                        if self.stop:
                            break
                        url = raw["final"]
                        errors, blocked, counts, document = [], [], {"requests": 0, "blocked": 0}, {}
                        started = time.monotonic()
                        context = browser.new_context(
                            user_agent=AUDIT_UA, viewport={"width": 390, "height": 844},
                            is_mobile=True, has_touch=True, service_workers="block",
                            accept_downloads=False)
                        try:
                            if not hasattr(context, "route_web_socket"):
                                raise RuntimeError("Playwright 1.48 or newer required")
                            context.route_web_socket("**/*", lambda ws: ws.close())
                            page = context.new_page()
                            def deny(route, reason):
                                counts["blocked"] += 1
                                if len(blocked) < 100:
                                    blocked.append({"type": route.request.resource_type,
                                                    "method": route.request.method, "reason": reason})
                                route.abort()
                            def route_request(route):
                                req = route.request
                                target = normalize(req.url)
                                is_document = req.resource_type == "document"
                                permitted = (
                                    req.method in {"GET", "HEAD"} and bool(target)
                                    and counts["requests"] < self.a.browser_requests
                                    and time.monotonic() - started < self.a.browser_deadline
                                    and not self.stop
                                    and ((is_document and target == url and self.public(target))
                                         or (not is_document and self.resource_allowed(target, browser=True)
                                             and (ASSET.search(urlsplit(target).path)
                                                  or urlsplit(target).path.startswith("/wp-json/")))))
                                if not permitted:
                                    return deny(route, "scope or budget")
                                counts["requests"] += 1
                                response, data = self.fetch(target, scope="page" if is_document else "browser")
                                if response["error"] or not response["status"] or len(response["chain"]) != 1:
                                    return deny(route, "failed or redirected request")
                                if is_document:
                                    document.update(response)
                                # Do not forward cookies or content-encoding for decompressed bytes.
                                headers = {"content-type": response["headers"].get("content-type", "application/octet-stream")}
                                route.fulfill(status=response["status"], headers=headers, body=data)
                            page.route("**/*", route_request)
                            page.on("pageerror", lambda exc: errors.append(type(exc).__name__) if len(errors) < 30 else None)
                            result = dict(url=raw["url"], mode="render", timestamp=timestamp(),
                                          error="", family=raw["family"], expected=raw["expected"])
                            try:
                                response = page.goto(url, wait_until="domcontentloaded", timeout=45000)
                                page.wait_for_timeout(self.a.render_wait * 1000)
                                if not response or response.status != 200 or not document:
                                    raise ValueError("navigation did not return 200")
                                html = page.content()
                                if len(html.encode("utf-8")) > self.a.max_bytes:
                                    raise ValueError("rendered DOM size limit")
                                reason = challenge_reason(document["headers"], html.encode("utf-8"))
                                if reason:
                                    self.stop = "Browser challenge detected"
                                    raise ValueError(reason)
                                result.update(parse_html(html, url))
                                result["links"] = [(v, n) for v, n in result["links"] if self.public(v)]
                                result["resources"] = []
                                result["canonical"] = [v if self.public(v) else "" for v in result["canonical"]]
                                result.update(final=url, status=response.status, headers=document["headers"])
                                self.validate(result, "render")
                                self.add_edges(result, "render")
                                for key in ("canonical", "title", "robots", "noindex"):
                                    if raw.get(key) != result.get(key):
                                        self.finding(raw["url"], "render_" + key + "_changed", "warning",
                                                     f"{raw.get(key)} -> {result.get(key)}",
                                                     "Consistent initial and rendered metadata", "React/SEO",
                                                     "heuristic", "render")
                                if raw.get("words", 0) < 30 <= result["words"]:
                                    self.finding(raw["url"], "javascript_content_dependency", "warning",
                                                 "Main content increases after rendering", "Review initial HTML",
                                                 "React/server HTML", "heuristic", "render")
                                elif result["words"] >= 100 and result["words"] >= 3 * max(1, raw.get("words", 0)):
                                    self.finding(raw["url"], "large_rendered_content_gain", "info",
                                                 f'{raw.get("words")} -> {result["words"]}',
                                                 "Review initial HTML parity", "React/server HTML", "heuristic", "render")
                                result["render_only_links"] = len(
                                    {v for v, _ in result["links"]} - {v for v, _ in raw.get("links", [])})
                            except Exception as exc:
                                result["error"] = type(exc).__name__
                                self.finding(raw["url"], "render_incomplete", "warning", result["error"],
                                             "Successful browser load", "audit/rendering", mode="render")
                            finally:
                                critical_blocks = any(x["type"] in {"document", "script", "stylesheet", "xhr", "fetch"}
                                                      for x in blocked)
                                result.update(browser_errors=errors, blocked_requests=blocked,
                                              blocked_count=counts["blocked"], browser_requests=counts["requests"],
                                              render_limited=critical_blocks or counts["blocked"] > len(blocked),
                                              elapsed_ms=round((time.monotonic() - started) * 1000))
                                self.rows.append(result)
                                self.rendered[raw["url"]] = result
                            if errors or counts["blocked"]:
                                self.finding(raw["url"], "browser_scope_limited", "info",
                                             {"errors": len(errors), "blocked": counts["blocked"]},
                                             "Review restricted rendering before attributing failures",
                                             "audit/rendering", "heuristic", "render")
                        finally:
                            context.close()
                finally:
                    browser.close()
        except Exception as exc:
            self.render_error = type(exc).__name__
            self.finding(self.base + "/", "render_unavailable", "warning", self.render_error,
                         "Installed compatible Playwright and Chromium", "audit coverage", mode="render")

    def correlate(self, sitemap):
        # An unvisited page may contain links to any sitemap URL. Absence of
        # incoming edges is only meaningful after the HTML inventory is fetched.
        html_graph_complete = (
            self.sitemap_complete and not self.graph_limited and not self.inventory_limited
            and not self.stop
            and all("title" in self.pages.get(u, {}) for u in self.inventory if self.public(u))
        )
        for mode in ("html", "render"):
            if mode == "render" and not self.rendered:
                continue
            graph, incoming = co.defaultdict(set), co.defaultdict(set)
            for source, target, edge_mode, nofollow in self.edges:
                if edge_mode == mode and family(target) == "legacy_product":
                    self.finding(source, "legacy_internal_link", "warning", target,
                                 "Current /products/ link", "frontend/navigation", mode=mode)
                if edge_mode in ({"html"} if mode == "html" else {"html", "render"}) and not nofollow and source != target:
                    graph[source].add(target)
                    incoming[target].add(source)
                    destination = self.pages.get(target, {})
                    if not destination.get("error") and destination.get("status") == 200 and destination.get("final"):
                        graph[source].add(destination["final"])
                        incoming[destination["final"]].add(source)
            home = self.pages.get(self.base + "/", {}).get("final") or self.base + "/"
            depth, queue = {home: 0}, co.deque([home])
            while queue:
                source = queue.popleft()
                for target in graph[source]:
                    if target not in depth:
                        depth[target] = depth[source] + 1
                        queue.append(target)
            for url in sitemap:
                if url not in self.pages:
                    continue
                self.pages[url][mode + "_inlinks"] = len(incoming[url])
                self.pages[url][mode + "_depth"] = depth.get(url)
                # Rendered graph is sampled and cannot establish absence of links.
                if mode == "html" and html_graph_complete and url != home and not incoming[url]:
                    self.finding(url, "no_observed_html_inlinks", "warning", "0 observed",
                                 "Review navigation and crawl coverage", "frontend/navigation", "heuristic")
                if mode == "html" and html_graph_complete and url not in depth:
                    self.finding(url, "not_reached_from_home_html", "warning", "Not reached in observed graph",
                                 "Review navigation and crawl coverage", "frontend/navigation", "heuristic")
        for source, target, mode, _ in self.edges:
            row = self.pages.get(target)
            if row and not row["error"] and row["status"] in (404, 410):
                self.finding(source, "broken_internal_link", "high", target, "Valid link target",
                             "frontend/content", mode=mode)
            elif row and not row["error"] and len(row["chain"]) > 1:
                self.finding(source, "redirecting_internal_link", "warning", target,
                             "Direct canonical link", "frontend/navigation", mode=mode)
        for url, row in self.pages.items():
            for target in set(row.get("canonical", []) + row.get("header_canonical", [])):
                dest = self.pages.get(target)
                if not dest or dest.get("error") or "status" not in dest:
                    continue
                if dest.get("googlebot_allowed") is False:
                    self.finding(url, "canonical_target_blocked", "high", target,
                                 "Crawlable canonical", "SEO/robots")
                elif dest["status"] != 200 or dest.get("noindex") or len(dest.get("chain", [])) > 1:
                    self.finding(url, "canonical_target_problem", "high", target,
                                 "Direct indexable target", "SEO metadata")
                elif any(v != target for v in dest.get("canonical", []) + dest.get("header_canonical", [])):
                    self.finding(url, "canonical_chain_candidate", "warning", target,
                                 "Direct canonical target", "SEO metadata")
        # Detect cycles in the observed canonical graph without recursive traversal.
        targets = {}
        for url, row in self.pages.items():
            values = set(row.get("canonical", []) + row.get("header_canonical", []))
            if len(values) == 1:
                target = next(iter(values))
                if target and target != url and self.public(target):
                    targets[url] = target
        done = set()
        for start in targets:
            path, positions, current = [], {}, start
            while current in targets and current not in done and current not in positions:
                positions[current] = len(path)
                path.append(current)
                current = targets[current]
            if current in positions:
                cycle = path[positions[current]:]
                for node in cycle:
                    self.finding(node, "canonical_cycle", "high",
                                 f"{len(cycle)} URLs: " + " -> ".join(cycle[:8] + [current]),
                                 "Acyclic canonical targets", "SEO metadata")
            done.update(path)
        if self.sitemap_complete:
            for url, row in self.pages.items():
                if (url not in sitemap and "html_link" in self.inventory.get(url, ())
                        and row.get("status") == 200 and not row.get("error")
                        and row.get("final") == url and not row.get("noindex")
                        and row.get("googlebot_allowed") is True
                        and url in row.get("canonical", []) + row.get("header_canonical", [])
                        and family(url) != "legacy_product" and not urlsplit(url).query):
                    self.finding(url, "linked_self_canonical_not_in_sitemap", "info",
                                 "Linked self-canonical URL absent from observed sitemaps",
                                 "Review intended sitemap eligibility", "SEO/sitemap", "heuristic")
        for key in ("title", "text_hash"):
            groups = co.defaultdict(list)
            for url, row in self.pages.items():
                if row.get("expected") and row.get(key) and (key != "text_hash" or row.get("words", 0) >= 30):
                    groups[row[key]].append(url)
            for value, urls in groups.items():
                if len(urls) > 1:
                    for url in urls:
                        self.finding(url, "duplicate_" + key, "warning",
                                     f"{len(urls)} pages; group={sha(value)[:12]}",
                                     "Review distinct content and intent", "SEO/rendering", "heuristic")

    def probes(self, candidates):
        missing = [self.base + prefix + "dtb-audit-missing-" + uuid.uuid4().hex + "/"
                   for prefix in ("/", "/products/", "/categories/")]
        legacy = []
        for row in candidates:
            path = urlsplit(row["url"]).path
            if path.startswith("/products/") and len(path.strip("/").split("/")) == 2:
                p = urlsplit(row["url"])
                legacy.append(urlunsplit((p.scheme, p.netloc, path.replace("/products/", "/product/", 1), "", "")))
        for url in missing + list(dict.fromkeys(legacy))[:self.a.legacy_limit]:
            if self.stop:
                break
            row = self.inspect(url, "probe")
            if row["error"]:
                continue
            if url in missing and row["status"] == 200:
                self.finding(url, "soft_404_candidate", "high", row["final"],
                             "404/410 for missing route", "routing", "heuristic", "probe")
            elif url not in missing:
                first = row["chain"][0]["status"] if row["chain"] else None
                if first not in (301, 308, 404, 410):
                    self.finding(url, "legacy_route_response", "warning", first,
                                 "Permanent redirect to matching product or 404/410", "routing", mode="probe")
                elif first in (301, 308) and row["final"] != url.replace("/product/", "/products/", 1):
                    self.finding(url, "legacy_redirect_target", "warning", row["final"],
                                 "Matching canonical product", "routing", "heuristic", "probe")

    def check_resources(self, candidates):
        found = {}
        for row in candidates:
            for url, kind in row.get("resources", []):
                found.setdefault(url, kind)
        for url, kind in sorted(found.items(), key=lambda pair: (pair[1] == "image", pair[0]))[:self.a.resource_limit]:
            if self.stop:
                break
            row, _ = self.fetch(url, scope="resource")
            row["kind"] = kind
            self.resources.append(row)
            content_type = row["headers"].get("content-type", "").lower()
            if row["error"] or row["status"] != 200 or not any(t in content_type for t in ASSET_TYPES[kind]):
                self.finding(url, "resource_response_problem", "warning" if kind == "image" else "high",
                             row["error"] or f"{row['status']} {content_type}",
                             "Successful appropriate resource", "hosting/build/assets", mode="resource")

    def report(self, sitemap):
        out = Path(self.a.out)
        out.mkdir(parents=True, exist_ok=False)
        def write_csv(name, rows, fields):
            with (out / name).open("w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
                writer.writeheader()
                for row in rows:
                    values = {}
                    for key in fields:
                        value = row.get(key, "")
                        if isinstance(value, (dict, list, tuple)):
                            value = json.dumps(value, ensure_ascii=False)
                        # Prevent spreadsheet formula execution, including leading whitespace.
                        if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
                            value = "'" + value
                        values[key] = value
                    writer.writerow(values)
        eligible = {u for u in sitemap if self.public(u)}
        coverage = {
            "sitemap_urls": len(sitemap), "eligible_sitemap_urls": len(eligible),
            "sitemap_attempted": len(eligible & self.pages.keys()),
            "sitemap_successful_html": sum("title" in self.pages.get(u, {}) for u in eligible),
            "discovered": len(self.inventory), "html_attempted": len(self.pages),
            "html_successful": sum("title" in row for row in self.pages.values()),
            "public_unattempted": sum(self.public(u) and u not in self.pages for u in self.inventory),
            "render_requested": not self.a.no_render and self.a.render_limit > 0, "render_attempted": len(self.rendered),
            "render_successful": sum(not row["error"] and not row.get("render_limited") for row in self.rendered.values()),
            "render_scope_limited": sum(bool(row.get("render_limited")) for row in self.rendered.values()),
            "render_error": self.render_error,
            "bot_simulation_attempted": sum(r["mode"] == "bot" for r in self.rows),
            "resource_checks": len(self.resources), "http_requests": self.requests,
            "stop_reason": self.stop,
            "sitemap_discovery_complete": self.sitemap_complete,
            "graph_limited": self.graph_limited, "inventory_limited": self.inventory_limited,
        }
        timings = sorted(r["final_attempt_ms"] for r in self.pages.values()
                         if "title" in r and r.get("final_attempt_ms") is not None)
        if timings:
            coverage["final_response_ms_median"] = statistics.median(timings)
            coverage["final_response_ms_p95"] = timings[math.ceil(len(timings) * .95) - 1]
        families = co.defaultdict(co.Counter)
        for url in self.inventory:
            counts = families[family(url)]
            counts["inventory"] += 1
            counts["sitemap"] += "sitemap" in self.inventory[url]
            counts["html_attempted"] += url in self.pages
            counts["html_documents"] += "title" in self.pages.get(url, {})
            counts["render_attempted"] += url in self.rendered
        pages = []
        for url in sorted(self.inventory):
            row = self.pages.get(url, {})
            rendered = self.rendered.get(url)
            pages.append(dict(row, url=url, family=family(url), sources=sorted(self.inventory[url]),
                              state=("incomplete" if row.get("error") else "fetched" if row else
                                     "not_tested" if self.public(url) else "excluded"),
                              render_state=("not_tested" if not rendered else
                                            "incomplete" if rendered["error"] else "completed")))
        write_csv("pages.csv", pages, "url family sources state status final elapsed_ms bytes googlebot_allowed audit_allowed title description h1 canonical header_canonical noindex words text_hash html_inlinks html_depth render_inlinks render_depth render_state error".split())
        write_csv("findings.csv", self.findings, "severity code kind url mode observed expected suspected_owner timestamp".split())
        write_csv("links.csv", (dict(zip(("source", "target", "mode", "nofollow"), edge))
                                for edge in sorted(self.edges)), ["source", "target", "mode", "nofollow"])
        groups, owners = co.defaultdict(set), {}
        for finding in self.findings:
            key = finding["severity"], finding["code"]
            groups[key].add(finding["url"])
            owners[key] = finding["suspected_owner"]
        lines = ["# DTB technical indexing audit", "", f"Target: {self.base}",
                 f"Started: {self.started}", f"Finished: {timestamp()}", "", "## Coverage", ""]
        lines += [f"- {key}: {value}" for key, value in coverage.items()]
        lines += ["", "## Findings by distinct URL", "", "| Severity | Finding | URLs | Suspected owner |",
                  "|---|---|---:|---|"]
        order = {"critical": 0, "high": 1, "warning": 2, "info": 3}
        for key, urls in sorted(groups.items(), key=lambda item: (order[item[0][0]], -len(item[1]), item[0][1])):
            lines.append(f"| {key[0]} | {key[1]} | {len(urls)} | {owners[key]} |")
        lines += ["", "## Coverage by URL family", "",
                  "| Family | Inventory | Sitemap | HTML attempted | HTML documents | Render attempted |",
                  "|---|---:|---:|---:|---:|---:|"]
        for name, counts in sorted(families.items()):
            safe_name = name.replace("|", r"\|").replace("\n", " ")
            lines.append("| " + safe_name + " | " + " | ".join(str(counts[k]) for k in
                         ("inventory", "sitemap", "html_attempted", "html_documents", "render_attempted")) + " |")
        lines += ["", "## Priority investigations", ""]
        for key in sorted(groups, key=lambda k: (order[k[0]], -len(groups[k]), k[1])):
            if key[0] in {"critical", "high"}:
                lines.append(f"- {key[1]} — inspect {owners[key]}. Example {sorted(groups[key])[0]}.")
        lines += ["", "## Interpretation limits", "",
                  "- This audit cannot determine Google's indexing or ranking decisions.",
                  "- Googlebot simulation, if enabled, does not verify Googlebot access.",
                  "- Browser rendering uses a restricted, rate-limited same-origin transport. Blocked resources and timing can affect results.",
                  "- Thin content, duplicate content, soft 404 and missing-link findings are candidates for review.",
                  "- Structured data is checked for JSON parsing and type/field inventory, not rich-result eligibility.",
                  "- Samples and untested URLs are not passes. Suspected owners require source tracing.",
                  "- Use Search Console and verified server logs for actual search-engine evidence."]
        lines += ["- Response timings cover the final HTTP attempt, excluding pacing and retries. They are local measurements, not Core Web Vitals.",
                  "- Missing sitemap entries and schema presence are review candidates. Confirm intended page eligibility and route type."]
        (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        settings = vars(self.a).copy()
        settings["seed"] = [self.safe_reference(v) for v in self.a.seed]
        settings["sitemap"] = [self.safe_reference(v) for v in self.a.sitemap]
        evidence = dict(version=VERSION, coverage=coverage, settings=settings, infrastructure=self.infrastructure,
                        sitemaps=self.maps, sitemap_urls=dict(sitemap),
                        robots={k: {"response": v[1], "text": v[2]} for k, v in self.robots.items()},
                        coverage_by_family=families,
                        pages=[{**{k: v for k, v in r.items() if k not in {"links", "resources"}},
                                "link_count": len(r.get("links", [])),
                                "resource_count": len(r.get("resources", []))} for r in self.rows],
                        resource_checks=self.resources, skip_counts=dict(self.skips))
        (out / "evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Reports: {out.resolve()}\n{json.dumps(coverage, indent=2)}")
        incomplete = (bool(self.stop or self.render_error) or not eligible
                      or not self.sitemap_complete or self.graph_limited or self.inventory_limited
                      or coverage["render_scope_limited"] > 0
                      or coverage["sitemap_successful_html"] < len(eligible)
                      or coverage["public_unattempted"] > 0
                      or any(r.get("parse_error") for r in self.maps)
                      or any(r.get("error") for r in self.rendered.values())
                      or any(r.get("error") for r in self.rows if r["mode"] == "bot")
                      or any(r.get("error") for r in self.pages.values()))
        if incomplete:
            return 2
        return 1 if any(f["severity"] in {"critical", "high"} for f in self.findings) else 0

    def safe_reference(self, value):
        resolved = normalize(urljoin(self.base + "/", value))
        return resolved if self.public(resolved) or self.resource_allowed(resolved) else "[excluded]"

    def run(self):
        sitemap = {}
        try:
            if self.a.infrastructure:
                self.inspect_infrastructure()
            sitemap = self.sitemap()
            home = self.base + "/"
            self.discover(home, "seed")
            seeds = [home]
            for seed in self.a.seed:
                url = normalize(urljoin(home, seed))
                if self.public(url):
                    self.discover(url, "seed")
                    seeds.append(url)
                else:
                    self.skips["invalid_seed"] += 1
            self.crawl(seeds + sorted(sitemap))
            candidates = [row for row in self.pages.values() if "title" in row and not row["error"]]
            if self.a.simulate_googlebot:
                for raw in self.select([r for r in candidates if r.get("googlebot_allowed")], self.a.bot_limit):
                    if self.stop:
                        break
                    bot = self.inspect(raw["url"], "bot", raw["expected"])
                    changed = [key for key in ("status", "final", "title", "canonical", "robots", "noindex", "text_hash")
                               if raw.get(key) != bot.get(key)]
                    if changed and not bot["error"]:
                        self.finding(raw["url"], "user_agent_difference", "warning", changed,
                                     "Comparable search metadata", "hosting/rendering", "heuristic", "bot")
            if not self.a.no_render and self.a.render_limit and not self.stop:
                self.render(self.select(candidates, self.a.render_limit))
                self.crawl([u for u in self.inventory if u not in self.pages and self.public(u)])
            if not self.stop:
                self.probes(candidates)
            if not self.stop:
                self.check_resources(candidates)
            self.correlate(sitemap)
        except KeyboardInterrupt:
            self.stop = "Interrupted by operator"
        except Exception as exc:
            self.stop = "Audit error: " + type(exc).__name__
            self.finding(self.base + "/", "audit_error", "high", self.stop,
                         "Completed execution", "audit")
        finally:
            self.session.close()
        return self.report(sitemap)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", "--base", default="https://drywalltoolbox.com")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--quick", action="store_true")
    modes.add_argument("--full", action="store_true")
    parser.add_argument("--out", default="seo-audit-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    parser.add_argument("--seed", action="append", default=[])
    parser.add_argument("--sitemap", action="append", default=[])
    parser.add_argument("--no-render", action="store_true")
    parser.add_argument("--infrastructure", action="store_true",
                        help="Check direct DNS and TLS separately from HTTP proxy traffic")
    parser.add_argument("--simulate-googlebot", action="store_true", help="Opt in to unverified user-agent comparison")
    parser.add_argument("--max-urls", type=int)
    parser.add_argument("--max-requests", type=int, default=10000)
    parser.add_argument("--max-sitemaps", type=int, default=100)
    parser.add_argument("--max-inventory", type=int, default=100000)
    parser.add_argument("--max-edges", type=int, default=500000)
    parser.add_argument("--max-bytes", type=int, default=10_000_000)
    parser.add_argument("--delay", type=float, default=0.5)
    parser.add_argument("--retries", type=int, default=1, help="Retries for transient transport/502/504 failures (0–2)")
    parser.add_argument("--render-limit", type=int)
    parser.add_argument("--bot-limit", type=int, default=24)
    parser.add_argument("--legacy-limit", type=int, default=20)
    parser.add_argument("--resource-limit", type=int, default=50)
    parser.add_argument("--render-wait", type=float, default=3)
    parser.add_argument("--browser-requests", type=int, default=100)
    parser.add_argument("--browser-deadline", type=float, default=75,
                        help="Per-page request admission window in seconds")
    parser.add_argument("--chromium-executable", help="Optional path to a compatible Chromium executable")
    parser.add_argument("--public-api-path", action="append", default=[],
                        help="Exact operator-verified read-only REST path for browser GETs; repeat as needed")
    args = parser.parse_args(argv)
    if args.max_urls is None:
        args.max_urls = 100 if args.quick else 25000 if args.full else 2000
    if args.render_limit is None:
        args.render_limit = 3 if args.quick else 80 if args.full else 12
    base = normalize(args.url)
    private_api = re.compile(
        r"/(?:cart|checkout|orders?|customers?|users?|account|payment|admin|private|me|"
        r"delete|update|create|write|nonce|token|action|logout)(?:/|$)", re.I)
    if any(not re.fullmatch(r"/wp-json/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+){1,6}", path)
           or private_api.search(path) for path in args.public_api_path):
        parser.error("Public API paths must be exact read-only REST paths without private segments")
    if (not base or urlsplit(base).path != "/" or urlsplit(base).query
            or not math.isfinite(args.delay) or args.delay < 0.25
            or not math.isfinite(args.render_wait) or not 0 <= args.render_wait <= 60
            or not math.isfinite(args.browser_deadline) or args.browser_deadline <= 0
            or not 0 <= args.retries <= 2
            or min(args.max_urls, args.max_requests, args.max_sitemaps, args.max_inventory, args.max_edges,
                   args.max_bytes, args.browser_requests) < 1
            or min(args.render_limit, args.bot_limit, args.legacy_limit, args.resource_limit) < 0
            or Path(args.out).exists()):
        parser.error("Invalid origin, limits, delay, or output path already exists")
    args.url = base
    return Audit(args).run()


if __name__ == "__main__":
    sys.exit(main())
