"""Audit exact TapeTech model/product SKU links against the official catalog.

This is read-only with respect to catalog and application source. It writes an
evidence CSV for the in-scope Great Lakes models, comparing current official
catalog metadata and generated frontend links with the canonical target ID.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
CONFIG = BASE / "tapetech-dtb-record-integration-config.csv"
CATALOG = ROOT / "products/launch/official/dtb_official_catalog.csv"
LINKS = ROOT / "frontend/src/data/productSchematicLinks.generated.js"
OUTPUT = BASE / "tapetech-product-schematic-link-audit.csv"
LIVE_READBACK = BASE / "tapetech-production-readback-2026-12-10.json"

# Great Lakes model labels that intentionally resolve to catalog SKU aliases.
# Handle families list their canonical parent and every exact catalog variant.
MODEL_SKUS = {
    "08TT": ["CA08TT"],
    "80TT": ["TT-FLAT-BOX-HANDLE", "8034TT", "8042TT", "8054TT", "8072TT"],
    "81TT": ["TT-EASYFINISH-BOX-HANDLE", "8134TT", "8142TT", "8154TT", "8172TT"],
    "85TT": ["85T"],
    "90TT": ["90T"],
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def read_generated_links() -> dict[str, dict[str, object]]:
    source = LINKS.read_text(encoding="utf-8")
    start = source.index("{", source.index("export const PRODUCT_SCHEMATIC_LINKS"))
    parsed, _ = json.JSONDecoder().raw_decode(source[start:])
    return parsed


def main() -> None:
    config = read_csv(CONFIG)
    catalog = read_csv(CATALOG)
    generated = read_generated_links()
    live_snapshot = json.loads(LIVE_READBACK.read_text(encoding="utf-8"))
    live_ids = {row["id"] for row in live_snapshot["live_tapetech_records"]}
    rows: list[dict[str, str]] = []

    for model in config:
        label = model["great_lakes_model"]
        target_id = model["canonical_record_id"]
        candidate_skus = MODEL_SKUS.get(label, [label])
        for sku in candidate_skus:
            products = [row for row in catalog if row.get("SKU", "").strip() == sku]
            generated_link = generated.get(sku, {})
            generated_id = str(generated_link.get("schematicId", ""))

            if not products:
                rows.append({
                    "great_lakes_model": label,
                    "canonical_record_id": target_id,
                    "product_sku": sku,
                    "product_type": "",
                    "product_name": "",
                    "official_catalog_schematic_id": "",
                    "official_catalog_category": "",
                    "generated_frontend_schematic_id": generated_id,
                    "target_record_live": "yes" if target_id in live_ids else "no",
                    "generated_link_resolves_live": "yes" if generated_id in live_ids else "no",
                    "link_status": "catalog_product_missing",
                    "evidence": "Exact SKU was not found in products/launch/official/dtb_official_catalog.csv.",
                })
                continue

            for product in products:
                official_id = product.get("Meta: _dtb_schematic_id", "").strip()
                if official_id == target_id and generated_id == target_id:
                    status = "already_points_to_target"
                elif official_id and official_id != target_id:
                    status = "official_catalog_points_elsewhere"
                elif generated_id and generated_id != target_id:
                    status = "generated_link_points_elsewhere"
                elif official_id == target_id or generated_id == target_id:
                    status = "catalog_and_generated_link_disagree"
                else:
                    status = "product_exists_but_unlinked"

                rows.append({
                    "great_lakes_model": label,
                    "canonical_record_id": target_id,
                    "product_sku": sku,
                    "product_type": product.get("Type", ""),
                    "product_name": product.get("Name", ""),
                    "official_catalog_schematic_id": official_id,
                    "official_catalog_category": product.get("Meta: _dtb_schematic_category", "").strip(),
                    "generated_frontend_schematic_id": generated_id,
                    "target_record_live": "yes" if target_id in live_ids else "no",
                    "generated_link_resolves_live": "yes" if generated_id in live_ids else "no",
                    "link_status": status,
                    "evidence": "Exact SKU comparison only; no product identity or schematic relationship inferred.",
                })

    fields = list(rows[0]) if rows else []
    with OUTPUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    counts: dict[str, int] = {}
    for row in rows:
        counts[row["link_status"]] = counts.get(row["link_status"], 0) + 1
    print(json.dumps({
        "models": len(config),
        "product_link_rows": len(rows),
        "target_records_live": len({row["canonical_record_id"] for row in rows if row["target_record_live"] == "yes"}),
        "product_links_currently_resolving_to_live_records": sum(row["generated_link_resolves_live"] == "yes" for row in rows),
        "status_counts": counts,
        "output": OUTPUT.relative_to(ROOT).as_posix(),
        "catalog_mutations": 0,
        "frontend_mutations": 0,
    }, indent=2))


if __name__ == "__main__":
    main()
