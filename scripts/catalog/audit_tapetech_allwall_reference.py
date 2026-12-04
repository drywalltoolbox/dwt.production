#!/usr/bin/env python3
"""Read-only TapeTech catalog/schematic coverage audit against All-Wall.

All-Wall's public BigCommerce category API is used only to inventory its
current TapeTech parts assortment and category coverage. Manufacturer identity,
part numbers, compatibility, and schematics are compared against DTB's
canonical sources; no production or catalog data is modified.
"""

from __future__ import annotations

import csv
import html
import json
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urljoin, urlparse, urlunparse

import requests
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/work/tapetech-allwall-audit-2026-12-03"
LANDING_URL = "https://www.all-wall.com/parts/tapetech-taping-tools-parts"
CATALOG = ROOT / "products/launch/official/dtb_official_catalog.csv"
SCHEMATIC_MASTER = ROOT / "products/launch/universal_parts/references/all_brands_schematic_parts_master.csv"
SCHEMATIC_PDFS = ROOT / "products/launch/media/schematics/tapetech_official"
USER_AGENT = "DTB public catalog coverage audit/1.0"
MAX_PAGES = 100
PAGE_LIMIT = 100
DELAY_SECONDS = 0.08


def get(session: requests.Session, url: str) -> requests.Response:
    response = session.get(url, timeout=45)
    response.raise_for_status()
    return response


def api_url_from_category(session: requests.Session, category_url: str) -> tuple[str, str, int, int]:
    page = get(session, category_url)
    soup = BeautifulSoup(page.text, "html.parser")
    for image in soup.select("img[src*='/api/cacheable/items?']"):
        # BeautifulSoup already decoded HTML entities. Calling html.unescape a
        # second time corrupts the query key `currency` (`&currency` is also
        # an HTML named character reference).
        src = image.get("src", "")
        if not src:
            continue
        api_url = urljoin(page.url, src)
        query = parse_qs(urlparse(api_url).query)
        if "fieldset" in query and "limit" in query:
            pdf_links = sum(1 for a in soup.select("a[href]") if ".pdf" in a["href"].casefold())
            schematic_mentions = soup.get_text(" ", strip=True).casefold().count("schematic")
            return api_url, page.url, pdf_links, schematic_mentions
    raise RuntimeError(f"Could not identify category search API on {category_url}")


def set_query(url: str, **updates: str) -> str:
    parts = urlparse(url)
    query = parse_qs(parts.query, keep_blank_values=True)
    for key, value in updates.items():
        query[key] = [str(value)]
    return urlunparse(parts._replace(query=urlencode(query, doseq=True)))


def fetch_all_items(session: requests.Session, api_url: str) -> tuple[int, list[dict], list[dict]]:
    first_url = set_query(api_url, limit=PAGE_LIMIT, offset=0)
    first = get(session, first_url).json()
    total = int(first.get("total", 0))
    if total < 0 or total > 20000:
        raise RuntimeError(f"Unexpectedly large/unbounded category result: {total}")
    items = list(first.get("items", []))
    facets = list(first.get("facets", []))
    pages = (total + PAGE_LIMIT - 1) // PAGE_LIMIT
    if pages > MAX_PAGES:
        raise RuntimeError(f"Page bound exceeded: {pages}")
    for page in range(1, pages):
        time.sleep(DELAY_SECONDS)
        payload = get(session, set_query(api_url, limit=PAGE_LIMIT, offset=page * PAGE_LIMIT)).json()
        items.extend(payload.get("items", []))
    if len(items) != total:
        raise RuntimeError(f"Pagination mismatch: expected {total}, retrieved {len(items)}")
    return total, items, facets


def classify_non_individual(item: dict, style_labels: set[str]) -> tuple[str, str]:
    kit_styles = sorted(label for label in style_labels if "kit" in label.casefold())
    if kit_styles:
        return "non_individual", "allwall_style:" + " | ".join(kit_styles)
    name = item.get("display_name", "")
    if re.search(r"\bkit\b", name, re.IGNORECASE):
        return "non_individual", "allwall_product_name:kit"
    if re.search(r"\b\d+\s*(?:pack|pk)\b|\(\s*\d+\s*pk\s*\)", name, re.IGNORECASE):
        return "non_individual", "allwall_product_name:multi_pack"
    return "individual_part", ""


def clean_item(item: dict) -> dict:
    # Never ingest or use the retailer's internal SKU/item ID. The MPN is the
    # manufacturer identity and is compared to DTB's official catalog SKU.
    image_groups = item.get("itemimages_detail", {}) or {}
    image_urls = []
    for group in image_groups.values():
        for image in (group or {}).get("urls", []):
            if image.get("url"):
                image_urls.append(image["url"])
    online_price = (item.get("onlinecustomerprice_detail") or {}).get("onlinecustomerprice", "")
    return {
        "manufacturer": item.get("manufacturer", ""),
        "manufacturer_part_number": item.get("mpn", ""),
        "display_name": item.get("storedisplayname2") or item.get("displayname") or "",
        "alternate_display_name": item.get("displayname") or "",
        "description": item.get("storedescription", ""),
        "product_url": urljoin("https://www.all-wall.com/", item.get("urlcomponent", "")),
        "online_price": online_price,
        "online_price_formatted": item.get("onlinecustomerprice_formatted", ""),
        "price_level_1": item.get("pricelevel1", ""),
        "price_level_1_formatted": item.get("pricelevel1_formatted", ""),
        "stock_status_at_capture": "in_stock" if item.get("isinstock") else "out_of_stock",
        "stock_quantity_at_capture": item.get("quantityavailable", ""),
        "backorderable_at_capture": item.get("isbackorderable", ""),
        "image_urls": " | ".join(dict.fromkeys(image_urls)),
    }


def load_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def normalize_candidate_code(value: str) -> str:
    # Candidate joins only: ignore case/separators but preserve source values.
    return re.sub(r"[^A-Z0-9]", "", (value or "").upper())


def identity_match_kind(manufacturer_mpn: str, catalog_sku: str) -> str:
    mpn = (manufacturer_mpn or "").strip()
    sku = (catalog_sku or "").strip()
    if not mpn or not sku:
        return ""
    if mpn == sku:
        return "exact_text"
    if mpn.casefold() == sku.casefold():
        return "case_only_difference"
    if normalize_candidate_code(mpn) == normalize_candidate_code(sku):
        return "separator_normalized_candidate"
    return ""


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    landing = get(session, LANDING_URL)
    landing_soup = BeautifulSoup(landing.text, "html.parser")
    category_links = {}
    for anchor in landing_soup.select("a[href]"):
        raw_href = html.unescape(anchor["href"])
        if not raw_href.startswith("/parts/tapetech-taping-tools-parts/"):
            continue
        if "/" in raw_href.removeprefix("/parts/tapetech-taping-tools-parts/").strip("/"):
            continue
        href = urljoin(landing.url, raw_href)
        path = urlparse(href).path
        label = " ".join(anchor.get_text(" ", strip=True).split())
        if path.startswith("/parts/tapetech-taping-tools-parts/") and label:
            category_links.setdefault(path, {"category": label, "url": href})

    # The master list's in-page navigation exposes linked subcategories that
    # are not always repeated by the top-level page (for example MudDog Banjo).
    master_candidates = [v["url"] for v in category_links.values()
                         if "master-list" in v["url"].lower()]
    if master_candidates:
        master_page = get(session, master_candidates[0])
        master_soup = BeautifulSoup(master_page.text, "html.parser")
        for anchor in master_soup.select("a[href]"):
            raw_href = html.unescape(anchor["href"])
            if not raw_href.startswith("/parts/tapetech-taping-tools-parts/"):
                continue
            if "/" in raw_href.removeprefix("/parts/tapetech-taping-tools-parts/").strip("/"):
                continue
            href = urljoin(master_page.url, raw_href)
            path = urlparse(href).path
            label = " ".join(anchor.get_text(" ", strip=True).split())
            if path.startswith("/parts/tapetech-taping-tools-parts/") and label:
                category_links.setdefault(path, {"category": label, "url": href})

    inventory_by_mpn: dict[str, dict] = {}
    membership = defaultdict(set)
    style_labels_by_mpn = defaultdict(set)
    allwall_listings = []
    category_results = []
    for category_url in sorted(category_links):
        link = category_links[category_url]
        api_url, resolved_url, pdf_link_count, schematic_mentions = api_url_from_category(session, link["url"])
        total, items, facets = fetch_all_items(session, api_url)
        tt_items = [clean_item(item) for item in items
                    if (item.get("manufacturer") or "").strip().casefold() == "tapetech"]
        for item in tt_items:
            mpn = item["manufacturer_part_number"].strip()
            key = normalize_candidate_code(mpn)
            allwall_listings.append({**item, "allwall_category": link["category"], "allwall_category_url": resolved_url})
            if key:
                inventory_by_mpn.setdefault(key, item)
                membership[key].add(link["category"])
        # All-Wall exposes product Style as custitem42 facets. Query styles
        # explicitly labelled as kits so bundle classification follows the
        # retailer's item taxonomy, not mere category membership.
        style_facet = next((facet for facet in facets if facet.get("id") == "custitem42"), {})
        kit_styles = [value for value in style_facet.get("values", [])
                      if "kit" in value.get("label", "").casefold()]
        for style in kit_styles:
            style_url = style.get("url", "")
            style_label = style.get("label", "").strip()
            if not style_url or not style_label:
                continue
            style_query = set_query(api_url, custitem42=style_url, limit=PAGE_LIMIT, offset=0)
            _, styled_items, _ = fetch_all_items(session, style_query)
            for styled_item in styled_items:
                if (styled_item.get("manufacturer") or "").strip().casefold() != "tapetech":
                    continue
                styled_mpn = str(styled_item.get("mpn", "")).strip()
                styled_key = normalize_candidate_code(styled_mpn)
                if styled_key:
                    style_labels_by_mpn[styled_key].add(style_label)
            time.sleep(DELAY_SECONDS)
        category_results.append({
            "category": link["category"],
            "category_url": resolved_url,
            "listed_products_total": total,
            "tapetech_products": len(tt_items),
            "pdf_link_count": pdf_link_count,
            "schematic_text_mentions": schematic_mentions,
        })
        time.sleep(DELAY_SECONDS)

    if not category_results:
        raise RuntimeError("No All-Wall TapeTech subcategories were discovered")

    products = list(inventory_by_mpn.values())
    for item in products:
        key = normalize_candidate_code(item["manufacturer_part_number"])
        item["allwall_categories"] = " | ".join(sorted(membership[key]))
        item["allwall_style_labels"] = " | ".join(sorted(style_labels_by_mpn[key]))
        classification, reason = classify_non_individual(item, style_labels_by_mpn[key])
        item["part_type_classification"] = classification
        item["non_individual_reason"] = reason
    for item in allwall_listings:
        key = normalize_candidate_code(item["manufacturer_part_number"])
        item["allwall_style_labels"] = " | ".join(sorted(style_labels_by_mpn[key]))
        classification, reason = classify_non_individual(item, style_labels_by_mpn[key])
        item["part_type_classification"] = classification
        item["non_individual_reason"] = reason

    official = load_csv(CATALOG)
    official_tt = [r for r in official if "tapetech" in " ".join([
        r.get("Brands", ""), r.get("Meta: _dtb_brand_label", ""),
        r.get("Meta: schema_brand", ""), r.get("Meta: _dtb_brand", "")]).casefold()]
    official_parts = [r for r in official_tt if r.get("Meta: _dtb_is_parts") == "1"
                      or r.get("Meta: _dtb_product_kind") == "part"]
    official_by_sku = {r.get("SKU", ""): r for r in official_tt if r.get("SKU")}
    part_indexes = defaultdict(list)
    for row in official_parts:
        for field in ["SKU", "Meta: _dtb_mpn", "Meta: schema_mpn", "Meta: _dtb_manufacturer_sku"]:
            key = normalize_candidate_code(row.get(field, ""))
            if key:
                part_indexes[key].append((row, field))

    master = load_csv(SCHEMATIC_MASTER)
    schematic_parts = [r for r in master if r.get("brand", "").casefold() == "tapetech"
                       and r.get("occurrence_type", "part").casefold() == "part"]
    schematic_by_number = defaultdict(list)
    for row in schematic_parts:
        # part_number is the schematic's part identifier; part_id/display_id
        # preserve the printed diagram callout. source_sku stays provenance.
        for field in ["part_number", "display_id", "part_id"]:
            key = normalize_candidate_code(row.get(field, ""))
            if key:
                schematic_by_number[key].append(row)

    catalog_review = []
    for row in official_parts:
        sku = row.get("SKU", "")
        keys = [normalize_candidate_code(row.get(field, "")) for field in
                ["SKU", "Meta: _dtb_mpn", "Meta: schema_mpn", "Meta: _dtb_manufacturer_sku"]]
        schematic_hits = []
        for key in keys:
            if key:
                schematic_hits.extend(schematic_by_number.get(key, []))
        unique_schematics = {(x.get("schematic_id", ""), x.get("part_number", "")) for x in schematic_hits}
        sku_key = normalize_candidate_code(sku)
        allwall = inventory_by_mpn.get(sku_key) if sku_key else None
        secondary_allwall = next((inventory_by_mpn[k] for k in keys if k and k in inventory_by_mpn and k != sku_key), None)
        catalog_review.append({
            "dtb_sku": sku,
            "dtb_name": row.get("Name", ""),
            "dtb_mpn": row.get("Meta: _dtb_mpn", ""),
            "dtb_manufacturer_sku": row.get("Meta: _dtb_manufacturer_sku", ""),
            "dtb_categories": row.get("Categories", ""),
            "dtb_parts_flag": row.get("Meta: _dtb_is_parts", ""),
            "dtb_product_kind": row.get("Meta: _dtb_product_kind", ""),
            "dtb_schematic_brand": row.get("Meta: _dtb_schematic_brand", ""),
            "dtb_schematic_group": row.get("Meta: _dtb_schematic_group", ""),
            "dtb_schematic_position": row.get("Meta: _dtb_schematic_position", ""),
            "dtb_schematic_url": row.get("Meta: _dtb_schematic_url", ""),
            "allwall_code_normalized_candidate": "yes" if allwall else "no candidate",
            "allwall_mpn_to_catalog_sku_match_kind": identity_match_kind(
                allwall.get("manufacturer_part_number", "") if allwall else "", sku),
            "allwall_secondary_metadata_candidate": "yes" if secondary_allwall else "no",
            "allwall_name": allwall["display_name"] if allwall else "",
            "allwall_categories": allwall["allwall_categories"] if allwall else "",
            "allwall_style_labels": allwall["allwall_style_labels"] if allwall else "",
            "allwall_part_type_classification": allwall["part_type_classification"] if allwall else "",
            "schematic_occurrence_match_count": len(unique_schematics),
            "schematic_ids": " | ".join(sorted({sid for sid, _ in unique_schematics if sid})),
            "review_status": "matched_allwall_and_schematic" if allwall and unique_schematics
                             else "allwall_only" if allwall else "schematic_only" if unique_schematics
                             else "neither_match_established",
        })

    allwall_review = []
    for item in products:
        key = normalize_candidate_code(item["manufacturer_part_number"])
        matches = part_indexes.get(key, [])
        official_sku_matches = sorted({row.get("SKU", "") for row, field in matches if field == "SKU"})
        secondary_matches = sorted({row.get("SKU", "") for row, field in matches if field != "SKU"})
        unique_skus = sorted(set(official_sku_matches + secondary_matches))
        schematic_hits = schematic_by_number.get(key, [])
        matched_rows = [row for row, _ in matches]
        allwall_review.append({
            **item,
            "dtb_normalized_code_candidate_count": len(unique_skus),
            "dtb_matched_skus": " | ".join(unique_skus),
            "official_catalog_sku_match": " | ".join(official_sku_matches),
            "official_catalog_sku_match_kind": " | ".join(sorted({identity_match_kind(item["manufacturer_part_number"], row.get("SKU", "")) for row, field in matches if field == "SKU"} - {""})),
            "secondary_metadata_candidates_only": " | ".join(secondary_matches),
            "dtb_match_fields": " | ".join(sorted({field for _, field in matches})),
            "dtb_candidate_names": " | ".join(sorted({r.get("Name", "") for r in matched_rows if r.get("Name")})),
            "dtb_candidate_categories": " | ".join(sorted({r.get("Categories", "") for r in matched_rows if r.get("Categories")})),
            "dtb_candidate_category_keys": " | ".join(sorted({r.get("Meta: _dtb_category_key", "") for r in matched_rows if r.get("Meta: _dtb_category_key")})),
            "dtb_candidate_regular_prices": " | ".join(sorted({r.get("Regular price", "") for r in matched_rows if r.get("Regular price")})),
            "dtb_candidate_sale_prices": " | ".join(sorted({r.get("Sale price", "") for r in matched_rows if r.get("Sale price")})),
            "dtb_candidate_stock_states": " | ".join(sorted({r.get("In stock?", "") for r in matched_rows})),
            "dtb_candidate_images": " | ".join(sorted({r.get("Images", "") for r in matched_rows if r.get("Images")})),
            "official_compatible_tool_skus": " | ".join(sorted({sku for row in matched_rows for sku in re.findall(r'"([^"]+)"', row.get("Meta: _dtb_compatible_tool_skus", ""))})),
            "dtb_schematic_occurrence_count": len({(r.get("schematic_id", ""), r.get("part_number", "")) for r in schematic_hits}),
        })

    # Organize every official TapeTech part under its configured tool links and
    # schematic callouts. A candidate code match is shown as such; only the
    # canonical CSV compatibility metadata is treated as configured fitment.
    tool_matrix = []
    for row in official_parts:
        sku = row.get("SKU", "")
        raw_compat = row.get("Meta: _dtb_compatible_tool_skus", "")
        try:
            compatible_skus = json.loads(raw_compat) if raw_compat else []
        except json.JSONDecodeError:
            compatible_skus = []
        identity_keys = {normalize_candidate_code(row.get(field, "")) for field in
                         ["SKU", "Meta: _dtb_mpn", "Meta: schema_mpn", "Meta: _dtb_manufacturer_sku"]}
        identity_keys.discard("")
        occurrences_by_tool = defaultdict(list)
        for key in identity_keys:
            for occurrence in schematic_by_number.get(key, []):
                occurrences_by_tool[occurrence.get("schematic_tool", "")].append(occurrence)
        if not compatible_skus:
            compatible_skus = [""]
        for tool_sku in compatible_skus:
            tool_row = official_by_sku.get(tool_sku, {})
            tool_code = (tool_row.get("Meta: model", "") or tool_row.get("Meta: product_family", "")
                         or tool_row.get("Meta: series", "") or tool_sku)
            tool_occurrences = occurrences_by_tool.get(tool_code, [])
            if tool_occurrences:
                for occurrence in tool_occurrences:
                    tool_matrix.append({
                        "dtb_part_sku": sku, "dtb_part_name": row.get("Name", ""),
                        "dtb_part_mpn": row.get("Meta: _dtb_mpn", ""),
                        "configured_compatible_tool_sku": tool_sku,
                        "configured_tool_name": tool_row.get("Name", ""),
                        "schematic_tool_code": occurrence.get("schematic_tool", ""),
                        "schematic_id": occurrence.get("schematic_id", ""),
                        "schematic_category": occurrence.get("schematic_category", ""),
                        "schematic_source_file": occurrence.get("source_file", ""),
                        "schematic_page": occurrence.get("page_number", ""),
                        "schematic_part_number": occurrence.get("part_number", ""),
                        "schematic_part_name": occurrence.get("part_name", ""),
                        "allwall_mpn_candidate": " | ".join(sorted({p["manufacturer_part_number"] for p in products if normalize_candidate_code(p["manufacturer_part_number"]) in identity_keys})),
                        "relationship_evidence": "canonical_csv_compatibility_and_schematic_occurrence",
                    })
            else:
                tool_matrix.append({
                    "dtb_part_sku": sku, "dtb_part_name": row.get("Name", ""),
                    "dtb_part_mpn": row.get("Meta: _dtb_mpn", ""),
                    "configured_compatible_tool_sku": tool_sku,
                    "configured_tool_name": tool_row.get("Name", ""),
                    "schematic_tool_code": tool_code,
                    "schematic_id": "", "schematic_category": "",
                    "schematic_source_file": "", "schematic_page": "",
                    "schematic_part_number": "", "schematic_part_name": "",
                    "allwall_mpn_candidate": " | ".join(sorted({p["manufacturer_part_number"] for p in products if normalize_candidate_code(p["manufacturer_part_number"]) in identity_keys})),
                    "relationship_evidence": "canonical_csv_compatibility_no_flattened_schematic_occurrence",
                })

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    write_csv(OUT / "allwall_tapetech_parts_inventory.csv", allwall_review, [
        "manufacturer", "manufacturer_part_number", "display_name",
        "alternate_display_name", "description", "product_url", "stock_status_at_capture",
        "online_price", "online_price_formatted", "price_level_1", "price_level_1_formatted",
        "stock_quantity_at_capture", "backorderable_at_capture", "image_urls", "allwall_categories",
        "allwall_style_labels", "part_type_classification", "non_individual_reason",
        "dtb_normalized_code_candidate_count", "official_catalog_sku_match",
        "official_catalog_sku_match_kind",
        "secondary_metadata_candidates_only", "dtb_matched_skus", "dtb_match_fields",
        "dtb_candidate_names", "dtb_candidate_categories", "dtb_candidate_category_keys",
        "dtb_candidate_regular_prices", "dtb_candidate_sale_prices", "dtb_candidate_stock_states",
        "dtb_candidate_images", "official_compatible_tool_skus", "dtb_schematic_occurrence_count",
    ])
    write_csv(OUT / "allwall_tapetech_category_listings.csv", allwall_listings, [
        "allwall_category", "allwall_category_url", "manufacturer", "manufacturer_part_number",
        "display_name", "alternate_display_name", "description", "product_url",
        "online_price", "online_price_formatted", "price_level_1", "price_level_1_formatted",
        "stock_status_at_capture", "stock_quantity_at_capture", "backorderable_at_capture", "image_urls",
        "allwall_style_labels", "part_type_classification", "non_individual_reason",
    ])
    write_csv(OUT / "tapetech_part_tool_schematic_matrix.csv", tool_matrix,
              list(tool_matrix[0]) if tool_matrix else [])
    write_csv(OUT / "dtb_tapetech_parts_review.csv", catalog_review, list(catalog_review[0]) if catalog_review else [])
    write_csv(OUT / "allwall_category_coverage.csv", category_results,
              ["category", "category_url", "listed_products_total", "tapetech_products",
               "pdf_link_count", "schematic_text_mentions"])

    pdfs = sorted(p.name for p in SCHEMATIC_PDFS.glob("*.pdf"))
    resource_path = SCHEMATIC_PDFS / "official-resource-manifest.csv"
    resources = load_csv(resource_path)
    structured_tools = {r.get("schematic_tool", "").strip().upper() for r in master
                        if r.get("brand", "").casefold() == "tapetech"}
    resource_review = []
    for resource in resources:
        tags = [tag.strip() for tag in resource.get("model_tags", "").split(",") if tag.strip()]
        structured = any(tag.upper() in structured_tools for tag in tags)
        local_filename = resource.get("local_filename", "")
        resource_review.append({
            "title": resource.get("title", ""),
            "model_tags": resource.get("model_tags", ""),
            "official_product_status": resource.get("official_product_status", ""),
            "fetch_status": resource.get("fetch_status", ""),
            "local_filename": local_filename,
            "local_pdf_exists": "yes" if local_filename and (SCHEMATIC_PDFS / local_filename).is_file() else "no",
            "page_count": resource.get("page_count", ""),
            "structured_schematic_tool_match": "yes" if structured else "no",
            "source_document_url": resource.get("source_document_url", ""),
            "status_evidence": resource.get("status_evidence", ""),
        })
    write_csv(OUT / "tapetech_official_schematic_resource_coverage.csv", resource_review,
              list(resource_review[0]) if resource_review else [])
    master_category = next((r for r in category_results if "master list" in r["category"].casefold()), {})
    master_listings = [r for r in allwall_listings if r["allwall_category"] == master_category.get("category")]
    master_unique_codes = {normalize_candidate_code(r["manufacturer_part_number"]) for r in master_listings
                           if r["manufacturer_part_number"]}
    schematic_field_counts = {
        field: sum(bool(r.get(field, "").strip()) for r in official_tt)
        for field in ["Meta: _dtb_schematic_brand", "Meta: _dtb_schematic_group",
                      "Meta: _dtb_schematic_position", "Meta: _dtb_schematic_id",
                      "Meta: _dtb_schematic_category", "Meta: _dtb_schematic_page",
                      "Meta: _dtb_schematic_variant", "Meta: _dtb_schematic_url"]
    }
    dtb_exact = sum(1 for r in allwall_review if int(r["dtb_normalized_code_candidate_count"]) > 0)
    dtb_schem = sum(1 for r in allwall_review if int(r["dtb_schematic_occurrence_count"]) > 0)
    dtb_complete = sum(1 for r in catalog_review if r["review_status"] == "matched_allwall_and_schematic")
    summary = {
        "retrieved_at_utc": now,
        "allwall_landing_url": LANDING_URL,
        "allwall_categories_discovered": len(category_results),
        "allwall_category_product_counts_are_faceted_results": True,
        "allwall_distinct_tapetech_mpn_count": len(products),
        "allwall_individual_tapetech_part_mpn_count": sum(1 for item in products if item["part_type_classification"] == "individual_part"),
        "allwall_non_individual_kit_or_pack_mpn_count": sum(1 for item in products if item["part_type_classification"] == "non_individual"),
        "allwall_tapetech_category_listing_rows": len(allwall_listings),
        "allwall_total_master_list_count_is_mixed_brand": next((r["listed_products_total"] for r in category_results if "master list" in r["category"].casefold()), None),
        "allwall_master_list_tapetech_listing_rows": master_category.get("tapetech_products"),
        "allwall_master_list_distinct_tapetech_mpn_count": len(master_unique_codes),
        "dtb_official_catalog_total_rows": len(official),
        "dtb_official_tapetech_rows": len(official_tt),
        "dtb_official_tapetech_parts_rows": len(official_parts),
        "dtb_parts_with_allwall_code_normalized_candidate": sum(1 for r in catalog_review if r["allwall_code_normalized_candidate"] == "yes"),
        "dtb_parts_with_schematic_master_occurrence_match": sum(1 for r in catalog_review if int(r["schematic_occurrence_match_count"]) > 0),
        "dtb_parts_matched_in_allwall_and_schematic": dtb_complete,
        "allwall_items_with_dtb_normalized_code_candidate": dtb_exact,
        "allwall_items_with_schematic_occurrence": dtb_schem,
        "tapetech_official_local_pdf_files": len(pdfs),
        "tapetech_official_resource_manifest_rows": len(resources),
        "tapetech_official_current_saved_resources": sum(1 for r in resources if r.get("official_product_status") == "CURRENT_LISTED_SAVED"),
        "tapetech_official_structured_schematic_tool_count": len(structured_tools - {""}),
        "current_saved_resources_with_structured_schematic_tool_match": sum(1 for r in resource_review if r["official_product_status"] == "CURRENT_LISTED_SAVED" and r["structured_schematic_tool_match"] == "yes"),
        "allwall_audited_category_pages_with_pdf_links": sum(1 for r in category_results if r["pdf_link_count"]),
        "allwall_audited_category_pages_with_schematic_text": sum(1 for r in category_results if r["schematic_text_mentions"]),
        "tapetech_official_pdf_filenames": pdfs,
        "schematic_master_tapetech_occurrence_rows": len(schematic_parts),
        "dtb_tapetech_part_schematic_field_nonblank_counts": schematic_field_counts,
        "dtb_tapetech_parts_review_states": {
            status: sum(1 for r in catalog_review if r["review_status"] == status)
            for status in ["matched_allwall_and_schematic", "allwall_only", "schematic_only", "neither_match_established"]
        },
        "notes": [
            "All-Wall retailer SKU/item IDs are intentionally disregarded and excluded. Its manufacturer part number is compared to the DTB official catalog SKU.",
            "All-Wall's master-list total is a mixed-brand count; TapeTech inventory is filtered by the API manufacturer field.",
            "The All-Wall manufacturer MPN and DTB catalog SKU are the comparison identities. Retailer SKU/item IDs are excluded. Case/separator normalization creates candidates only; source MPNs and catalog SKUs are never rewritten.",
            "All-Wall stock status is a dated retailer observation, not DTB inventory truth.",
            "A catalog-to-schematic occurrence is a coverage signal, not independent proof of compatible tool fitment.",
            "All-Wall's audited category pages were checked for direct PDF links and schematic text; these are parts listings and taxonomy coverage references, not manufacturer schematic files.",
        ],
    }
    (OUT / "audit-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
