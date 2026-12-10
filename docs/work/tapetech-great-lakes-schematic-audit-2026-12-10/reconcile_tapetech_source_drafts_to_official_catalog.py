#!/usr/bin/env python3
"""Resolve source-derived TapeTech MPNs to exact official catalog products.

Only exact TapeTech SKU/MPN matches marked as published parts are projected
into isolated review drafts. No WooCommerce/runtime records are changed.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "enhanced-tapetech-library"
CATALOG = Path("products/launch/official/dtb_official_catalog.csv")
OUTPUT = ROOT / "tapetech-source-vector-catalog-resolution.csv"

def value(row, *keys):
    for key in keys:
        item = (row.get(key) or "").strip()
        if item:
            return item
    return ""

def main():
    with CATALOG.open(encoding="utf-8-sig", newline="") as f:
        catalog = list(csv.DictReader(f))
    index = {}
    for row in catalog:
        brand = value(row, "Meta: schema_brand", "Brands").casefold()
        if brand != "tapetech":
            continue
        for field in ("SKU", "Meta: schema_mpn", "Meta: _dtb_mpn", "Meta: _dtb_manufacturer_sku"):
            identifier = (row.get(field) or "").strip().upper()
            if identifier:
                index.setdefault(identifier, []).append(row)

    records = []
    changes = 0
    for path in sorted(LIB.glob("*/dtb-config/source-pdf-derived/schematic_data.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        report_rows = []
        for part in data["parts_catalog"]:
            mpn = str(part.get("display_id") or "").strip()
            candidates = index.get(mpn.upper(), [])
            by_sku = {}
            for candidate in candidates:
                sku = value(candidate, "SKU")
                if sku:
                    by_sku.setdefault(sku.upper(), candidate)
            matches = list(by_sku.values())
            eligible = [r for r in matches if value(r, "Published") == "1" and value(r, "Meta: _dtb_is_parts") == "1"]
            if len(eligible) == 1 and len(matches) == 1:
                product = eligible[0]
                sku = value(product, "SKU")
                if part.get("sku") != sku:
                    part["sku"] = sku
                    changes += 1
                note = str(part.get("notes") or "").rstrip()
                exact_note = f" Exact official catalog match: published TapeTech parts SKU {sku}; part MPN {mpn}."
                if exact_note.strip() not in note:
                    part["notes"] = (note + exact_note).strip()
                status = "exact_published_tapetech_parts_product"
                matched_sku = sku
                name = value(product, "Name")
                published = value(product, "Published")
                is_parts = value(product, "Meta: _dtb_is_parts")
            elif len(matches) > 1:
                status, matched_sku, name, published, is_parts = "ambiguous_exact_catalog_matches", ";".join(sorted(value(r, "SKU") for r in matches)), "", "", ""
            elif len(matches) == 1:
                product = matches[0]
                status, matched_sku, name = "exact_match_not_published_parts", value(product, "SKU"), value(product, "Name")
                published, is_parts = value(product, "Published"), value(product, "Meta: _dtb_is_parts")
            else:
                status, matched_sku, name, published, is_parts = "no_exact_tapetech_catalog_match", "", "", "", ""
            report_rows.append({"model": path.parents[2].name, "part_id": part["part_id"], "source_mpn": mpn, "catalog_resolution": status, "matched_product_sku": matched_sku, "catalog_product_name": name, "catalog_published": published, "catalog_is_parts": is_parts, "leader_target_verified": False, "fitment_verified": False})
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        sidecar = path.parent / "catalog-resolution.csv"
        with sidecar.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(report_rows[0]) if report_rows else []); writer.writeheader(); writer.writerows(report_rows)
        records.extend(report_rows)

    counts = Counter(r["catalog_resolution"] for r in records)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]) if records else []); writer.writeheader(); writer.writerows(records)
    unique_by_mpn = {}
    for row in records:
        unique_by_mpn.setdefault(row["source_mpn"], row["catalog_resolution"])
    unique_counts = Counter(unique_by_mpn.values())
    summary = {"source_derived_part_rows": len(records), "unique_source_mpns": len(unique_by_mpn), "resolution_counts_by_part_occurrence": dict(counts), "resolution_counts_by_unique_mpn": dict(unique_counts), "draft_sku_fields_updated_to_exact_catalog_sku": changes, "runtime_or_production_mutations": 0, "resolution_policy": "Exact TapeTech SKU or MPN only; eligible auto-projection requires one unique published product marked as a parts item.", "report": str(OUTPUT.relative_to(ROOT))}
    (ROOT / "tapetech-source-vector-catalog-resolution-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
