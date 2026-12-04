#!/usr/bin/env python3
"""Compare the captured All-Wall TapeTech assortment with DTB's CSV and live readbacks.

All-Wall's retailer SKU/item ID is intentionally excluded. All-Wall MPN is
cross-referenced to the official DTB catalog SKU. The script is offline and
read-only; it writes review artifacts only to the dated audit package.
"""

from __future__ import annotations

import csv
import html
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/work/tapetech-allwall-audit-2026-12-03"
CATALOG = ROOT / "products/launch/official/dtb_official_catalog.csv"
SCHEMATIC_MASTER = ROOT / "products/launch/universal_parts/references/all_brands_schematic_parts_master.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def norm_code(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (value or "").upper())


def match_kind(mpn: str, sku: str) -> str:
    mpn, sku = (mpn or "").strip(), (sku or "").strip()
    if not mpn or not sku:
        return ""
    if mpn == sku:
        return "exact_text"
    if mpn.casefold() == sku.casefold():
        return "case_only_difference"
    if norm_code(mpn) == norm_code(sku):
        return "separator_normalized_candidate"
    return ""


def parse_csv_list(value: str) -> list[str]:
    return [html.unescape(x.strip()) for x in (value or "").split(",") if x.strip()]


def parse_json_list(value: str) -> list[str]:
    try:
        result = json.loads(value or "[]")
        return result if isinstance(result, list) else []
    except (json.JSONDecodeError, TypeError):
        return []


def text(value: object) -> str:
    return html.unescape(str(value or "")).strip()


def list_text(values: list[dict], key: str) -> list[str]:
    return [text(x.get(key, "")) for x in values if text(x.get(key, ""))]


def equivalent_text(a: str, b: str) -> bool:
    return " ".join(text(a).casefold().split()) == " ".join(text(b).casefold().split())


def same_list(a: list[str], b: list[str], ordered: bool = False) -> bool:
    clean_a = [text(x) for x in a]
    clean_b = [text(x) for x in b]
    return clean_a == clean_b if ordered else sorted(clean_a, key=str.casefold) == sorted(clean_b, key=str.casefold)


def money(value: object) -> Decimal | None:
    raw = str(value or "").strip().replace("$", "").replace(",", "")
    if not raw:
        return None
    try:
        return Decimal(raw).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None


def comparison(a: str, b: str) -> str:
    return "match" if equivalent_text(a, b) else "different"


def main() -> int:
    local_rows = read_csv(CATALOG)
    local_tt = [r for r in local_rows if "tapetech" in " ".join([
        r.get("Brands", ""), r.get("Meta: _dtb_brand_label", ""),
        r.get("Meta: schema_brand", ""), r.get("Meta: _dtb_brand", ""),
    ]).casefold()]
    local_parts = [r for r in local_tt if r.get("Meta: _dtb_is_parts") == "1" or r.get("Meta: _dtb_product_kind") == "part"]
    local_multi_pack_parts = [r for r in local_parts if re.search(r"\b(?:kit|pack|set)\b", r.get("Name", ""), re.IGNORECASE)]
    local_single_part_rows = [r for r in local_parts if r not in local_multi_pack_parts]
    local_by_sku = {r.get("SKU", "").strip(): r for r in local_parts if r.get("SKU", "").strip()}
    tools_by_sku = {r.get("SKU", "").strip(): r for r in local_tt if r.get("SKU", "").strip()}

    allwall_rows = read_csv(OUT / "allwall_tapetech_parts_inventory.csv")
    allwall_individual_rows = [r for r in allwall_rows if r.get("part_type_classification") == "individual_part"]
    allwall_non_individual_rows = [r for r in allwall_rows if r.get("part_type_classification") == "non_individual"]
    allwall_by_norm_mpn = {norm_code(r.get("manufacturer_part_number", "")): r for r in allwall_individual_rows
                           if norm_code(r.get("manufacturer_part_number", ""))}
    live_payload = json.loads((OUT / "production-woocommerce-products.json").read_text(encoding="utf-8"))
    live_tax_payload = json.loads((OUT / "production-woocommerce-taxonomies.json").read_text(encoding="utf-8"))
    media_payload = json.loads((OUT / "production-woocommerce-media.json").read_text(encoding="utf-8"))
    live_base = {r.get("sku", "").strip(): r for r in live_payload.get("products", []) if r.get("sku", "").strip()}
    live_tax = {r.get("sku", "").strip(): r for r in live_tax_payload.get("products", []) if r.get("sku", "").strip()}
    live_media = {r.get("sku", "").strip(): r for r in media_payload.get("products", []) if r.get("sku", "").strip()}
    schematic_master = read_csv(SCHEMATIC_MASTER)
    schematic_parts = [r for r in schematic_master if r.get("brand", "").casefold() == "tapetech"
                       and r.get("occurrence_type", "part").casefold() == "part"]

    allwall_crosswalk = []
    match_counts = Counter()
    field_counts = defaultdict(Counter)
    for aw in allwall_rows:
        mpn = aw.get("manufacturer_part_number", "").strip()
        normalized = norm_code(mpn)
        local = local_by_sku.get(mpn)
        kind = "exact_text" if local else ""
        if not local:
            local = next((r for r in local_parts if norm_code(r.get("SKU", "")) == normalized), None)
            kind = match_kind(mpn, local.get("SKU", "")) if local else ""
        if local:
            match_counts[kind or "unclassified"] += 1
            sku = local.get("SKU", "").strip()
            live = live_base.get(sku, {})
            tax = live_tax.get(sku, {})
            media = live_media.get(sku, {})
            local_categories = parse_csv_list(local.get("Categories", ""))
            live_categories = list_text(live.get("categories", []), "name")
            local_tags = parse_csv_list(local.get("Tags", ""))
            live_tags = list_text(tax.get("tags", []), "name")
            local_brands = parse_csv_list(local.get("Brands", ""))
            live_brands = list_text(tax.get("brands", []), "name")
            local_images = parse_csv_list(local.get("Images", ""))
            live_images = [text(x.get("src", "")) for x in media.get("images", []) if x.get("src")]
            compatible_skus = parse_json_list(local.get("Meta: _dtb_compatible_tool_skus", ""))
            compatible_tool_names = [f"{tool_sku}: {tools_by_sku.get(tool_sku, {}).get('Name', '')}".rstrip()
                                     for tool_sku in compatible_skus]
            schematic_identity_keys = {norm_code(local.get(field, "")) for field in
                                       ["SKU", "Meta: _dtb_mpn", "Meta: schema_mpn"]} - {""}
            part_schematic_hits = [x for x in schematic_parts if norm_code(x.get("part_number", "")) in schematic_identity_keys]
            aw_price = money(aw.get("online_price", ""))
            local_regular = money(local.get("Regular price", ""))
            local_sale = money(local.get("Sale price", ""))
            live_price = money(live.get("price", ""))
            price_delta = str((aw_price - local_regular).quantize(Decimal("0.01"))) if aw_price is not None and local_regular is not None else ""
            status = "live_product_found" if live else "no_exact_live_sku"
            for field, state in {
                "name": comparison(local.get("Name", ""), live.get("name", "")) if live else "no_live_record",
                "categories": "match" if same_list(local_categories, list_text(live.get("categories", []), "name")) else "different" if live else "no_live_record",
                "tags": "match" if same_list(local_tags, live_tags) else "different" if live else "no_live_record",
                "brands": "match" if same_list(local_brands, live_brands) else "different" if live else "no_live_record",
                "regular_price": "match" if money(local.get("Regular price", "")) == money(live.get("regular_price", "")) else "different" if live else "no_live_record",
                "sale_price": "match" if money(local.get("Sale price", "")) == money(live.get("sale_price", "")) else "different" if live else "no_live_record",
                "stock_status": "match" if ((local.get("In stock?", "") == "1") == (live.get("stock_status") == "instock")) else "different" if live else "no_live_record",
                "stock_quantity": "match" if str(local.get("Stock", "")).strip() == str(live.get("stock_quantity", "")).strip() else "different" if live else "no_live_record",
                "images": "match" if same_list(local_images, live_images, ordered=True) else "different" if live else "no_live_record",
            }.items():
                field_counts[field][state] += 1
        else:
            local, sku, live, tax, media = {}, "", {}, {}, {}
            local_categories = live_categories = local_tags = live_tags = local_brands = live_brands = local_images = live_images = []
            compatible_skus = compatible_tool_names = []
            part_schematic_hits = []
            aw_price = local_regular = None
            price_delta = ""
            kind = "no_official_catalog_sku_match"
            status = "not_in_official_catalog_by_mpn_to_sku"
            match_counts[kind] += 1
        comp = {
            "allwall_manufacturer_mpn": mpn,
            "allwall_display_name": aw.get("display_name", ""),
            "allwall_alternate_name": aw.get("alternate_display_name", ""),
            "allwall_description": aw.get("description", ""),
            "allwall_categories": aw.get("allwall_categories", ""),
            "allwall_style_labels": aw.get("allwall_style_labels", ""),
            "allwall_part_type_classification": aw.get("part_type_classification", ""),
            "allwall_non_individual_reason": aw.get("non_individual_reason", ""),
            "allwall_online_price": aw.get("online_price", ""),
            "allwall_online_price_formatted": aw.get("online_price_formatted", ""),
            "allwall_stock_status_at_capture": aw.get("stock_status_at_capture", ""),
            "allwall_stock_quantity_at_capture": aw.get("stock_quantity_at_capture", ""),
            "allwall_image_urls": aw.get("image_urls", ""),
            "official_catalog_sku": sku,
            "mpn_to_catalog_sku_match_kind": kind,
            "catalog_presence_status": status,
            "official_mpn": local.get("Meta: _dtb_mpn", ""),
            "local_name": local.get("Name", ""),
            "local_type": local.get("Type", ""),
            "local_offer_classification": "multi_pack_or_kit_offer" if local and local in local_multi_pack_parts else "individual_part_offer" if local else "",
            "local_categories": " | ".join(local_categories),
            "live_categories": " | ".join(live_categories),
            "local_tags": " | ".join(local_tags),
            "live_tags": " | ".join(live_tags),
            "local_brands": " | ".join(local_brands),
            "live_brands": " | ".join(live_brands),
            "local_regular_price": local.get("Regular price", ""),
            "live_regular_price": live.get("regular_price", ""),
            "local_sale_price": local.get("Sale price", ""),
            "live_sale_price": live.get("sale_price", ""),
            "allwall_minus_local_regular_price": price_delta,
            "allwall_minus_local_sale_price": str((aw_price - local_sale).quantize(Decimal("0.01"))) if aw_price is not None and local_sale is not None else "",
            "allwall_minus_live_current_price": str((aw_price - live_price).quantize(Decimal("0.01"))) if aw_price is not None and live_price is not None else "",
            "local_stock_status": "in_stock" if local.get("In stock?") == "1" else "out_of_stock" if local else "",
            "live_stock_status": live.get("stock_status", ""),
            "local_stock_quantity": local.get("Stock", ""),
            "live_stock_quantity": live.get("stock_quantity", ""),
            "local_images": " | ".join(local_images),
            "live_images": " | ".join(live_images),
            "configured_compatible_tool_skus": " | ".join(compatible_skus),
            "configured_compatible_tool_names": " | ".join(compatible_tool_names),
            "flattened_schematic_tools": " | ".join(sorted({x.get("schematic_tool", "") for x in part_schematic_hits if x.get("schematic_tool")})),
            "flattened_schematic_ids": " | ".join(sorted({x.get("schematic_id", "") for x in part_schematic_hits if x.get("schematic_id")})),
            "flattened_schematic_pages": " | ".join(sorted({x.get("page_number", "") for x in part_schematic_hits if x.get("page_number")})),
            "live_name_comparison": comparison(local.get("Name", ""), live.get("name", "")) if live else "no_live_record",
            "live_categories_comparison": "match" if same_list(local_categories, live_categories) else "different" if live else "no_live_record",
            "live_tags_comparison": "match" if same_list(local_tags, live_tags) else "different" if live else "no_live_record",
            "live_brands_comparison": "match" if same_list(local_brands, live_brands) else "different" if live else "no_live_record",
            "live_regular_price_comparison": "match" if money(local.get("Regular price", "")) == money(live.get("regular_price", "")) else "different" if live else "no_live_record",
            "live_sale_price_comparison": "match" if money(local.get("Sale price", "")) == money(live.get("sale_price", "")) else "different" if live else "no_live_record",
            "live_stock_status_comparison": "match" if ((local.get("In stock?", "") == "1") == (live.get("stock_status") == "instock")) else "different" if live else "no_live_record",
            "live_stock_quantity_comparison": "match" if str(local.get("Stock", "")).strip() == str(live.get("stock_quantity", "")).strip() else "different" if live else "no_live_record",
            "live_images_comparison": "match" if same_list(local_images, live_images, ordered=True) else "different" if live else "no_live_record",
            "allwall_product_url": aw.get("product_url", ""),
            "allwall_name_vs_local_name": "match" if equivalent_text(aw.get("display_name", ""), local.get("Name", "")) else "different" if local else "no_official_catalog_sku_match",
            "allwall_price_vs_local_regular_price": "match" if aw_price is not None and local_regular is not None and aw_price == local_regular else "different" if aw_price is not None and local_regular is not None else "missing_price",
            "allwall_price_vs_local_sale_price": "match" if aw_price is not None and local_sale is not None and aw_price == local_sale else "different" if aw_price is not None and local_sale is not None else "missing_price",
            "allwall_price_vs_live_current_price": "match" if aw_price is not None and live_price is not None and aw_price == live_price else "different" if aw_price is not None and live_price is not None else "missing_price",
        }
        allwall_crosswalk.append(comp)

    # Reverse view: every official catalog part appears once, including parts
    # absent from All-Wall's catalog. This is the complete SKU review surface.
    official_comparison = []
    for local in local_parts:
        sku = local.get("SKU", "").strip()
        aw = allwall_by_norm_mpn.get(norm_code(sku), {})
        live = live_base.get(sku, {})
        tax = live_tax.get(sku, {})
        media = live_media.get(sku, {})
        live_categories = list_text(live.get("categories", []), "name")
        live_tags = list_text(tax.get("tags", []), "name")
        live_brands = list_text(tax.get("brands", []), "name")
        local_categories = parse_csv_list(local.get("Categories", ""))
        local_tags = parse_csv_list(local.get("Tags", ""))
        local_brands = parse_csv_list(local.get("Brands", ""))
        local_images = parse_csv_list(local.get("Images", ""))
        live_images = [text(x.get("src", "")) for x in media.get("images", []) if x.get("src")]
        local_image_names = [x.rsplit("/", 1)[-1].casefold() for x in local_images]
        live_image_names = [x.rsplit("/", 1)[-1].casefold() for x in live_images]
        compat_skus = parse_json_list(local.get("Meta: _dtb_compatible_tool_skus", ""))
        compat_tools = [f"{tool_sku}: {tools_by_sku.get(tool_sku, {}).get('Name', '')}".rstrip() for tool_sku in compat_skus]
        schematic_keys = {norm_code(sku), norm_code(local.get("Meta: _dtb_mpn", "")), norm_code(local.get("Meta: schema_mpn", ""))} - {""}
        schem_hits = [x for x in schematic_parts if norm_code(x.get("part_number", "")) in schematic_keys]
        allwall_mpn = aw.get("manufacturer_part_number", "")
        official_comparison.append({
            "official_catalog_sku": sku,
            "official_mpn": local.get("Meta: _dtb_mpn", ""),
            "local_name": local.get("Name", ""),
            "local_categories": " | ".join(local_categories),
            "local_tags": " | ".join(local_tags),
            "local_brands": " | ".join(local_brands),
            "local_regular_price": local.get("Regular price", ""),
            "local_sale_price": local.get("Sale price", ""),
            "local_stock_status": "in_stock" if local.get("In stock?") == "1" else "out_of_stock",
            "local_stock_quantity": local.get("Stock", ""),
            "local_images": " | ".join(local_images),
            "allwall_mpn": allwall_mpn,
            "allwall_mpn_to_sku_match_kind": match_kind(allwall_mpn, sku) if allwall_mpn else "",
            "allwall_name": aw.get("display_name", ""),
            "allwall_categories": aw.get("allwall_categories", ""),
            "allwall_online_price": aw.get("online_price", ""),
            "allwall_stock_status_at_capture": aw.get("stock_status_at_capture", ""),
            "allwall_stock_quantity_at_capture": aw.get("stock_quantity_at_capture", ""),
            "allwall_image_urls": aw.get("image_urls", ""),
            "allwall_catalog_presence": "matched_by_mpn_to_sku" if aw else "not_listed_by_mpn",
            "live_record_presence": "matched_exact_sku" if live else "missing_exact_live_sku",
            "live_name": live.get("name", ""),
            "live_categories": " | ".join(live_categories),
            "live_tags": " | ".join(live_tags),
            "live_brands": " | ".join(live_brands),
            "live_regular_price": live.get("regular_price", ""),
            "live_sale_price": live.get("sale_price", ""),
            "live_stock_status": live.get("stock_status", ""),
            "live_stock_quantity": live.get("stock_quantity", ""),
            "live_images": " | ".join(live_images),
            "configured_compatible_tool_skus": " | ".join(compat_skus),
            "configured_compatible_tool_names": " | ".join(compat_tools),
            "flattened_schematic_occurrence_count": len(schem_hits),
            "flattened_schematic_tools": " | ".join(sorted({x.get("schematic_tool", "") for x in schem_hits if x.get("schematic_tool")})),
            "flattened_schematic_ids": " | ".join(sorted({x.get("schematic_id", "") for x in schem_hits if x.get("schematic_id")})),
            "flattened_schematic_pages": " | ".join(sorted({x.get("page_number", "") for x in schem_hits if x.get("page_number")})),
            "live_name_comparison": comparison(local.get("Name", ""), live.get("name", "")) if live else "no_live_record",
            "live_categories_comparison": "match" if same_list(local_categories, live_categories) else "different" if live else "no_live_record",
            "live_tags_comparison": "match" if same_list(local_tags, live_tags) else "different" if live else "no_live_record",
            "live_brands_comparison": "match" if same_list(local_brands, live_brands) else "different" if live else "no_live_record",
            "live_regular_price_comparison": "match" if money(local.get("Regular price", "")) == money(live.get("regular_price", "")) else "different" if live else "no_live_record",
            "live_sale_price_comparison": "match" if money(local.get("Sale price", "")) == money(live.get("sale_price", "")) else "different" if live else "no_live_record",
            "live_stock_status_comparison": "match" if ((local.get("In stock?", "") == "1") == (live.get("stock_status") == "instock")) else "different" if live else "no_live_record",
            "live_stock_quantity_comparison": "match" if str(local.get("Stock", "")).strip() == str(live.get("stock_quantity", "")).strip() else "different" if live else "no_live_record",
            "live_images_comparison": "match" if same_list(local_images, live_images, ordered=True) else "different" if live else "no_live_record",
            "live_images_filename_comparison": "match" if local_image_names == live_image_names else "different" if live else "no_live_record",
        })

    individual_crosswalk = [r for r in allwall_crosswalk if r.get("allwall_part_type_classification") == "individual_part"]
    excluded_crosswalk = [r for r in allwall_crosswalk if r.get("allwall_part_type_classification") == "non_individual"]
    write_csv(OUT / "allwall_all_products_crosswalk.csv", allwall_crosswalk,
              list(allwall_crosswalk[0]) if allwall_crosswalk else [])
    write_csv(OUT / "allwall_official_catalog_part_crosswalk.csv", individual_crosswalk,
              list(individual_crosswalk[0]) if individual_crosswalk else [])
    write_csv(OUT / "allwall_non_individual_products.csv", excluded_crosswalk,
              list(excluded_crosswalk[0]) if excluded_crosswalk else [])
    missing_from_dtb = [r for r in individual_crosswalk if r["catalog_presence_status"] == "not_in_official_catalog_by_mpn_to_sku"]
    normalized_candidates = [r for r in individual_crosswalk if r["mpn_to_catalog_sku_match_kind"] == "separator_normalized_candidate"]
    single_part_skus = {r.get("SKU", "").strip() for r in local_single_part_rows}
    exact_single_part_matches = [r for r in individual_crosswalk if r.get("official_catalog_sku") in single_part_skus and r.get("mpn_to_catalog_sku_match_kind") == "exact_text"]
    normalized_single_part_matches = [r for r in individual_crosswalk if r.get("official_catalog_sku") in single_part_skus and r.get("mpn_to_catalog_sku_match_kind") == "separator_normalized_candidate"]
    pack_only_mpn_matches = [r for r in individual_crosswalk if r.get("official_catalog_sku") and r.get("official_catalog_sku") not in single_part_skus]
    no_single_part_offer = [r for r in individual_crosswalk if r not in exact_single_part_matches and r not in normalized_single_part_matches]
    write_csv(OUT / "allwall_mpns_missing_from_official_catalog.csv", missing_from_dtb,
              list(missing_from_dtb[0]) if missing_from_dtb else list(individual_crosswalk[0]))
    write_csv(OUT / "allwall_individual_parts_missing_single_part_offer.csv", no_single_part_offer,
              list(no_single_part_offer[0]) if no_single_part_offer else list(individual_crosswalk[0]))
    write_csv(OUT / "official_catalog_multi_pack_part_rows.csv", local_multi_pack_parts,
              list(local_multi_pack_parts[0]) if local_multi_pack_parts else list(local_parts[0]))
    write_csv(OUT / "allwall_mpn_normalized_identity_candidates.csv", normalized_candidates,
              list(normalized_candidates[0]) if normalized_candidates else list(individual_crosswalk[0]))
    parts_missing_from_allwall = [r for r in official_comparison if r["allwall_catalog_presence"] == "not_listed_by_mpn"]
    write_csv(OUT / "official_parts_missing_from_allwall_reference.csv", parts_missing_from_allwall,
              list(parts_missing_from_allwall[0]) if parts_missing_from_allwall else list(official_comparison[0]))
    write_csv(OUT / "official_catalog_parts_full_comparison.csv", official_comparison,
              list(official_comparison[0]) if official_comparison else [])
    comparison_fields = [
        "live_name_comparison", "live_categories_comparison", "live_tags_comparison", "live_brands_comparison",
        "live_regular_price_comparison", "live_sale_price_comparison", "live_stock_status_comparison",
        "live_stock_quantity_comparison", "live_images_comparison", "live_images_filename_comparison",
    ]
    differences = [r for r in official_comparison if any(r.get(field) not in ("match", "no_live_record") for field in comparison_fields)]
    write_csv(OUT / "official_catalog_parts_live_differences.csv", differences,
              list(differences[0]) if differences else list(official_comparison[0]))

    # Explicit taxonomy crosswalk: retailer family categories remain distinct
    # from DTB commerce category/tag/brand taxonomies, but their part coverage
    # and resulting DTB tool organization are visible side by side.
    category_to_parts = defaultdict(set)
    for item in allwall_individual_rows:
        for category in (x.strip() for x in item.get("allwall_categories", "").split(" | ")):
            if category:
                category_to_parts[category].add(norm_code(item.get("manufacturer_part_number", "")))
    taxonomy_review = []
    for category, part_keys in sorted(category_to_parts.items(), key=lambda x: x[0].casefold()):
        mapped = [local_by_sku.get(next((r.get("SKU", "") for r in local_parts if norm_code(r.get("SKU", "")) == key), ""))
                  for key in part_keys]
        mapped = [r for r in mapped if r]
        taxonomy_review.append({
            "allwall_category": category,
            "allwall_distinct_mpn_count": len(part_keys),
            "official_catalog_sku_matches": len(mapped),
            "unmatched_allwall_mpn_count": len(part_keys) - len(mapped),
            "dtb_commerce_categories": " | ".join(sorted({c for r in mapped for c in parse_csv_list(r.get("Categories", ""))})),
            "dtb_category_keys": " | ".join(sorted({r.get("Meta: _dtb_category_key", "") for r in mapped if r.get("Meta: _dtb_category_key")})),
            "dtb_display_category_keys": " | ".join(sorted({r.get("Meta: _dtb_display_category_key", "") for r in mapped if r.get("Meta: _dtb_display_category_key")})),
            "dtb_compatible_tool_skus": " | ".join(sorted({sku for r in mapped for sku in parse_json_list(r.get("Meta: _dtb_compatible_tool_skus", ""))})),
            "taxonomy_relationship": "retailer_family_category_to_DTB_parts_and_configured_tool_links",
        })
    write_csv(OUT / "allwall_to_dtb_taxonomy_crosswalk.csv", taxonomy_review,
              list(taxonomy_review[0]) if taxonomy_review else [])

    # Organize the full All-Wall MPN union, not only DTB rows already in the
    # catalog. Official schematic callouts and configured DTB tool links fill
    # tool fields; retailer category placement alone never establishes fitment.
    allwall_tool_matrix = []
    allwall_schematic_mapped = set()
    allwall_schematic_exact_mapped = set()
    allwall_schematic_candidate_mapped = set()
    allwall_schematic_with_catalog_sku = set()
    allwall_schematic_without_catalog_sku = set()
    allwall_configured_tool_mapped = set()
    for aw in allwall_individual_rows:
        mpn = aw.get("manufacturer_part_number", "").strip()
        key = norm_code(mpn)
        local = local_by_sku.get(mpn) or next((r for r in local_parts if norm_code(r.get("SKU", "")) == key), {})
        sku = local.get("SKU", "")
        compat_skus = parse_json_list(local.get("Meta: _dtb_compatible_tool_skus", ""))
        compatible_tool_names = [f"{tool_sku}: {tools_by_sku.get(tool_sku, {}).get('Name', '')}".rstrip()
                                 for tool_sku in compat_skus]
        callout_hits = [x for x in schematic_parts if norm_code(x.get("part_number", "")) == key]
        if callout_hits:
            allwall_schematic_mapped.add(key)
            (allwall_schematic_with_catalog_sku if sku else allwall_schematic_without_catalog_sku).add(key)
            for occurrence in callout_hits:
                callout_match_kind = match_kind(mpn, occurrence.get("part_number", ""))
                if callout_match_kind == "exact_text":
                    allwall_schematic_exact_mapped.add(key)
                else:
                    allwall_schematic_candidate_mapped.add(key)
                allwall_tool_matrix.append({
                    "allwall_manufacturer_mpn": mpn,
                    "allwall_display_name": aw.get("display_name", ""),
                    "allwall_categories": aw.get("allwall_categories", ""),
                    "official_catalog_sku": sku,
                    "mpn_to_catalog_sku_match_kind": match_kind(mpn, sku) if sku else "",
                    "configured_compatible_tool_skus": " | ".join(compat_skus),
                    "configured_compatible_tool_names": " | ".join(compatible_tool_names),
                    "official_schematic_tool_code": occurrence.get("schematic_tool", ""),
                    "schematic_category": occurrence.get("schematic_category", ""),
                    "schematic_id": occurrence.get("schematic_id", ""),
                    "source_file": occurrence.get("source_file", ""),
                    "page": occurrence.get("page_number", ""),
                    "schematic_callout_part_number": occurrence.get("part_number", ""),
                    "schematic_callout_part_name": occurrence.get("part_name", ""),
                    "schematic_callout_match_kind": callout_match_kind,
                    "mapping_status": "exact_mpn_to_official_schematic_callout" if callout_match_kind == "exact_text" else "normalized_candidate_to_official_schematic_callout",
                })
        elif compat_skus:
            allwall_configured_tool_mapped.add(key)
            for tool_sku, tool_name in zip(compat_skus, compatible_tool_names):
                allwall_tool_matrix.append({
                    "allwall_manufacturer_mpn": mpn,
                    "allwall_display_name": aw.get("display_name", ""),
                    "allwall_categories": aw.get("allwall_categories", ""),
                    "official_catalog_sku": sku,
                    "mpn_to_catalog_sku_match_kind": match_kind(mpn, sku) if sku else "",
                    "configured_compatible_tool_skus": tool_sku,
                    "configured_compatible_tool_names": tool_name,
                    "official_schematic_tool_code": "", "schematic_category": "", "schematic_id": "",
                    "source_file": "", "page": "", "schematic_callout_part_number": "",
                    "schematic_callout_part_name": "",
                    "schematic_callout_match_kind": "",
                    "mapping_status": "official_catalog_compatible_tool_only_no_part_callout_match",
                })
        else:
            allwall_tool_matrix.append({
                "allwall_manufacturer_mpn": mpn,
                "allwall_display_name": aw.get("display_name", ""),
                "allwall_categories": aw.get("allwall_categories", ""),
                "official_catalog_sku": sku,
                "mpn_to_catalog_sku_match_kind": match_kind(mpn, sku) if sku else "",
                "configured_compatible_tool_skus": "", "configured_compatible_tool_names": "",
                "official_schematic_tool_code": "", "schematic_category": "", "schematic_id": "",
                "source_file": "", "page": "", "schematic_callout_part_number": "",
                "schematic_callout_part_name": "",
                "schematic_callout_match_kind": "",
                "mapping_status": "no_official_schematic_or_catalog_tool_mapping",
            })
    allwall_tool_matrix.sort(key=lambda r: (r.get("official_schematic_tool_code", "").casefold(),
                                            r.get("configured_compatible_tool_skus", "").casefold(),
                                            r.get("allwall_manufacturer_mpn", "").casefold(),
                                            r.get("schematic_id", "").casefold(),
                                            r.get("page", "")))
    write_csv(OUT / "allwall_parts_by_schematic_tool.csv", allwall_tool_matrix,
              list(allwall_tool_matrix[0]) if allwall_tool_matrix else [])

    # Make the organization view explicit at the configured tool level. The
    # canonical CSV compatibility links remain authoritative; schematic rows
    # are separately evidenced by exact/candidate part-number callouts.
    part_by_sku = {r.get("SKU", "").strip(): r for r in local_parts}
    tool_schematic_codes = {x.get("schematic_tool", "").strip().upper() for x in schematic_parts}
    matrix = []
    for local in local_parts:
        sku = local.get("SKU", "").strip()
        aw = allwall_by_norm_mpn.get(norm_code(sku), {})
        compat_skus = parse_json_list(local.get("Meta: _dtb_compatible_tool_skus", ""))
        identity_keys = {norm_code(sku), norm_code(local.get("Meta: _dtb_mpn", "")), norm_code(local.get("Meta: schema_mpn", ""))} - {""}
        hits = [x for x in schematic_parts if norm_code(x.get("part_number", "")) in identity_keys]
        tool_codes_for_part = sorted({x.get("schematic_tool", "") for x in hits if x.get("schematic_tool")})
        if not compat_skus:
            matrix.append({"official_catalog_sku": sku, "official_mpn": local.get("Meta: _dtb_mpn", ""),
                           "part_name": local.get("Name", ""), "allwall_mpn": aw.get("manufacturer_part_number", ""),
                           "allwall_categories": aw.get("allwall_categories", ""), "configured_tool_sku": "",
                           "configured_tool_name": "", "schematic_tool_code": "", "schematic_id": "",
                           "schematic_category": "", "source_file": "", "page": "", "callout_part_number": "",
                           "callout_part_name": "", "tool_relationship_evidence": "no_configured_compatible_tool_sku",
                           "schematic_relationship_evidence": "flattened_schematic_occurrence_without_catalog_compatibility" if tool_codes_for_part else "no_compatible_tool_or_schematic_occurrence_found"})
            continue
        for tool_sku in compat_skus:
            tool = tools_by_sku.get(tool_sku, {})
            tool_fields = [tool_sku, tool.get("Meta: model", ""), tool.get("Meta: product_family", ""), tool.get("Meta: series", "")]
            matched_tool_codes = {x.upper() for x in tool_fields if x and x.upper() in tool_schematic_codes}
            if not matched_tool_codes:
                # Keep the configured relationship visible when its schematic
                # alias cannot yet be resolved to a flattened source file.
                matrix.append({"official_catalog_sku": sku, "official_mpn": local.get("Meta: _dtb_mpn", ""),
                               "part_name": local.get("Name", ""), "allwall_mpn": aw.get("manufacturer_part_number", ""),
                               "allwall_categories": aw.get("allwall_categories", ""), "configured_tool_sku": tool_sku,
                               "configured_tool_name": tool.get("Name", ""), "schematic_tool_code": "", "schematic_id": "",
                               "schematic_category": "", "source_file": "", "page": "", "callout_part_number": "",
                               "callout_part_name": "", "tool_relationship_evidence": "official_catalog_compatible_tool_sku",
                               "schematic_relationship_evidence": "no_tool_code_match_in_flattened_schematic_source"})
                continue
            for code in sorted(matched_tool_codes):
                code_hits = [x for x in hits if x.get("schematic_tool", "").upper() == code]
                if code_hits:
                    for occurrence in code_hits:
                        matrix.append({"official_catalog_sku": sku, "official_mpn": local.get("Meta: _dtb_mpn", ""),
                                       "part_name": local.get("Name", ""), "allwall_mpn": aw.get("manufacturer_part_number", ""),
                                       "allwall_categories": aw.get("allwall_categories", ""), "configured_tool_sku": tool_sku,
                                       "configured_tool_name": tool.get("Name", ""), "schematic_tool_code": code,
                                       "schematic_id": occurrence.get("schematic_id", ""), "schematic_category": occurrence.get("schematic_category", ""),
                                       "source_file": occurrence.get("source_file", ""), "page": occurrence.get("page_number", ""),
                                       "callout_part_number": occurrence.get("part_number", ""), "callout_part_name": occurrence.get("part_name", ""),
                                       "tool_relationship_evidence": "official_catalog_compatible_tool_sku",
                                       "schematic_relationship_evidence": "normalized_official_sku_or_mpn_to_flattened_part_number"})
                else:
                    matrix.append({"official_catalog_sku": sku, "official_mpn": local.get("Meta: _dtb_mpn", ""),
                                   "part_name": local.get("Name", ""), "allwall_mpn": aw.get("manufacturer_part_number", ""),
                                   "allwall_categories": aw.get("allwall_categories", ""), "configured_tool_sku": tool_sku,
                                   "configured_tool_name": tool.get("Name", ""), "schematic_tool_code": code,
                                   "schematic_id": "", "schematic_category": "", "source_file": "", "page": "",
                                   "callout_part_number": "", "callout_part_name": "",
                                   "tool_relationship_evidence": "official_catalog_compatible_tool_sku",
                                   "schematic_relationship_evidence": "compatible_tool_schematic_has_no_normalized_part_callout_match"})
    matrix.sort(key=lambda r: (r.get("schematic_tool_code", "").casefold(),
                               r.get("configured_tool_sku", "").casefold(),
                               r.get("official_catalog_sku", "").casefold()))
    write_csv(OUT / "tapetech_part_tool_schematic_matrix.csv", matrix, list(matrix[0]) if matrix else [])

    summary = {
        "captured_on": "2026-12-04",
        "identity_rule": "All-Wall manufacturer MPN -> DTB official catalog SKU; retailer SKU/item IDs are not ingested or used",
        "allwall_total_unique_mpns_including_non_individual_products": len(allwall_rows),
        "allwall_individual_tapetech_part_mpn_count": len(allwall_individual_rows),
        "allwall_non_individual_kit_or_pack_mpn_count": len(allwall_non_individual_rows),
        "official_catalog_tapetech_parts_compared": len(local_parts),
        "official_catalog_single_part_offer_rows": len(local_single_part_rows),
        "official_catalog_kit_or_multi_pack_part_rows": len(local_multi_pack_parts),
        "allwall_individual_mpn_to_official_catalog_sku_match_counts": dict(Counter(
            r.get("mpn_to_catalog_sku_match_kind") or "no_official_catalog_sku_match" for r in individual_crosswalk)),
        "allwall_catalog_crosswalk_rows": len(individual_crosswalk),
        "allwall_all_products_crosswalk_rows": len(allwall_crosswalk),
        "allwall_mpns_missing_from_official_catalog_rows": len(missing_from_dtb),
        "allwall_individual_mpns_without_individual_offer_sku": len(no_single_part_offer),
        "allwall_individual_exact_sku_matches_to_single_part_offers": len(exact_single_part_matches),
        "allwall_individual_normalized_candidates_to_single_part_offers": len(normalized_single_part_matches),
        "allwall_individual_mpn_matches_only_to_kit_or_multipack_offers": len(pack_only_mpn_matches),
        "allwall_mpn_normalized_identity_candidate_rows": len(normalized_candidates),
        "official_parts_missing_from_allwall_reference_rows": len(parts_missing_from_allwall),
        "allwall_vs_local_name_comparison_for_matched_individual_rows": dict(Counter(r["allwall_name_vs_local_name"] for r in individual_crosswalk if r["catalog_presence_status"] == "live_product_found")),
        "allwall_vs_local_regular_price_comparison_for_matched_individual_rows": dict(Counter(r["allwall_price_vs_local_regular_price"] for r in individual_crosswalk if r["catalog_presence_status"] == "live_product_found")),
        "allwall_vs_local_sale_price_comparison_for_matched_individual_rows": dict(Counter(r["allwall_price_vs_local_sale_price"] for r in individual_crosswalk if r["catalog_presence_status"] == "live_product_found")),
        "allwall_vs_live_current_price_comparison_for_matched_individual_rows": dict(Counter(r["allwall_price_vs_live_current_price"] for r in individual_crosswalk if r["catalog_presence_status"] == "live_product_found")),
        "official_catalog_parts_full_comparison_rows": len(official_comparison),
        "official_parts_with_exact_live_sku_record": sum(1 for r in official_comparison if r["live_record_presence"] == "matched_exact_sku"),
        "local_catalog_to_live_comparison_counts_for_all_215_parts": {
            field: dict(Counter(r.get(field, "") for r in official_comparison)) for field in comparison_fields
        },
        "official_parts_with_any_audited_local_live_difference": len(differences),
        "allwall_taxonomy_crosswalk_rows": len(taxonomy_review),
        "allwall_individual_parts_by_schematic_tool_rows": len(allwall_tool_matrix),
        "allwall_mpns_with_official_schematic_callout_match": len(allwall_schematic_mapped),
        "allwall_mpns_with_exact_schematic_callout_match": len(allwall_schematic_exact_mapped),
        "allwall_mpns_with_normalized_schematic_callout_candidate": len(allwall_schematic_candidate_mapped),
        "allwall_mpns_with_schematic_callout_and_official_catalog_sku": len(allwall_schematic_with_catalog_sku),
        "allwall_mpns_with_schematic_callout_but_no_official_catalog_sku": len(allwall_schematic_without_catalog_sku),
        "allwall_mpns_with_configured_tool_only_no_schematic_callout": len(allwall_configured_tool_mapped),
        "allwall_individual_mpns_without_official_schematic_or_catalog_tool_mapping": len(allwall_individual_rows) - len(allwall_schematic_mapped | allwall_configured_tool_mapped),
        "field_comparison_counts_for_allwall_matched_individual_rows": {k: dict(v) for k, v in field_counts.items()},
        "part_tool_schematic_matrix_rows": len(matrix),
        "part_tool_schematic_matrix_rows_with_allwall_mpn": sum(bool(r.get("allwall_mpn")) for r in matrix),
        "official_parts_with_configured_compatible_tool_skus": sum(bool(parse_json_list(r.get("Meta: _dtb_compatible_tool_skus", ""))) for r in local_parts),
        "official_parts_without_configured_compatible_tool_skus": sum(not parse_json_list(r.get("Meta: _dtb_compatible_tool_skus", "")) for r in local_parts),
        "parts_with_flattened_schematic_callout_occurrences": sum(bool(r.get("flattened_schematic_occurrence_count")) for r in official_comparison),
        "schematic_callouts_are_identity_fitment_evidence": False,
        "notes": [
            "All-Wall retailer item IDs and retailer SKUs are intentionally absent from these outputs.",
            "All-Wall MPN is compared to the exact DTB catalog SKU first; case/separator-only matches remain labelled candidates.",
        "All-Wall listed prices were applied to the local official CSV at the user's direction; the dated retailer values did not update WooCommerce runtime pricing. All-Wall stock observations were not applied; Veeqo remains inventory authority.",
            "All-Wall categories remain retailer taxonomy; DTB categories, tags, and brands are reported separately and are not treated as equivalent taxonomies.",
            "Tool compatibility comes from the official DTB catalog compatible-tool SKU field. Flattened schematic callouts are reported as separate source evidence and are not independently treated as fitment proof.",
        ],
    }
    (OUT / "full-catalog-comparison-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
