"""Aggregate local access logs for Googlebot IPs in Google's published common ranges."""
import argparse
import collections
import datetime
import hashlib
import ipaddress
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

LOG = re.compile(
    r'^(\S+)\s+\S+\s+\S+\s+\[([^\]]+)\]\s+"(\S+)\s+([^ ]+)\s+[^"]+"'
    r'\s+(\d{3})\s+\S+\s+"[^"]*"\s+"([^"]*)"'
)


def family(path):
    for prefix, name in (
        ("/parts/schematics/", "schematics"),
        ("/products/brands/", "brands"),
        ("/category/", "categories"),
        ("/products/", "products"),
    ):
        if path.startswith(prefix):
            return name
    return "other"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranges", type=Path, required=True, help="Google common-crawlers.json")
    parser.add_argument("--inspection", type=Path, required=True)
    parser.add_argument("--logs", nargs="+", type=Path, required=True)
    parser.add_argument("--php-errors", type=Path, help="Optional UTC PHP error log for time correlation")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Output must be a new file")
    raw_ranges = args.ranges.read_bytes()
    ranges = json.loads(raw_ranges)
    networks = [
        ipaddress.ip_network(p.get("ipv4Prefix") or p["ipv6Prefix"])
        for p in ranges["prefixes"]
    ]
    if not networks:
        parser.error("Empty crawler range list")
    inspection = json.loads(args.inspection.read_text(encoding="utf-8-sig"))
    states = {r["url"]: r.get("coverageState", "unknown") for r in inspection["results"]}
    counts = collections.Counter()
    statuses = collections.Counter()
    days = collections.Counter()
    matched = collections.Counter()
    day_status = collections.Counter()
    redirects = collections.Counter()
    sitemap_errors = collections.Counter()
    seen_urls = set()
    ip_cache = {}
    php_errors = collections.defaultdict(list)
    if args.php_errors:
        with args.php_errors.open(encoding="utf-8", errors="replace") as stream:
            for line in stream:
                match = re.search(
                    r'\[(\d{2}-\w{3}-\d{4} \d{2}:\d{2}:\d{2}) UTC\].*?PHP (Parse error|Fatal error):',
                    line, re.IGNORECASE,
                )
                if not match:
                    continue
                source = re.search(r'wp-content/mu-plugins/([a-zA-Z0-9_/-]+\.php)', line)
                php_errors[match[1]].append((match[2], source[1] if source else "other"))
    error_matches = collections.Counter()
    for path in args.logs:
        with path.open(encoding="utf-8", errors="replace") as stream:
            for line in stream:
                counts["lines"] += 1
                m = LOG.match(line)
                if not m:
                    counts["unparsed"] += 1
                    continue
                ip, timestamp, method, target, status, agent = m.groups()
                if "googlebot" not in agent.lower():
                    continue
                counts["googlebot_ua"] += 1
                if ip not in ip_cache:
                    try:
                        addr = ipaddress.ip_address(ip)
                        ip_cache[ip] = any(addr in network for network in networks)
                    except ValueError:
                        ip_cache[ip] = False
                if not ip_cache[ip]:
                    counts["unverified_googlebot_ua"] += 1
                    continue
                counts["range_verified_googlebot_ua"] += 1
                day = timestamp.split(":")[0]
                days[day] += 1
                day_status[(day, status)] += 1
                parsed = urlsplit(target)
                if method != "GET" or parsed.scheme or parsed.netloc:
                    continue
                if int(status) >= 500 and args.php_errors:
                    try:
                        utc = datetime.datetime.strptime(timestamp, "%d/%b/%Y:%H:%M:%S %z").astimezone(datetime.timezone.utc)
                        signatures = tuple(sorted(set(php_errors.get(utc.strftime("%d-%b-%Y %H:%M:%S"), []))))
                        error_matches[signatures] += 1
                    except ValueError:
                        error_matches[()] += 1
                route = parsed.path
                statuses[(family(route), status)] += 1
                if status == "301":
                    root = route.split("/")[1] if route.startswith("/") else ""
                    root = root if root in ("product", "products", "wp", "") else "other"
                    redirects[(root, route.endswith("/"), bool(parsed.query))] += 1
                # Match clean canonical paths only. Query strings may contain private data.
                if parsed.query:
                    counts["verified_get_with_query"] += 1
                    continue
                url = "https://drywalltoolbox.com" + route
                if url in states:
                    seen_urls.add(url)
                    matched[(states[url], status)] += 1
                    if int(status) >= 500:
                        sitemap_errors[(url, day, status)] += 1
    report = {
        "range_creation_time": ranges.get("creationTime"),
        "range_sha256": hashlib.sha256(raw_ranges).hexdigest(),
        "counts": dict(counts),
        "verified_requests_by_day": dict(sorted(days.items())),
        "verified_requests_by_day_status": [
            {"day": k[0], "status": k[1], "requests": n} for k, n in sorted(day_status.items())
        ],
        "server_error_same_second_php_signatures": [
            {"signatures": [{"type": kind, "source": source} for kind, source in signatures], "requests": n}
            for signatures, n in sorted(error_matches.items())
        ],
        "verified_redirect_shapes": [
            {"root": k[0], "trailing_slash": k[1], "query": k[2], "requests": n}
            for k, n in sorted(redirects.items())
        ],
        "sitemap_server_errors": [
            {"url": k[0], "day": k[1], "status": k[2], "requests": n}
            for k, n in sorted(sitemap_errors.items())
        ],
        "verified_get_by_family_status": [
            {"family": k[0], "status": k[1], "requests": n} for k, n in sorted(statuses.items())
        ],
        "inspection_urls_seen": len(seen_urls),
        "inspection_requests_by_state_status": [
            {"coverage_state": k[0], "status": k[1], "requests": n} for k, n in sorted(matched.items())
        ],
        "limitations": [
            "IP range match uses the supplied current Google list, not a historical list.",
            "Assumes logged IP is the client IP and input files do not overlap.",
            "Range and user-agent match does not distinguish all Google common crawler products.",
        ],
    }
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
