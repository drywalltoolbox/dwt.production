#!/usr/bin/env python3
"""Capture Columbia Tools NZ's download table; PDF downloads require opt-in.

Requires cloudscraper and beautifulsoup4. The script keeps original PDF bytes,
stores a copy of the scraped source page, and writes auditable row and file
inventories. It does not update catalog or storefront data.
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
    import fitz
except ImportError:
    fitz = None


SOURCE_URL = "https://www.columbiatools.co.nz/pages/downloads"
DEFAULT_OUTPUT = (
    Path(__file__).resolve().parents[2]
    / "products"
    / "launch"
    / "media"
    / "schematics"
    / "columbia_official"
    / "new_zealand_downloads_2026-12-07"
)
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
OFFICIAL_ALTERNATE_SOURCES = {
    # The NZ download currently resolves to a 553-byte HTML 404 page. Columbia's
    # official schematics library lists the same document title at this URL.
    "Extendable Box Handle Repair Manual": (
        "https://www.columbiatools.com/wp-content/uploads/2022/03/"
        "Trouble_Shooting__Maintenance_Guide-1.pdf"
    )
}


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def collect_rows(html: bytes) -> list[dict[str, str | int]]:
    soup = BeautifulSoup(html, "html.parser")
    heading = next(
        (
            node
            for node in soup.find_all(["h1", "h2", "h3", "h4"])
            if clean_text(node.get_text(" ", strip=True)).casefold()
            == "product catalogues"
        ),
        None,
    )
    if heading is None:
        raise RuntimeError("Could not find the 'Product Catalogues' section heading.")

    table = heading.find_next("table")
    if table is None:
        raise RuntimeError("The 'Product Catalogues' section has no table.")

    rows: list[dict[str, str | int]] = []
    for row_number, tr in enumerate(table.find_all("tr"), start=1):
        pdf_links = []
        for anchor in tr.find_all("a", href=True):
            absolute_url = urljoin(SOURCE_URL, anchor["href"].strip())
            parsed = urlparse(absolute_url)
            if (
                parsed.scheme == "https"
                and parsed.hostname == "www.columbiatools.co.nz"
                and parsed.path.lower().endswith(".pdf")
            ):
                pdf_links.append((clean_text(anchor.get_text(" ", strip=True)), absolute_url))
        if not pdf_links:
            continue

        # The first PDF link carries the row label; the second is the same
        # document's "Download Now" action.
        title = next(
            (label for label, _ in pdf_links if label and label.casefold() != "download now"),
            "",
        )
        title = title.removeprefix("Columbia ").strip() or Path(
            unquote(urlparse(pdf_links[0][1]).path)
        ).stem.replace("_", " ")
        rows.append(
            {
                "table_row": row_number,
                "title": title,
                "source_url": pdf_links[0][1],
            }
        )

    if not rows:
        raise RuntimeError("No PDF links found in the 'Product Catalogues' table.")
    return rows


def download_file(
    scraper: object,
    source_url: str,
    destination: Path,
    retries: int,
) -> tuple[int, str]:
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            response = scraper.get(source_url, timeout=60)  # type: ignore[attr-defined]
            response.raise_for_status()
            content = response.content
            if b"%PDF-" not in content[:1024]:
                raise RuntimeError(
                    f"Response is not a PDF (content-type={response.headers.get('Content-Type', 'unknown')})"
                )
            temporary = destination.with_suffix(destination.suffix + ".part")
            temporary.write_bytes(content)
            temporary.replace(destination)
            return len(content), hashlib.sha256(content).hexdigest()
        except Exception as exc:  # network/library exceptions vary by cloudscraper version
            last_error = exc
            if attempt < retries:
                time.sleep(min(2**attempt, 8))
    raise RuntimeError(f"Download failed after {retries} attempts: {last_error}") from last_error


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"archive directory (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--download-pdfs",
        action="store_true",
        help="download the linked PDFs into the output directory (explicit opt-in)",
    )
    parser.add_argument("--retries", type=int, default=3, help="attempts per PDF (default: 3)")
    parser.add_argument(
        "--delay-seconds",
        type=float,
        default=0.25,
        help="minimum pause between PDF downloads (default: 0.25)",
    )
    args = parser.parse_args()
    if args.retries < 1 or args.delay_seconds < 0:
        parser.error("--retries must be positive and --delay-seconds cannot be negative")

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    scraper = cloudscraper.create_scraper(
        browser={"browser": "chrome", "platform": "windows", "desktop": True}
    )
    scraper.headers.update({"User-Agent": USER_AGENT})

    page_response = scraper.get(SOURCE_URL, timeout=60)
    page_response.raise_for_status()
    html = page_response.content
    page_rows = collect_rows(html)

    # Preserve every source-table row while downloading each distinct URL once.
    unique: dict[str, dict[str, str | int]] = {}
    for row in page_rows:
        unique.setdefault(str(row["source_url"]), row)

    filename_urls: dict[str, str] = {}
    for source_url in unique:
        filename = Path(unquote(urlparse(source_url).path)).name
        if not filename.lower().endswith(".pdf"):
            raise RuntimeError(f"Unexpected file name in source URL: {source_url}")
        previous = filename_urls.setdefault(filename.casefold(), source_url)
        if previous != source_url:
            raise RuntimeError(
                f"Different source URLs resolve to the same local filename: {previous} / {source_url}"
            )

    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (output_dir / "source-page.html").write_bytes(html)
    (output_dir / "source-page-table-rows.json").write_text(
        json.dumps(
            {
                "source_url": SOURCE_URL,
                "captured_at_utc": timestamp,
                "http_status": page_response.status_code,
                "table_row_count": len(page_rows),
                "unique_pdf_count": len(unique),
                "rows": page_rows,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    if not args.download_pdfs:
        print(
            f"Captured {len(page_rows)} source table rows and {len(unique)} unique PDF links. "
            "No PDFs downloaded. Pass --download-pdfs to opt in."
        )
        return 0

    manifest: list[dict[str, str | int]] = []
    manifest_path = output_dir / "official-resource-manifest.csv"
    previous_rows: dict[str, dict[str, str]] = {}
    if manifest_path.is_file():
        with manifest_path.open("r", encoding="utf-8-sig", newline="") as handle:
            previous_rows = {
                row["source_url"]: row for row in csv.DictReader(handle) if row.get("source_url")
            }
    for index, (source_url, row) in enumerate(unique.items(), start=1):
        filename = Path(unquote(urlparse(source_url).path)).name
        destination = output_dir / filename
        download_url = source_url
        try:
            if destination.is_file():
                existing = destination.read_bytes()
                if b"%PDF-" in existing[:1024]:
                    size = len(existing)
                    sha256 = hashlib.sha256(existing).hexdigest()
                    previous = previous_rows.get(source_url, {})
                    download_url = previous.get("download_url") or source_url
                    source_note = previous.get("source_note") or (
                        "Reused a valid PDF already present in the archive."
                    )
                else:
                    destination.unlink()
                    raise RuntimeError("Existing destination is not a valid PDF.")
            else:
                try:
                    size, sha256 = download_file(scraper, source_url, destination, args.retries)
                    source_note = "Downloaded from the exact NZ page link."
                except RuntimeError:
                    alternate = OFFICIAL_ALTERNATE_SOURCES.get(str(row["title"]))
                    if not alternate:
                        raise
                    download_url = alternate
                    size, sha256 = download_file(scraper, alternate, destination, args.retries)
                    source_note = (
                        "The NZ page link returned non-PDF HTML; retrieved the same titled "
                        "document from Columbia's official schematics library."
                    )
            page_count = None
            if fitz is not None:
                with fitz.open(destination) as document:
                    page_count = document.page_count
            manifest.append(
                {
                    "table_row": row["table_row"],
                    "title": row["title"],
                    "source_url": source_url,
                    "download_url": download_url,
                    "local_path": destination.relative_to(output_dir).as_posix(),
                    "pages": page_count if page_count is not None else "",
                    "bytes": size,
                    "sha256": sha256,
                    "source_note": source_note,
                    "status": "saved",
                }
            )
            print(f"[{index}/{len(unique)}] saved {filename} ({size} bytes)")
        except Exception as exc:
            manifest.append(
                {
                    "table_row": row["table_row"],
                    "title": row["title"],
                    "source_url": source_url,
                    "download_url": download_url,
                    "local_path": "",
                    "pages": "",
                    "bytes": 0,
                    "sha256": "",
                    "source_note": "",
                    "status": f"failed: {exc}",
                }
            )
            print(f"[{index}/{len(unique)}] FAILED {filename}: {exc}", file=sys.stderr)
        if index < len(unique) and args.delay_seconds:
            time.sleep(args.delay_seconds)

    with manifest_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "table_row",
                "title",
                "source_url",
                "download_url",
                "local_path",
                "pages",
                "bytes",
                "sha256",
                "source_note",
                "status",
            ],
        )
        writer.writeheader()
        writer.writerows(manifest)

    summary = {
        "source_url": SOURCE_URL,
        "captured_at_utc": timestamp,
        "source_table_rows": len(page_rows),
        "unique_pdf_links": len(unique),
        "saved": sum(row["status"] == "saved" for row in manifest),
        "failed": sum(str(row["status"]).startswith("failed:") for row in manifest),
        "total_pdf_pages": sum(int(row["pages"]) for row in manifest if row["pages"] != ""),
        "manifest": manifest_path.name,
    }
    (output_dir / "archive-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
