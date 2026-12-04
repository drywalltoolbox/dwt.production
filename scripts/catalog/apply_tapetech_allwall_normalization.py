#!/usr/bin/env python3
"""Apply bounded TapeTech CSV changes from the audited All-Wall crosswalk.

All-Wall MPN is joined to the DTB official part SKU. Only exact identity rows
classified as individual parts are eligible. Retailer IDs, inventory, DTB
taxonomy, identifiers, and compatibility relationships are never written.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "docs/work/tapetech-allwall-audit-2026-12-03"
CATALOG = ROOT / "products/launch/official/dtb_official_catalog.csv"
MANIFEST = AUDIT / "tapetech_official_catalog_normalization_changes.csv"
SUMMARY = AUDIT / "tapetech_official_catalog_normalization_summary.json"


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        return list(reader.fieldnames or []), list(reader)


def write_csv(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers, extrasaction="ignore", lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    crosswalk_headers, crosswalk = read_csv(AUDIT / "allwall_official_catalog_part_crosswalk.csv")
    del crosswalk_headers
    catalog_headers, catalog = read_csv(CATALOG)

    part_rows = [
        row for row in catalog
        if row.get("Meta: _dtb_brand_key") == "tapetech"
        and row.get("Meta: _dtb_is_parts") == "1"
    ]
    by_sku: dict[str, list[dict[str, str]]] = {}
    for row in catalog:
        by_sku.setdefault(row.get("SKU", ""), []).append(row)

    eligible = [
        row for row in crosswalk
        if row.get("allwall_part_type_classification") == "individual_part"
        and row.get("mpn_to_catalog_sku_match_kind") == "exact_text"
        and row.get("official_catalog_sku")
    ]
    changes: list[dict[str, str]] = []
    touched: set[str] = set()
    name_updates = price_updates = 0
    sale_price_clears = quantity_updates = 0

    for reference in eligible:
        sku = reference["official_catalog_sku"]
        if sku in touched or len(by_sku.get(sku, [])) != 1:
            raise ValueError(f"Duplicate or ambiguous official SKU: {sku}")
        target = by_sku[sku][0]
        if target not in part_rows:
            raise ValueError(f"SKU is not an official TapeTech part row: {sku}")
        if target.get("Meta: _dtb_mpn") != sku:
            raise ValueError(f"Protected MPN does not exactly match SKU: {sku}")

        before = dict(target)
        name = reference.get("allwall_display_name", "").strip()
        price = reference.get("allwall_online_price", "").strip()
        if not name or not price:
            raise ValueError(f"All-Wall name/price missing for exact individual match: {sku}")

        target["Name"] = name
        target["Regular price"] = price
        target["Sale price"] = ""
        name_updates += before["Name"] != name
        price_updates += before["Regular price"] != price
        sale_price_clears += bool(before["Sale price"])

        if sku == "709007":
            target["Short description"] = "TapeTech 5/16-24 Hex Nut (MPN 709007), sold as one individual nut."
            target["Description"] = (
                '<p>The <strong>TapeTech 5/16-24 Hex Nut</strong> (MPN '
                '<strong>709007</strong>) is an individual replacement nut.</p>'
            )
            specs = json.loads(target.get("Meta: _dtb_specs_json") or "[]")
            for spec in specs:
                if spec.get("label") == "Part Name":
                    spec["value"] = "5/16-24 Hex Nut"
            target["Meta: _dtb_specs_json"] = json.dumps(specs, ensure_ascii=False, separators=(",", ":"))
            features = json.loads(target.get("Meta: _dtb_features_json") or "{}")
            features["features"] = [
                feature for feature in features.get("features", [])
                if feature.get("label") != "Quantity"
                and feature.get("label") != "Compatibility"
            ]
            features["features"].append({
                "label": "Quantity",
                "description": "Sold as one individual hex nut.",
            })
            target["Meta: _dtb_features_json"] = json.dumps(
                features, ensure_ascii=False, separators=(",", ":")
            )
            quantity_updates += 1

        touched.add(sku)
        for field in catalog_headers:
            if before.get(field, "") != target.get(field, ""):
                changes.append({
                    "sku": sku,
                    "field": field,
                    "before": before.get(field, ""),
                    "after": target.get(field, ""),
                    "source_mpn": reference["allwall_manufacturer_mpn"],
                    "source_url": reference.get("allwall_product_url", ""),
                })

    if len(eligible) != 170:
        raise ValueError(f"Expected 170 exact individual-part matches; found {len(eligible)}")
    if quantity_updates != 1:
        raise ValueError(f"Expected one verified package quantity correction; found {quantity_updates}")

    if not changes and MANIFEST.exists() and SUMMARY.exists():
        print(f"Already normalized; preserved existing change manifest: {MANIFEST}")
        print(SUMMARY.read_text(encoding="utf-8"))
        return

    write_csv(CATALOG, catalog_headers, catalog)
    write_csv(MANIFEST, ["sku", "field", "before", "after", "source_mpn", "source_url"], changes)
    summary = {
        "captured_on": datetime.now(timezone.utc).date().isoformat(),
        "source": "All-Wall TapeTech individual-part catalog; manufacturer MPN exact-joined to DTB SKU",
        "exact_individual_part_matches_processed": len(eligible),
        "name_fields_changed": int(name_updates),
        "regular_prices_changed_to_allwall_listed_price": int(price_updates),
        "sale_price_fields_cleared_to_match_single_allwall_offer_price": int(sale_price_clears),
        "package_quantity_corrections": int(quantity_updates),
        "stock_and_inventory_fields_changed": 0,
        "sku_mpn_gtin_taxonomy_and_configured_tool_relationships_changed": 0,
        "descriptive_compatibility_claims_corrected": 1,
        "retailer_sku_or_item_id_fields_used": 0,
        "ambiguous_separator_candidate_changed": 0,
        "excluded_non_individual_allwall_rows_changed": 0,
        "note": (
            "All-Wall stock observations were excluded. DTB inventory authority remains Veeqo. "
            "Only exact MPN-to-SKU individual-part rows were changed; no WooCommerce runtime write occurred."
        ),
    }
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
