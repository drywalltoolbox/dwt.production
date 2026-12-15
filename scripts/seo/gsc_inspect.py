"""Read-only Search Console URL Inspection using local gcloud ADC."""
import argparse
import itertools
import json
import shutil
import subprocess
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", default="sc-domain:drywalltoolbox.com")
    parser.add_argument("--urls", type=Path, required=True, help="UTF-8 file with one public URL per line")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--workers", type=int, default=1, help="Concurrent read-only inspections, 1 to 6")
    args = parser.parse_args()
    checkpoint = args.out.with_suffix(".jsonl")
    if (args.limit < 1 or args.limit > 1000 or not 1 <= args.workers <= 6
            or args.out.suffix.lower() != ".json" or args.out.exists() or checkpoint.exists()):
        parser.error("Use a limit from 1 to 1000, 1 to 6 workers and new output files")
    if args.site not in ("sc-domain:drywalltoolbox.com", "https://drywalltoolbox.com/"):
        parser.error("Unsupported DTB property")
    urls = list(dict.fromkeys(line.strip() for line in args.urls.read_text(encoding="utf-8-sig").splitlines() if line.strip()))
    if not urls:
        parser.error("The URL file is empty")
    for url in urls:
        p = urlsplit(url)
        if p.scheme != "https" or p.netloc != "drywalltoolbox.com" or p.username or p.password:
            parser.error("All URLs must use the HTTPS DTB origin")
    cli = shutil.which("gcloud")
    if not cli:
        parser.error("gcloud is required")
    token = subprocess.run(
        [cli, "auth", "application-default", "print-access-token"],
        capture_output=True, text=True, timeout=60, check=True,
    ).stdout.strip()
    def inspect(url):
        try:
            response = requests.post(
                "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
                headers={"Authorization": "Bearer " + token},
                json={"inspectionUrl": url, "siteUrl": args.site, "languageCode": "en-US"},
                timeout=30,
            )
            row = {"url": url, "http_status": response.status_code}
            if response.ok:
                result = response.json().get("inspectionResult", {}).get("indexStatusResult", {})
                for key in ("verdict", "coverageState", "robotsTxtState", "indexingState",
                            "lastCrawlTime", "pageFetchState", "googleCanonical", "userCanonical",
                            "sitemap", "crawledAs"):
                    if key in result:
                        row[key] = result[key]
        except (requests.RequestException, ValueError) as exc:
            row = {"url": url, "http_status": 0, "error": type(exc).__name__}
        finally:
            time.sleep(1)
        return row

    results = []
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pending_urls = iter(urls[:args.limit])
    with checkpoint.open("x", encoding="utf-8") as stream, ThreadPoolExecutor(max_workers=args.workers) as pool:
        pending = {pool.submit(inspect, url) for url in itertools.islice(pending_urls, args.workers)}
        stopped = False
        while pending:
            done, pending = wait(pending, return_when=FIRST_COMPLETED)
            for future in done:
                row = future.result()
                results.append(row)
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                if row["http_status"] != 200:
                    stopped = True
            if not stopped:
                for url in itertools.islice(pending_urls, len(done)):
                    pending.add(pool.submit(inspect, url))
            if len(results) % 50 == 0:
                print(f"Inspected {len(results)} URLs", flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({
        "observed_at": datetime.now(timezone.utc).isoformat(), "site": args.site,
        "requested": min(len(urls), args.limit), "results": results,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(results)} inspection results to {args.out}")
    return 0 if len(results) == min(len(urls), args.limit) and all(r["http_status"] == 200 for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
