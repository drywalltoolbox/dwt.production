#!/usr/bin/env python3
"""Materialize and inventory Columbia's official schematic-library PDFs.

The source-page manifest and Context batch output are inputs. This script only
copies the original PDF bytes into the local source folder; it does not alter
storefront/catalog data or existing schematic assets.
"""

from __future__ import annotations

import base64
import csv
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlparse

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "products/launch/media/schematics/columbia_official"
SOURCE_PAGE = "https://www.columbiatools.com/dealer-resources/schematics/"
RESOURCE_JSON = DEST / "source_page_resources.json"
MANIFEST = DEST / "official-resource-manifest.csv"
README = DEST / "README.md"
STAGED_BATCHES = [DEST / "_batch_part0.ndjson.gz", DEST / "_batch_part1.ndjson.gz"]
CSV_FIELDS = [
    "title", "section", "resource_type", "page_count", "source_url",
    "local_filename", "local_relative_path", "bytes", "sha256",
    "link_labels", "fetch_status",
]


def safe_filename(url: str) -> str:
    name = unquote(Path(urlparse(url).path).name)
    if not name or not re.fullmatch(r"[A-Za-z0-9._() -]+\.pdf", name, re.I):
        raise ValueError(f"Refusing unsafe/non-PDF source filename from {url!r}")
    return name


def read_batch_records() -> dict[str, dict]:
    results = {}
    for path in STAGED_BATCHES:
        if not path.is_file():
            continue
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            for line in handle:
                record = json.loads(line)
                url = record.get("url", "")
                if url in results:
                    raise ValueError(f"Duplicate source URL in batch output: {url}")
                if record.get("status") != "ok":
                    raise ValueError(f"Official resource fetch did not succeed: {url}: {record.get('status')}")
                byte_result = record.get("result", {}).get("bytes", {})
                payload = (byte_result.get("data") or {}).get("base64")
                if not byte_result.get("success") or not payload:
                    raise ValueError(f"Official resource response has no original bytes: {url}")
                raw = base64.b64decode(payload, validate=True)
                if not raw.startswith(b"%PDF-"):
                    raise ValueError(f"Resource is not a PDF: {url}")
                results[url] = {"bytes": raw, "content_type": (byte_result.get("data") or {}).get("contentType", "")}
    return results


def main() -> int:
    resources_doc = json.loads(RESOURCE_JSON.read_text(encoding="utf-8-sig"))
    resources = resources_doc.get("resources", [])
    fetched = read_batch_records()
    expected = {item["url"] for item in resources}
    if fetched and expected != set(fetched):
        missing = sorted(expected - set(fetched))
        extra = sorted(set(fetched) - expected)
        raise ValueError(f"Fetched/source URL set mismatch. Missing={missing}; extra={extra}")

    filename_owner: dict[str, str] = {}
    rows = []
    for resource in resources:
        url = resource["url"]
        filename = safe_filename(url)
        if filename in filename_owner and filename_owner[filename] != url:
            raise ValueError(f"Different official URLs use the same basename {filename!r}")
        filename_owner[filename] = url
        labels = resource.get("references", [])
        title = labels[0].get("title", filename) if labels else filename
        section = labels[0].get("section", "").replace("\ufffd", "–") if labels else ""
        resource_type = labels[0].get("type", "") if labels else ""
        target = DEST / filename
        if url in fetched:
            raw = fetched[url]["bytes"]
        elif target.is_file():
            raw = target.read_bytes()
        else:
            raise FileNotFoundError(f"No downloaded original exists for official resource: {url}")
        if not raw.startswith(b"%PDF-"):
            raise ValueError(f"Local source file is not a PDF: {target}")
        if target.exists():
            existing = target.read_bytes()
            if existing != raw:
                raise FileExistsError(f"Existing official PDF differs; refusing overwrite: {target}")
        else:
            target.write_bytes(raw)
        reader = PdfReader(str(target), strict=False)
        if not reader.pages:
            raise ValueError(f"Downloaded PDF has no readable pages: {url}")
        rows.append({
            "title": title,
            "section": section,
            "resource_type": resource_type,
            "page_count": str(len(reader.pages)),
            "source_url": url,
            "local_filename": filename,
            "local_relative_path": target.relative_to(ROOT).as_posix(),
            "bytes": str(len(raw)),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "link_labels": json.dumps(labels, ensure_ascii=False, separators=(",", ":")),
            "fetch_status": "downloaded_and_pdf_parsed",
        })

    with MANIFEST.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    sections = Counter(row["section"] or "Unclassified" for row in rows)
    types = Counter(row["resource_type"] or "Unclassified" for row in rows)
    lines = [
        "# Columbia Official Schematics and Manuals",
        "",
        f"Source directory: [{SOURCE_PAGE}]({SOURCE_PAGE})",
        f"Captured from the official page on {resources_doc.get('captured_at', 'unknown date')}.",
        "",
        f"Saved {len(rows)} unique linked PDF resources ({sum(int(row['page_count']) for row in rows)} total PDF pages).",
        "The original PDF bytes are preserved without conversion. These files are manufacturer source references; they have not been projected to WooCommerce or used to change interactive hotspot mappings.",
        "",
        "## Resource types",
        "",
    ]
    lines.extend(f"- {kind}: {count}" for kind, count in sorted(types.items()))
    lines += ["", "## Columbia page sections", ""]
    lines.extend(f"- {section}: {count}" for section, count in sorted(sections.items()))
    lines += ["", "## Integrity and index", "", "Every local PDF is listed with its exact source URL, listed title/category, PDF page count, byte size, and SHA-256 in [official-resource-manifest.csv](official-resource-manifest.csv).", ""]
    README.write_text("\n".join(lines), encoding="utf-8")

    staged_removed = []
    for path in STAGED_BATCHES:
        if path.is_file():
            path.unlink()
            staged_removed.append(path.name)
    print(json.dumps({
        "official_resources_saved": len(rows),
        "total_pdf_pages": sum(int(row["page_count"]) for row in rows),
        "types": dict(sorted(types.items())),
        "sections": dict(sorted(sections.items())),
        "manifest": str(MANIFEST),
        "readme": str(README),
        "staging_archives_removed": staged_removed,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    main()
