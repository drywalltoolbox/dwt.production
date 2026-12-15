#!/usr/bin/env python3
"""Download and extract TapeTech's publicly linked troubleshooting guide PDFs.

The script intentionally follows only PDF links present on the configured
first-party page. It preserves source PDF bytes, writes page-delimited UTF-8
text, and emits a SHA-256 manifest with the source URL for every asset.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import cloudscraper
from bs4 import BeautifulSoup
from pypdf import PdfReader


SOURCE_PAGE = "https://tapetech.com/learning-center/troubleshooting-guides/"
EXPECTED_HOST = "tapetech.com"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_stem(label: str, url: str) -> str:
    parsed_name = Path(urlparse(url).path).stem
    raw = parsed_name or label
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", raw).strip("-._")
    return cleaned[:140] or "tapetech-troubleshooting-guide"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("docs/marketing/knowledge-base/guides/tapetech"),
        help="Destination directory (default: docs/marketing/knowledge-base/guides/tapetech)",
    )
    parser.add_argument("--source-page", default=SOURCE_PAGE)
    args = parser.parse_args()

    page_host = (urlparse(args.source_page).hostname or "").lower()
    if page_host != EXPECTED_HOST:
        raise SystemExit(f"Refusing non-TapeTech source page: {args.source_page}")

    scraper = cloudscraper.create_scraper()
    page_response = scraper.get(args.source_page, timeout=30)
    page_response.raise_for_status()
    soup = BeautifulSoup(page_response.content, "html.parser")

    links: list[dict[str, str]] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        href = urljoin(args.source_page, anchor["href"].strip())
        parsed = urlparse(href)
        if parsed.scheme not in {"https", "http"} or (parsed.hostname or "").lower() != EXPECTED_HOST:
            continue
        if not parsed.path.lower().endswith(".pdf") or href in seen:
            continue
        seen.add(href)
        links.append({"label": anchor.get_text(" ", strip=True), "url": href})

    if not links:
        raise SystemExit("No first-party PDF assets found on the troubleshooting page")

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, object]] = []
    for link in links:
        response = scraper.get(link["url"], timeout=45)
        response.raise_for_status()
        content = response.content
        if not content.startswith(b"%PDF-"):
            raise RuntimeError(f"Response is not a PDF: {link['url']}")

        stem = safe_stem(link["label"], link["url"])
        pdf_path = output_dir / f"{stem}.pdf"
        text_path = output_dir / f"{stem}.txt"
        pdf_path.write_bytes(content)
        reader = PdfReader(str(pdf_path), strict=True)
        page_text = [page.extract_text() or "" for page in reader.pages]
        text = "\n\n".join(
            f"--- Page {index} ---\n{page.strip()}" for index, page in enumerate(page_text, start=1)
        ).rstrip() + "\n"
        text_path.write_text(text, encoding="utf-8", newline="\n")

        records.append(
            {
                "label": link["label"],
                "source_url": link["url"],
                "pdf_file": pdf_path.name,
                "text_file": text_path.name,
                "bytes": len(content),
                "pages": len(reader.pages),
                "sha256": sha256(content),
                "extracted_characters": len(text.strip()),
                "extraction_empty_pages": [
                    index for index, page in enumerate(page_text, start=1) if not page.strip()
                ],
            }
        )

    manifest = {
        "source_page": args.source_page,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "asset_count": len(records),
        "assets": records,
        "notes": [
            "Scope is every unique first-party PDF hyperlink found on the source page at retrieval time.",
            "PDF files preserve the downloaded source bytes; text files are convenience extractions.",
            "Check extraction_empty_pages and consult the corresponding PDF for diagrams or image-only content.",
        ],
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"Retrieved {len(records)} PDF assets into {output_dir}")
    for record in records:
        print(f"{record['pdf_file']}: {record['pages']} pages, {record['bytes']} bytes, sha256 {record['sha256']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
