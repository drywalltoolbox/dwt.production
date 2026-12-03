#!/usr/bin/env python3
"""Audit TapeTech's official schematic library and save only confirmed-current tools.

The official library is inventoried in full. A PDF is downloaded only when every
tool model in its official tags maps to a published TapeTech product that is not
marked discontinued in the official product catalog. Ambiguous/unmatched models
are documented but not downloaded.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "products/launch/media/schematics/tapetech_official"
PAGE_URL = "https://tapetech.com/parts-and-schematics/"
PRODUCTS_URL = "https://tapetech.com/wp-json/wc/store/v1/products"
MEDIA_URL = "https://tapetech.com/wp-json/wp/v2/media"
GUIDES_URL = "https://tapetech.com/operation-guides/"
MANIFEST = DEST / "official-resource-manifest.csv"
RESOURCE_JSON = DEST / "source_page_resources.json"
README = DEST / "README.md"
FIELDS = [
    "title", "model_tags", "source_page_url", "source_document_url",
    "download_url", "official_product_status", "status_evidence",
    "local_filename", "local_relative_path", "page_count", "bytes", "sha256",
    "fetch_status",
]


def normalize_code(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def fetch_products(session: requests.Session) -> list[dict]:
    first = session.get(PRODUCTS_URL, params={"per_page": 100, "page": 1}, timeout=60)
    first.raise_for_status()
    pages = int(first.headers.get("X-WP-TotalPages", "1"))
    if pages > 100:
        raise RuntimeError(f"Unexpected unbounded product pagination: {pages} pages")
    result = first.json()
    for page in range(2, pages + 1):
        response = session.get(PRODUCTS_URL, params={"per_page": 100, "page": page}, timeout=60)
        response.raise_for_status()
        result.extend(response.json())
        time.sleep(0.08)
    if len(result) != int(first.headers.get("X-WP-Total", len(result))):
        raise RuntimeError("TapeTech product API pagination count does not match X-WP-Total")
    return result


def product_status(product: dict) -> tuple[str, str]:
    categories = [category.get("slug", "") for category in product.get("categories", [])]
    description = html.unescape(re.sub(r"<[^>]+>", " ", product.get("description", "")))
    description = re.sub(r"\s+", " ", description).strip()
    evidence = []
    if "discontinued-products" in categories:
        evidence.append("official product is in discontinued-products category")
    if re.search(r"\bdiscontinued\b|\bretired\b", description, re.I):
        evidence.append("official product description explicitly says discontinued/retired")
    if evidence:
        return "DISCONTINUED_OR_RETIRED", "; ".join(evidence)
    return "CURRENT_LISTED", "published official product record; no discontinued/retired marker or category"


def resolve_document_pdf(session: requests.Session, source_url: str, document_id: str = "") -> str:
    if urlparse(source_url).path.lower().endswith(".pdf"):
        return source_url
    if document_id.isdigit():
        media = session.get(MEDIA_URL, params={"parent": document_id, "per_page": 100}, timeout=60)
        media.raise_for_status()
        attachments = [item.get("source_url", "") for item in media.json()
                       if item.get("mime_type") == "application/pdf" and item.get("source_url")]
        if len(set(attachments)) == 1:
            return attachments[0]
    response = session.get(source_url, timeout=60)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    links = [a.get("href", "") for a in soup.select("a[href]")]
    pdfs = [urljoin(response.url, link) for link in links if urlparse(link).path.lower().endswith(".pdf")]
    if len(set(pdfs)) != 1:
        raise RuntimeError(f"Expected one official PDF target on document page {source_url}; found {pdfs}")
    return pdfs[0]


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": "DTB schematic source audit/1.0 (official public resource retrieval)"})

    response = session.get(PAGE_URL, timeout=60)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    table = soup.select_one("table.posts-data-table")
    if not table:
        raise RuntimeError("Official TapeTech page no longer exposes the expected schematic resource table")

    products = fetch_products(session)
    sku_index: dict[str, list[dict]] = {}
    for product in products:
        sku = product.get("sku") or ""
        if sku:
            sku_index.setdefault(normalize_code(sku), []).append(product)

    records = []
    for tr in table.select("tbody tr"):
        cells = tr.find_all("td")
        if len(cells) < 3:
            continue
        title = cells[0].get_text(" ", strip=True)
        raw_tags = cells[1].get_text(" ", strip=True)
        tags = [part.strip() for part in raw_tags.split(",") if part.strip()]
        link = cells[2].select_one("a.dlp-download-link[href]")
        if not link:
            raise RuntimeError(f"Official resource row has no download link: {title}")
        document_url = link["href"].strip()

        matches_by_tag = {tag: sku_index.get(normalize_code(tag), []) for tag in tags}
        statuses = []
        evidence = []
        matched_products = []
        unresolved = []
        for tag, matches in matches_by_tag.items():
            if not matches:
                # TapeTech's schematic tag 07TTC is an official spelling for product SKU 07TT-C.
                if normalize_code(tag) == normalize_code("07TT-C"):
                    matches = sku_index.get(normalize_code("07TT-C"), [])
                # The official MWS01TT drawing uses the catalog product SKU MWS01-TT.
                if not matches and normalize_code(tag) == normalize_code("MWS01TT"):
                    matches = sku_index.get(normalize_code("MWS01-TT"), [])
            if not matches:
                unresolved.append(tag)
                continue
            for product in matches:
                status, proof = product_status(product)
                statuses.append(status)
                evidence.append(f"{tag} -> SKU {product.get('sku')} ({proof}; {product.get('permalink')})")
                matched_products.append(product)

        if unresolved:
            status = "UNVERIFIED_NOT_SAVED"
            evidence.append("no exact official published product SKU match for: " + ", ".join(unresolved))
        elif any(item == "DISCONTINUED_OR_RETIRED" for item in statuses):
            status = "DISCONTINUED_OR_RETIRED_NOT_SAVED"
        elif statuses and all(item == "CURRENT_LISTED" for item in statuses):
            status = "CURRENT_LISTED_SAVED"
        else:
            status = "UNVERIFIED_NOT_SAVED"
            evidence.append("no official product status could be established")

        record = {
            "title": title,
            "model_tags": tags,
            "source_page_url": PAGE_URL,
            "source_document_url": document_url,
            "source_document_id": tr.get("entity_id", ""),
            "download_url": "",
            "official_product_status": status,
            "status_evidence": evidence,
        }
        if status == "CURRENT_LISTED_SAVED":
            record["download_url"] = resolve_document_pdf(session, document_url, record["source_document_id"])
        records.append(record)

    # The manufacturer maintains a separate operations-guide library. Include
    # only guides whose complete model-tag set also maps to confirmed-current
    # products in the schematic audit above.
    guide_response = session.get(GUIDES_URL, timeout=60)
    guide_response.raise_for_status()
    guide_soup = BeautifulSoup(guide_response.text, "html.parser")
    guide_table = guide_soup.select_one("table.posts-data-table")
    if not guide_table:
        raise RuntimeError("Official TapeTech operation-guides page has no resource table")

    current_codes = set()
    for record in records:
        if record["official_product_status"] == "CURRENT_LISTED_SAVED":
            current_codes.update(normalize_code(tag) for tag in record["model_tags"])
    # Official table shorthand differs from the actual product SKU in these two cases.
    current_codes.update({normalize_code("07TT-C"), normalize_code("MWS01-TT")})

    guides = []
    for tr in guide_table.select("tbody tr"):
        cells = tr.find_all("td")
        if len(cells) < 3:
            continue
        title = cells[0].get_text(" ", strip=True)
        tags = [part.strip() for part in cells[1].get_text(" ", strip=True).split(",") if part.strip()]
        if not tags or not all(normalize_code(tag) in current_codes for tag in tags):
            continue
        link = cells[2].select_one("a.dlp-download-link[href]")
        if not link:
            raise RuntimeError(f"Official current tool guide has no download link: {title}")
        guides.append({"title": title, "model_tags": tags, "source_url": link["href"].strip()})

    guide_dir = DEST / "operation_guides"
    guide_dir.mkdir(parents=True, exist_ok=True)
    guide_files: dict[str, dict] = {}
    for guide in guides:
        url = guide["source_url"]
        if url not in guide_files:
            filename = Path(urlparse(url).path).name
            if not re.fullmatch(r"[A-Za-z0-9._() -]+\.pdf", filename, re.I):
                raise RuntimeError(f"Refusing unsafe official guide filename: {filename}")
            target = guide_dir / filename
            download = session.get(url, timeout=90)
            download.raise_for_status()
            raw = download.content
            if not raw.startswith(b"%PDF-"):
                raise RuntimeError(f"Official guide did not return PDF bytes: {url}")
            if target.exists() and target.read_bytes() != raw:
                raise FileExistsError(f"Existing official guide differs; refusing overwrite: {target}")
            if not target.exists():
                target.write_bytes(raw)
            reader = PdfReader(str(target), strict=False)
            if not reader.pages:
                raise RuntimeError(f"Official guide PDF has no readable pages: {url}")
            guide_files[url] = {
                "filename": filename,
                "path": target.relative_to(ROOT).as_posix(),
                "pages": len(reader.pages),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
    guide_manifest = guide_dir / "operation-guide-manifest.csv"
    with guide_manifest.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "title", "model_tags", "source_url", "local_filename", "local_relative_path",
            "page_count", "bytes", "sha256", "fetch_status",
        ])
        writer.writeheader()
        for guide in guides:
            saved = guide_files[guide["source_url"]]
            writer.writerow({
                "title": guide["title"],
                "model_tags": ", ".join(guide["model_tags"]),
                "source_url": guide["source_url"],
                "local_filename": saved["filename"],
                "local_relative_path": saved["path"],
                "page_count": saved["pages"],
                "bytes": saved["bytes"],
                "sha256": saved["sha256"],
                "fetch_status": "downloaded_original_pdf" if guide["source_url"] in guide_files else "not_downloaded",
            })

    counts = Counter(record["official_product_status"] for record in records)
    if not records:
        raise RuntimeError("Official TapeTech page returned no schematic entries; refusing to publish an empty audit")

    rows = []
    for record in records:
        row = {field: "" for field in FIELDS}
        row.update({
            "title": record["title"],
            "model_tags": ", ".join(record["model_tags"]),
            "source_page_url": record["source_page_url"],
            "source_document_url": record["source_document_url"],
            "download_url": record["download_url"],
            "official_product_status": record["official_product_status"],
            "status_evidence": " | ".join(record["status_evidence"]),
            "fetch_status": "not_downloaded_by_discontinued_or_unverified_filter",
        })
        if record["official_product_status"] == "CURRENT_LISTED_SAVED":
            filename = Path(urlparse(record["download_url"]).path).name
            if not re.fullmatch(r"[A-Za-z0-9._() -]+\.pdf", filename, re.I):
                raise RuntimeError(f"Refusing unsafe official PDF filename: {filename}")
            target = DEST / filename
            download = session.get(record["download_url"], timeout=90)
            download.raise_for_status()
            raw = download.content
            if not raw.startswith(b"%PDF-"):
                raise RuntimeError(f"Official resource did not return PDF bytes: {record['download_url']}")
            if target.exists() and target.read_bytes() != raw:
                raise FileExistsError(f"Existing local file differs; refusing overwrite: {target}")
            if not target.exists():
                target.write_bytes(raw)
            reader = PdfReader(str(target), strict=False)
            if not reader.pages:
                raise RuntimeError(f"Downloaded official PDF has no readable pages: {record['download_url']}")
            row.update({
                "local_filename": filename,
                "local_relative_path": target.relative_to(ROOT).as_posix(),
                "page_count": str(len(reader.pages)),
                "bytes": str(len(raw)),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "fetch_status": "downloaded_original_pdf_and_parsed",
            })
        rows.append(row)

    with MANIFEST.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    source_data = {
        "captured_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "schematic_page": PAGE_URL,
        "product_catalog_api": PRODUCTS_URL,
        "operation_guides_page": GUIDES_URL,
        "published_product_records_audited": len(products),
        "resources": records,
        "counts": dict(sorted(counts.items())),
        "operation_guides": guides,
    }
    RESOURCE_JSON.write_text(json.dumps(source_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    saved_rows = [row for row in rows if row["fetch_status"] == "downloaded_original_pdf_and_parsed"]
    saved_pages = sum(int(row["page_count"]) for row in saved_rows)
    guide_pages = sum(item["pages"] for item in guide_files.values())
    grouped = {}
    for row in rows:
        grouped.setdefault(row["official_product_status"], []).append(row["model_tags"])
    readme = [
        "# TapeTech Current-Tool Schematics",
        "",
        f"Official schematic library: [{PAGE_URL}]({PAGE_URL})",
        f"Official product status cross-check: [{PRODUCTS_URL}]({PRODUCTS_URL})",
        f"Audit captured {source_data['captured_at']}; reviewed all {len(records)} schematic entries and {len(products)} published TapeTech product records.",
        "",
        f"Saved {len(saved_rows)} schematic PDFs ({saved_pages} total pages), retaining original manufacturer PDF bytes.",
        "Only entries whose model tags map to published TapeTech products without an official discontinued/retired marker were downloaded.",
        f"Also saved {len(guide_files)} unique current-tool operation and maintenance guide PDFs ({guide_pages} pages) from TapeTech's official guides page.",
        "",
        "## Entry counts by official product status",
        "",
    ]
    readme.extend(f"- {key}: {value}" for key, value in sorted(counts.items()))
    readme += [
        "",
        "## Exclusions and uncertainty",
        "",
        "Discontinued/retired models and unmatched model tags are listed in the manifest with the official evidence and were not downloaded. An unmatched model is excluded because the official source did not establish current status; it is not treated as current by default.",
        "",
        "## Version note",
        "",
        "TapeTech lists three 90T drawings (current/revision, and historical pre-2014). The official product record for 90T is currently published and not marked discontinued, so all three official variants are saved. Confirm tool generation before using a revision-specific parts list.",
        "",
        "## Integrity and index",
        "",
        "[official-resource-manifest.csv](official-resource-manifest.csv) inventories every schematic page entry and its status decision. [operation_guides/operation-guide-manifest.csv](operation_guides/operation-guide-manifest.csv) inventories the current-tool reference guides. Both record source URL, local path, page count, size, and SHA-256. [source_page_resources.json](source_page_resources.json) stores the schematic/product audit inputs and status evidence.",
        "",
        "No DTB storefront, product, schematic record, or hotspot data was changed by this archival audit.",
        "",
    ]
    README.write_text("\n".join(readme), encoding="utf-8")
    print(json.dumps({
        "source_entries": len(records),
        "published_products_audited": len(products),
        "status_counts": dict(sorted(counts.items())),
        "saved_pdfs": len(saved_rows),
        "saved_pdf_pages": saved_pages,
        "current_tool_operation_guides": len(guide_files),
        "operation_guide_page_count": guide_pages,
        "manifest": str(MANIFEST),
        "readme": str(README),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
