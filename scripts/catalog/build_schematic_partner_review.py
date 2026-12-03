#!/usr/bin/env python3
"""Build a print-ready partner review packet from the public DTB schematic API.

This is a review aid only. It does not change catalog, schematic, or storefront data.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import html
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "reports" / "hotspots"
FIELDS = [
    "brand", "schematic_id", "schematic_title", "category", "family_id",
    "variant_label", "page_number", "hotspot_id", "part_ref",
    "hotspot_x_pct", "hotspot_y_pct", "shape_type", "current_label",
    "current_part_title", "current_mpn", "current_sku", "resolution_state",
    "resolution_method", "current_product_url", "current_product_id",
    "current_product_name", "current_product_sku", "current_product_type",
    "current_product_available", "official_source_url", "official_source_title",
    "official_document_revision_or_date", "official_page_or_locator",
    "manufacturer_listed_part_number", "manufacturer_listed_part_name",
    "confirmed_fitment_or_variant", "review_decision", "reviewer_initials",
    "review_date", "storefront_action", "review_notes",
]


def fetch_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": "DTB-schematic-review-packet/1.0"})
    last_error = None
    for attempt in range(3):
        try:
            with urlopen(request, timeout=45) as response:
                return json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"Could not read public schematic API {url} after 3 attempts: {last_error}") from last_error


def clean(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value)


def review_rows(item: dict) -> list[dict[str, str]]:
    part_map = {str(p.get("part_ref", "")).casefold(): p for p in item.get("parts", [])}
    rows: list[dict[str, str]] = []
    covered_refs: set[str] = set()
    pages = item.get("pages", [])
    for page in pages:
        page_number = page.get("page_number", "")
        expected_refs = [str(ref) for ref in page.get("part_refs", [])]
        occurrences = page.get("hotspot_dataset", {}).get("occurrences", [])
        by_ref: dict[str, list[dict]] = {}
        for occurrence in occurrences:
            by_ref.setdefault(str(occurrence.get("part_ref", "")).casefold(), []).append(occurrence)

        emitted: set[int] = set()
        for part_ref in expected_refs:
            covered_refs.add(part_ref.casefold())
            matches = by_ref.get(part_ref.casefold(), [])
            if not matches:
                rows.append(make_row(item, page, part_ref, None, part_map.get(part_ref.casefold()), "missing_hotspot"))
            for occurrence in matches:
                emitted.add(id(occurrence))
                rows.append(make_row(item, page, part_ref, occurrence, part_map.get(part_ref.casefold()), ""))
        for occurrence in occurrences:
            if id(occurrence) not in emitted:
                ref = str(occurrence.get("part_ref", ""))
                covered_refs.add(ref.casefold())
                rows.append(make_row(item, page, ref, occurrence, part_map.get(ref.casefold()), "hotspot_not_in_page_part_refs"))
    page_placeholder = {"page_number": ""}
    for part in item.get("parts", []):
        ref = str(part.get("part_ref", ""))
        if ref.casefold() not in covered_refs:
            rows.append(make_row(item, page_placeholder, ref, None, part, "part_record_not_in_page_refs_or_hotspots"))
    return rows


def make_row(item: dict, page: dict, part_ref: str, occurrence: dict | None,
             part: dict | None, issue: str) -> dict[str, str]:
    product = (part or {}).get("product") or {}
    coords = (occurrence or {}).get("coordinates") or {}
    brand = item.get("brand") or {}
    category = item.get("category") or {}
    return {
        "brand": clean(brand.get("name") or brand.get("id")),
        "schematic_id": clean(item.get("id")),
        "schematic_title": clean(item.get("title")),
        "category": clean(category.get("name") or category.get("id")),
        "family_id": clean(item.get("family_id")),
        "variant_label": clean(item.get("variant_label")),
        "page_number": clean(page.get("page_number")),
        "hotspot_id": clean((occurrence or {}).get("hotspot_id")),
        "part_ref": part_ref,
        "hotspot_x_pct": clean(coords.get("x_pct")),
        "hotspot_y_pct": clean(coords.get("y_pct")),
        "shape_type": clean((occurrence or {}).get("shape_type")),
        "current_label": clean((occurrence or {}).get("label")),
        "current_part_title": clean((part or {}).get("title")),
        "current_mpn": clean((part or {}).get("mpn")),
        "current_sku": clean((part or {}).get("sku")),
        "resolution_state": clean((part or {}).get("resolution_state")),
        "resolution_method": clean((part or {}).get("resolution_method")),
        "current_product_url": clean((part or {}).get("product_url")),
        "current_product_id": clean(product.get("id")),
        "current_product_name": clean(product.get("name")),
        "current_product_sku": clean(product.get("sku")),
        "current_product_type": clean(product.get("type")),
        "current_product_available": clean((part or {}).get("available")),
        "official_source_url": "",
        "official_source_title": "",
        "official_document_revision_or_date": "",
        "official_page_or_locator": "",
        "manufacturer_listed_part_number": "",
        "manufacturer_listed_part_name": "",
        "confirmed_fitment_or_variant": "",
        "review_decision": issue,
        "reviewer_initials": "",
        "review_date": "",
        "storefront_action": "",
        "review_notes": "",
    }


def esc(value: object) -> str:
    return html.escape(clean(value), quote=True)


def build_html(items: list[dict], rows_by_id: dict[str, list[dict[str, str]]], version: object) -> str:
    counts = Counter()
    for item in items:
        brand = (item.get("brand") or {}).get("name", "Unknown")
        counts[brand] += 1
    summary = "".join(f"<tr><td>{esc(brand)}</td><td>{count}</td></tr>" for brand, count in sorted(counts.items()))
    sections = []
    for item in sorted(items, key=lambda x: ((x.get("brand") or {}).get("name", ""), x.get("title", ""), x.get("id", ""))):
        sid = item.get("id", "")
        pages = item.get("pages", [])
        rows = rows_by_id.get(sid, [])
        brand = (item.get("brand") or {}).get("name", "Unknown")
        category = (item.get("category") or {}).get("name", "")
        meta = " · ".join(filter(None, [category, item.get("variant_label", ""), item.get("family_id", "")]))
        images = []
        for page in pages:
            url = page.get("url", "")
            if url:
                images.append(
                    f'<figure><img src="{esc(url)}" alt="{esc(item.get("title"))}, page {esc(page.get("page_number"))}">'
                    f'<figcaption>Diagram page {esc(page.get("page_number"))} · {esc(page.get("source_checksum", ""))}</figcaption></figure>'
                )
        table_rows = []
        for row in rows:
            status = row["resolution_state"] or row["review_decision"] or "unresolved"
            table_rows.append(
                "<tr>" + "".join(f"<td>{esc(value)}</td>" for value in [
                    row["page_number"], row["part_ref"], row["hotspot_id"],
                    row["current_part_title"], row["current_sku"], status,
                    row["current_product_name"], row["current_product_url"],
                ]) + "<td class='write'></td><td class='write'></td><td class='write'></td></tr>"
            )
        sections.append(f"""
        <section class="diagram">
          <header><h2>{esc(brand)} — {esc(item.get('title') or sid)}</h2>
          <p class="meta">Schematic ID: <code>{esc(sid)}</code> · {esc(meta)} · {len(pages)} page(s) · {len(rows)} review rows</p>
          <p>Review each callout against the manufacturer document. Record the official part number/name and exact source locator below or in the companion CSV. Approve storefront linking only after identity and fitment are confirmed.</p></header>
          <div class="images">{''.join(images) or '<p class="flag">No diagram page image is attached to this live record.</p>'}</div>
          <table><thead><tr><th>Page</th><th>Callout</th><th>Hotspot ID</th><th>Current DTB label</th><th>Current SKU</th><th>Current resolve</th><th>Current product</th><th>Current URL</th><th>Official PN / name</th><th>Official source + page</th><th>Decision / notes</th></tr></thead><tbody>{''.join(table_rows)}</tbody></table>
        </section>""")
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>DTB schematic partner review</title>
    <style>
    @page {{ size: landscape; margin: 0.45in; }}
    body {{ font: 10pt/1.35 Arial,sans-serif; color:#202a32; margin:24px; }} h1 {{ margin-bottom:4px; }}
    h2 {{ margin:0 0 4px; font-size:17pt; }} .cover {{ page-break-after:always; }}
    .diagram {{ page-break-before:always; break-before:page; }} header {{ margin-bottom:10px; }}
    .meta {{ color:#52616c; }} .images {{ display:flex; flex-wrap:wrap; gap:10px; align-items:flex-start; }}
    figure {{ margin:0 0 10px; max-width:100%; break-inside:avoid; }} figure img {{ max-width:9.2in; max-height:6.5in; object-fit:contain; }}
    figcaption {{ font-size:8pt; color:#52616c; }} table {{ border-collapse:collapse; width:100%; font-size:7.5pt; margin-top:10px; }}
    th,td {{ border:1px solid #9aa5ad; padding:4px; vertical-align:top; overflow-wrap:anywhere; }} th {{ background:#e9eef1; }}
    td.write {{ min-width:105px; height:28px; }} .flag {{ padding:12px; background:#fff2cf; }}
    code {{ font-size:8pt; }} @media screen {{ body {{ max-width:1600px; margin:auto; }} .diagram {{ border-top:3px solid #304a5c; padding-top:20px; margin-top:28px; }} }}
    </style></head><body>
    <section class="cover"><h1>Drywall Toolbox — Schematic &amp; Part Callout Review</h1>
    <p>Generated {generated}. Live catalog version: {esc(version)}. Published schematic records: {len(items)}.</p>
    <p><strong>Review method:</strong> confirm the exact model/variant and each diagram callout from an official manufacturer parts list or schematic. Write down the official document name, revision/date, and page/locator. Then confirm the corresponding DTB SKU/product and the model fitment before approving storefront linking. A resolved DTB product is a current system mapping, not manufacturer proof.</p>
    <p>Printed pages include live schematic images and current DTB resolution context. Blank evidence fields are intentionally left for the joint review. Use the companion CSV for searchable/sortable records and fuller notes. This report does not write or approve storefront data.</p>
    <h2>Brand inventory</h2><table><thead><tr><th>Brand</th><th>Records</th></tr></thead><tbody>{summary}</tbody></table></section>
    {''.join(sections)}</body></html>"""


def local_inventory(active_ids: set[str]) -> list[dict[str, str]]:
    """Describe checked-in source records without implying storefront publication."""
    result = []
    for path in sorted((ROOT / "frontend" / "public" / "brands").glob("*/Schematics/**/schematic_data.json")):
        brand_folder = path.relative_to(ROOT / "frontend" / "public" / "brands").parts[0]
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            result.append({
                "brand_folder": brand_folder,
                "relative_path": path.relative_to(ROOT).as_posix(),
                "record_id": "", "title": "", "diagram_pages": "", "legend_pages": "",
                "part_entries": "", "coordinate_entries": "", "nonzero_coordinates": "",
                "exact_id_match_to_live_id": "", "local_data_state": f"invalid_json: {exc}",
            })
            continue
        coords = record.get("coordinates") or {}
        nonzero = sum(1 for c in coords.values() if c.get("x_pct") or c.get("y_pct"))
        ident = clean(record.get("id"))
        parts = record.get("parts") or []
        result.append({
            "brand_folder": brand_folder,
            "relative_path": path.relative_to(ROOT).as_posix(),
            "record_id": ident,
            "title": clean(record.get("title")),
            "diagram_pages": clean(record.get("diagramPages", [])),
            "legend_pages": clean(record.get("legendPages", [])),
            "part_entries": str(len(parts)),
            "coordinate_entries": str(len(coords)),
            "nonzero_coordinates": str(nonzero),
            "exact_id_match_to_live_id": "yes" if ident and ident in active_ids else "no",
            "local_data_state": "empty_placeholder" if not ident and not parts and not coords else "has_parts_no_hotspot_coordinates" if parts and not coords else "has_parts_all_coordinates_zero" if parts and coords and nonzero == 0 else "has_source_data",
        })
    return result


def brand_key(value: str) -> str:
    key = value.casefold().replace(" ", "-")
    return {"tape-tech": "tapetech"}.get(key, key)


def source_diagrams() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    manifest_path = ROOT / "products" / "launch" / "media" / "schematics" / "schematic_source_manifest.csv"
    source_rows = list(csv.DictReader(manifest_path.open(encoding="utf-8-sig", newline="")))
    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in source_rows:
        grouped[(row["brand"], row["schematic_id"])].append(row)
    diagrams = []
    for (brand, schematic_id), pages in sorted(grouped.items()):
        pages.sort(key=lambda x: int(x.get("page") or 0))
        filenames = [row["filename"] for row in pages]
        missing = [name for name in filenames if not (ROOT / "products" / "launch" / "media" / "schematics" / name).is_file()]
        diagrams.append({
            "brand": brand,
            "schematic_id": schematic_id,
            "sku_or_alias": pages[0].get("sku_or_alias", ""),
            "page_count": str(len(pages)),
            "page_numbers": ",".join(row.get("page", "") for row in pages),
            "filenames": " | ".join(filenames),
            "checksums_sha256": " | ".join(row.get("checksum_sha256", "") for row in pages),
            "missing_image_files": " | ".join(missing),
            "image_file_state": "all_pages_present" if not missing else "missing_page_image",
        })
    return diagrams, source_rows


def build_all_source_html(diagrams: list[dict[str, str]], summary_rows: list[dict[str, str]], version: object) -> str:
    sections = []
    media_dir = "../../products/launch/media/schematics/"
    for diagram in diagrams:
        images = []
        filenames = diagram["filenames"].split(" | ") if diagram["filenames"] else []
        pages = diagram["page_numbers"].split(",") if diagram["page_numbers"] else []
        for page, filename in zip(pages, filenames):
            images.append(
                f'<figure><img src="{esc(media_dir + filename)}" alt="{esc(diagram["brand"])} {esc(diagram["sku_or_alias"])} schematic page {esc(page)}">'
                f'<figcaption>Page {esc(page)} · {esc(filename)}</figcaption></figure>'
            )
        sections.append(f"<section class='diagram'><h2>{esc(diagram['brand'])} — {esc(diagram['sku_or_alias'])}</h2>"
                        f"<p>Source diagram ID: <code>{esc(diagram['schematic_id'])}</code> · {esc(diagram['page_count'])} page(s) · {esc(diagram['image_file_state'])}</p>"
                        f"<div class='images'>{''.join(images)}</div></section>")
    table = "".join("<tr>" + "".join(f"<td>{esc(row[field])}</td>" for field in [
        "brand", "live_published_records", "source_diagram_records", "source_image_pages", "local_schematic_data_records"
    ]) + "</tr>" for row in summary_rows)
    return f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><title>All available DTB schematic source diagrams</title>
    <style>@page{{size:landscape;margin:.45in}}body{{font:10pt/1.35 Arial,sans-serif;color:#202a32;margin:24px}}h1{{margin-bottom:4px}}.cover{{page-break-after:always}}.diagram{{page-break-before:always;break-before:page}}.images{{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-start}}figure{{margin:0 0 10px;break-inside:avoid}}figure img{{max-width:9.3in;max-height:6.6in;object-fit:contain}}figcaption{{font-size:8pt;color:#52616c}}table{{border-collapse:collapse;width:100%;font-size:9pt}}td,th{{border:1px solid #98a4ac;padding:5px}}th{{background:#e9eef1}}@media screen{{body{{max-width:1600px;margin:auto}}.diagram{{border-top:3px solid #304a5c;padding-top:20px;margin-top:28px}}}}</style></head><body>
    <section class='cover'><h1>All Available Schematic Source Diagrams</h1><p>Current live API catalog version: {esc(version)}. The following pages include every diagram ID in the tracked source image manifest, whether or not it appears in the live catalog.</p>
    <p>Counts represent separate system surfaces and must not be added together. Live records, source image diagrams, and local schematic-data files do not currently have a verified one-to-one crosswalk. The companion source CSV lists every diagram ID, page image, and checksum; the local inventory lists every schematic_data.json record, including placeholders.</p>
    <table><thead><tr><th>Brand</th><th>Live records</th><th>Source diagram IDs</th><th>Source image pages</th><th>Local data files</th></tr></thead><tbody>{table}</tbody></table></section>
    {''.join(sections)}</body></html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="https://drywalltoolbox.com", help="DTB site base URL")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    base = args.base_url.rstrip("/")
    listing = fetch_json(f"{base}/wp-json/dtb/v1/schematics")
    data = listing.get("data", listing)
    items = data.get("items", [])
    if not items:
        raise RuntimeError("The public schematic API returned no schematic items.")
    def read_detail(item: dict) -> dict:
        sid = str(item.get("id", ""))
        payload = fetch_json(f"{base}/wp-json/dtb/v1/schematics/{quote(sid, safe='-_​')}")
        detail = payload.get("data", payload)
        if detail.get("id") != sid:
            raise RuntimeError(f"Unexpected schematic detail identity for {sid!r}.")
        return detail

    with ThreadPoolExecutor(max_workers=6) as pool:
        details = list(pool.map(read_detail, items))

    all_rows: list[dict[str, str]] = []
    rows_by_id = {}
    brand_counts = Counter()
    state_counts = Counter()
    for item in details:
        rows = review_rows(item)
        rows_by_id[item["id"]] = rows
        all_rows.extend(rows)
        brand_counts[(item.get("brand") or {}).get("name", "Unknown")] += 1
        for part in item.get("parts", []):
            state_counts[part.get("resolution_state", "missing_state")] += 1
    brand_metrics = {}
    for item in details:
        brand = (item.get("brand") or {}).get("name", "Unknown")
        metrics = brand_metrics.setdefault(brand, {
            "published_schematics": 0, "api_part_records": 0,
            "resolved_part_records": 0, "unresolved_part_records": 0,
            "page_part_refs": 0, "hotspot_occurrences": 0,
            "part_records_without_page_hotspot_coverage": 0,
            "hotspot_refs_without_part_record": 0,
        })
        metrics["published_schematics"] += 1
        metrics["api_part_records"] += len(item.get("parts", []))
        for part in item.get("parts", []):
            key = part.get("resolution_state", "")
            if key == "resolved":
                metrics["resolved_part_records"] += 1
            elif key == "unresolved":
                metrics["unresolved_part_records"] += 1
        all_page_refs: set[str] = set()
        all_hotspot_refs: set[str] = set()
        part_refs = {str(x.get("part_ref", "")).casefold() for x in item.get("parts", [])}
        for page in item.get("pages", []):
            refs = {str(ref).casefold() for ref in page.get("part_refs", [])}
            occurrences = page.get("hotspot_dataset", {}).get("occurrences", [])
            hotspot_refs = {str(x.get("part_ref", "")).casefold() for x in occurrences}
            metrics["page_part_refs"] += len(refs)
            metrics["hotspot_occurrences"] += len(occurrences)
            all_page_refs.update(refs)
            all_hotspot_refs.update(hotspot_refs)
        metrics["part_records_without_page_hotspot_coverage"] += len(part_refs - all_page_refs - all_hotspot_refs)
        metrics["hotspot_refs_without_part_record"] += len(all_hotspot_refs - part_refs)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    version = data.get("catalog_version", "unknown")
    stem = f"schematic-partner-review-v{version}"
    csv_path = args.out_dir / f"{stem}.csv"
    html_path = args.out_dir / f"{stem}.html"
    summary_path = args.out_dir / f"{stem}-summary.json"
    local_path = args.out_dir / f"{stem}-local-inventory.csv"
    source_diagrams_path = args.out_dir / f"{stem}-all-available-diagrams.csv"
    brand_counts_path = args.out_dir / f"{stem}-brand-counts.csv"
    source_print_path = args.out_dir / f"{stem}-all-available.html"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(all_rows)
    html_path.write_text(build_html(details, rows_by_id, version), encoding="utf-8")
    local_rows = local_inventory({str(item.get("id")) for item in details})
    with local_path.open("w", encoding="utf-8-sig", newline="") as handle:
        local_fields = list(local_rows[0]) if local_rows else []
        writer = csv.DictWriter(handle, fieldnames=local_fields)
        if local_fields:
            writer.writeheader()
            writer.writerows(local_rows)
    source_diagram_rows, source_page_rows = source_diagrams()
    source_fields = list(source_diagram_rows[0]) if source_diagram_rows else []
    with source_diagrams_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=source_fields)
        if source_fields:
            writer.writeheader()
            writer.writerows(source_diagram_rows)
    local_brand_counts = Counter(row["brand_folder"] for row in local_rows)
    local_state_counts = Counter(row["local_data_state"] for row in local_rows)
    local_not_live = sorted({row["brand_folder"] for row in local_rows if row["exact_id_match_to_live_id"] == "no"})
    live_brand_counts = Counter(brand_key((item.get("brand") or {}).get("id", "")) for item in details)
    source_diagram_counts = Counter(row["brand"] for row in source_diagram_rows)
    source_page_counts = Counter(row["brand"] for row in source_page_rows)
    local_counts_by_key = Counter(brand_key(row["brand_folder"]) for row in local_rows)
    brand_labels = {
        "asgard": "Asgard", "columbia": "Columbia", "dura-stilts": "Dura-Stilts",
        "level5": "Level5", "platinum": "Platinum", "surpro": "SurPro",
        "tapetech": "TapeTech", "usg-sheetrock-tools": "USG-Sheetrock-Tools",
    }
    brand_keys = sorted(set(brand_labels) | set(live_brand_counts) | set(source_diagram_counts) | set(local_counts_by_key))
    brand_summary_rows = [{
        "brand": brand_labels.get(key, key),
        "live_published_records": str(live_brand_counts[key]),
        "source_diagram_records": str(source_diagram_counts[key]),
        "source_image_pages": str(source_page_counts[key]),
        "local_schematic_data_records": str(local_counts_by_key[key]),
    } for key in brand_keys]
    with brand_counts_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(brand_summary_rows[0]))
        writer.writeheader()
        writer.writerows(brand_summary_rows)
    source_print_path.write_text(build_all_source_html(source_diagram_rows, brand_summary_rows, version), encoding="utf-8")
    summary = {
        "source": f"{base}/wp-json/dtb/v1/schematics",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "catalog_version": version,
        "published_schematic_records": len(details),
        "brands": dict(sorted(brand_counts.items())),
        "part_resolution_states": dict(sorted(state_counts.items())),
        "callout_review_rows": len(all_rows),
        "live_brand_metrics": dict(sorted(brand_metrics.items())),
        "unique_schematic_ids": len({item.get("id") for item in details}),
        "local_source_json_records": len(local_rows),
        "local_source_records_by_brand_folder": dict(sorted(local_brand_counts.items())),
        "local_source_record_states": dict(sorted(local_state_counts.items())),
        "local_brand_folders_with_records_without_exact_live_id_match": local_not_live,
        "tracked_source_diagram_records": len(source_diagram_rows),
        "tracked_source_diagrams_by_brand": dict(sorted(Counter(row["brand"] for row in source_diagram_rows).items())),
        "tracked_source_image_pages": len(source_page_rows),
        "tracked_source_image_pages_by_brand": dict(sorted(source_page_counts.items())),
        "tracked_source_image_files_missing": sum(bool(row["missing_image_files"]) for row in source_diagram_rows),
        "files": [csv_path.name, html_path.name, local_path.name, source_diagrams_path.name, brand_counts_path.name, source_print_path.name],
        "limitations": [
            "Generated from current public DTB API output.",
            "Current product resolution does not establish official manufacturer identity or fitment.",
            "Human review must cite official source, document revision/date, and page/locator before storefront approval.",
            "Every live API part record is represented in the CSV; records missing from page callouts or hotspot occurrences are explicitly flagged.",
            "Local source records are tracked separately and are not classified as unpublished solely by failure to match a live ID; an explicit crosswalk may be required.",
            "Source diagram records are grouped from the tracked schematic_source_manifest.csv; local schematic data and live records remain separate where no verified crosswalk exists.",
            "No DTB schematic, catalog, or storefront data was changed.",
        ],
    }
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary, "csv": str(csv_path), "print_packet": str(html_path)}, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
