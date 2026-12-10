#!/usr/bin/env python3
"""Archive in-scope TapeTech schematics linked by Great Lakes' schematic index.

Requires cloudscraper and beautifulsoup4. PDF page counts are added when PyMuPDF
is installed. Great Lakes source pages and source PDFs are kept as evidence;
this script does not edit DTB configuration, catalog, or storefront data.

Run from any directory:
    python scrape_great_lakes_tapetech_schematics.py --download-pdfs
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

try:
    import cloudscraper
    from bs4 import BeautifulSoup
except ImportError as exc:
    raise SystemExit(
        "Missing dependency. Install with: python -m pip install cloudscraper beautifulsoup4"
    ) from exc

try:
    import fitz  # type: ignore[import-not-found]
except ImportError:
    fitz = None


INDEX_URL = "https://greatlakestapingtools.com/schematics"
ALLOWED_HOST = "greatlakestapingtools.com"
PDF_PATH_PREFIX = "/sites/default/files/schematics/pdf/"
PACKAGE_DIR = Path(__file__).resolve().parent
PDF_DIR = PACKAGE_DIR / "great-lakes-source-pdfs"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def get_model(path: str, title: str) -> str:
    match = re.search(r"\(([A-Za-z0-9-]+)\)\s*$", title)
    if match:
        return match.group(1).upper()
    # The model code is the final slug token for these Great Lakes records.
    match = re.search(r"-([a-z0-9]+(?:-[a-z0-9]+)?)$", path, re.IGNORECASE)
    if not match:
        raise RuntimeError(f"Could not identify model code: {title} ({path})")
    return match.group(1).replace("-", "-").upper()


def scope_for(model: str) -> str:
    code = model.upper()
    if code.startswith("PAHC") or code.startswith("EHC"):
        return "EXCLUDED_POWER_ASSIST_OR_MAXXBOX"
    return "IN_SCOPE"


def discover_index_rows(scraper: object) -> tuple[bytes, list[dict[str, str]], int]:
    response = scraper.get(INDEX_URL, timeout=60)  # type: ignore[attr-defined]
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")

    # Deduplicate thumbnail, title, and More Info anchors by canonical detail path.
    pages: dict[str, list[str]] = {}
    for anchor in soup.find_all("a", href=True):
        url = urljoin(INDEX_URL, anchor["href"].strip())
        parsed = urlparse(url)
        if (
            parsed.scheme != "https"
            or parsed.hostname != ALLOWED_HOST
            or not parsed.path.startswith("/schematic/")
            or parsed.path.startswith("/schematics/")
            or "tapetech" not in parsed.path.casefold()
        ):
            continue
        label = clean_text(anchor.get_text(" ", strip=True))
        if label and label.casefold() != "more info":
            pages.setdefault(parsed.path, []).append(label)

    rows: list[dict[str, str]] = []
    for path, labels in pages.items():
        title = next(
            (label for label in labels if "schematic" in label.casefold()),
            labels[0],
        )
        detail_url = f"https://{ALLOWED_HOST}{path}"
        model = get_model(path, title)
        rows.append(
            {
                "title": title,
                "model": model,
                "detail_url": detail_url,
                "scope": scope_for(model),
            }
        )

    if not rows:
        raise RuntimeError("No TapeTech schematic detail pages found on the Great Lakes index")
    return response.content, rows, len(pages)


def resolve_pdf(scraper: object, detail_url: str) -> tuple[bytes, str]:
    response = scraper.get(detail_url, timeout=60)  # type: ignore[attr-defined]
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")
    candidates: list[str] = []
    for anchor in soup.find_all("a", href=True):
        url = urljoin(detail_url, anchor["href"].strip())
        parsed = urlparse(url)
        if (
            parsed.scheme == "https"
            and parsed.hostname == ALLOWED_HOST
            and parsed.path.startswith(PDF_PATH_PREFIX)
            and parsed.path.casefold().endswith(".pdf")
        ):
            candidates.append(url)
    unique = list(dict.fromkeys(candidates))
    if len(unique) != 1:
        raise RuntimeError(f"Expected one Great Lakes PDF at {detail_url}; found {len(unique)}")
    return response.content, unique[0]


def safe_filename(source_url: str, model: str) -> str:
    name = Path(unquote(urlparse(source_url).path)).name
    if not name.lower().endswith(".pdf"):
        raise RuntimeError(f"Unexpected PDF filename in {source_url}")
    # Distinct source URLs can occasionally use the same basename.
    return f"{model}__{name}"


def download_pdf(scraper: object, source_url: str, destination: Path) -> bytes:
    last_error: Exception | None = None
    for attempt in range(1, 4):
        try:
            response = scraper.get(source_url, timeout=60)  # type: ignore[attr-defined]
            response.raise_for_status()
            content = response.content
            if len(content) < 1024 or b"%PDF-" not in content[:1024]:
                raise RuntimeError(
                    f"Not a valid PDF (content-type={response.headers.get('Content-Type', 'unknown')})"
                )
            temporary = destination.with_suffix(destination.suffix + ".part")
            temporary.write_bytes(content)
            temporary.replace(destination)
            return content
        except Exception as exc:  # network exceptions vary by cloudscraper version
            last_error = exc
            if attempt < 3:
                time.sleep(min(2**attempt, 8))
    raise RuntimeError(f"Download failed after 3 attempts: {last_error}") from last_error


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download-pdfs",
        action="store_true",
        help="download Great Lakes PDFs for in-scope rows (excluded box families are never downloaded)",
    )
    parser.add_argument("--delay-seconds", type=float, default=0.25)
    args = parser.parse_args()
    if args.delay_seconds < 0:
        parser.error("--delay-seconds cannot be negative")

    PDF_DIR.mkdir(parents=True, exist_ok=True)

    scraper = cloudscraper.create_scraper(
        browser={"browser": "chrome", "platform": "windows", "desktop": True}
    )
    scraper.headers.update({"User-Agent": USER_AGENT})  # type: ignore[attr-defined]
    _index_html, rows, discovered_page_count = discover_index_rows(scraper)

    # Fetch every discovered TapeTech detail page, including the excluded families,
    # so the inventory proves what was considered. Only scoped PDFs are downloaded.
    for index, row in enumerate(rows, start=1):
        _detail_html, pdf_url = resolve_pdf(scraper, row["detail_url"])
        row["pdf_url"] = pdf_url
        if index < len(rows):
            time.sleep(args.delay_seconds)

    # Deduplicate repeated library entries by the PDF URL, retaining every index row.
    included_urls: list[str] = []
    for row in rows:
        row["local_filename"] = ""
        row["duplicate_of_entry"] = ""
        row["download_status"] = "excluded_by_scope" if row["scope"] != "IN_SCOPE" else "metadata_only"
        row["page_count"] = ""
        row["bytes"] = ""
        row["sha256"] = ""
        if row["scope"] == "IN_SCOPE":
            included_urls.append(row["pdf_url"])

    unique_urls = list(dict.fromkeys(included_urls))
    owner_by_url: dict[str, str] = {}
    first_title_by_url: dict[str, str] = {}
    for row in rows:
        if row["scope"] == "IN_SCOPE":
            owner_by_url.setdefault(row["pdf_url"], row["model"])
            row["local_filename"] = safe_filename(row["pdf_url"], owner_by_url[row["pdf_url"]])
            first_title = first_title_by_url.setdefault(row["pdf_url"], row["title"])
            if first_title != row["title"]:
                row["duplicate_of_entry"] = first_title

    if args.download_pdfs:
        for index, source_url in enumerate(unique_urls, start=1):
            model = owner_by_url[source_url]
            destination = PDF_DIR / safe_filename(source_url, model)
            content = download_pdf(scraper, source_url, destination)
            page_count = ""
            if fitz is not None:
                with fitz.open(stream=content, filetype="pdf") as document:
                    page_count = str(document.page_count)
            for row in rows:
                if row["scope"] == "IN_SCOPE" and row["pdf_url"] == source_url:
                    row["page_count"] = page_count
                    row["bytes"] = str(len(content))
                    row["sha256"] = hashlib.sha256(content).hexdigest()
                    row["download_status"] = (
                        "downloaded" if not row["duplicate_of_entry"] else "same_pdf_as_other_index_entry"
                    )
            print(f"Saved {index}/{len(unique_urls)} {destination.name} ({len(content)} bytes)")
            if index < len(unique_urls):
                time.sleep(args.delay_seconds)

    fields = [
        "title",
        "model",
        "scope",
        "detail_url",
        "pdf_url",
        "local_filename",
        "duplicate_of_entry",
        "download_status",
        "page_count",
        "bytes",
        "sha256",
    ]
    with (PACKAGE_DIR / "great-lakes-tapetech-schematic-manifest.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "index_url": INDEX_URL,
        "index_http_status": 200,
        "discovered_tapetech_detail_pages": len(rows),
        "unique_detail_paths": discovered_page_count,
        "in_scope_index_rows": sum(row["scope"] == "IN_SCOPE" for row in rows),
        "excluded_power_assist_or_maxxbox_rows": sum(
            row["scope"] != "IN_SCOPE" for row in rows
        ),
        "unique_in_scope_pdf_urls": len(unique_urls),
        "pdfs_downloaded": bool(args.download_pdfs),
        "page_count_tool": "PyMuPDF" if fitz is not None else None,
    }
    (PACKAGE_DIR / "great-lakes-tapetech-capture-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
