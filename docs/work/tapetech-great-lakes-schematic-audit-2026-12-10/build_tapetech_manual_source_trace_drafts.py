#!/usr/bin/env python3
"""Build review-only DTB v2 drafts from manually traced manufacturer labels."""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

from jsonschema import Draft7Validator
from PIL import Image

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "enhanced-tapetech-library"
SCHEMA_PATH = Path("frontend/public/brands/schematic_data.schema.json")
CATALOG_PATH = Path("products/launch/official/dtb_official_catalog.csv")
MODEL = "40TT"
SOURCE_PDF = ROOT / "great-lakes-source-pdfs/40TT__40TT Corner Finisher.pdf"
PAGE_MANIFEST = ROOT / "great-lakes-enhanced-page-manifest.csv"
TRACE_CSV = LIB / MODEL / "dtb-config/manual-source-visual-review/source-label-traces.csv"
TARGET = LIB / MODEL / "dtb-config/manual-source-visual-review"
CROP_BOX = (600, 330, 2110, 2160)
WHITEOUT_BOXES = ((2000, 1900, 2110, 2154), (600, 2153, 2110, 2160))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def value(row: dict[str, str], *fields: str) -> str:
    return next(((row.get(field) or "").strip() for field in fields if (row.get(field) or "").strip()), "")


def main() -> None:
    import fitz

    traces = read_csv(TRACE_CSV)
    page_rows = [row for row in read_csv(PAGE_MANIFEST) if row["model"] == MODEL]
    drawing = next(row for row in page_rows if row["page_role"] == "diagram")
    legend = next(row for row in page_rows if row["page_role"] == "parts_legend")
    source_image = ROOT / drawing["output_webp"]
    source_width, source_height = map(int, (drawing["width_px"], drawing["height_px"]))
    crop_left, crop_top, crop_right, crop_bottom = CROP_BOX
    width, height = crop_right - crop_left, crop_bottom - crop_top

    # Confirm the manually traced occurrence inventory is the same one in the
    # preserved package evidence, preserving repeated labels as occurrences.
    package_rows = []
    evidence_path = LIB / MODEL / "dtb-config/callout-occurrence-evidence.csv"
    for row in read_csv(evidence_path):
        if row.get("mpn"):
            package_rows.append(row["mpn"].strip())
    if Counter(row["mpn"] for row in traces) != Counter(package_rows):
        raise ValueError("Manual source trace MPN occurrence inventory differs from preserved package evidence")

    pdf = fitz.open(SOURCE_PDF)
    legend_lines = [line.strip() for line in pdf[int(legend["source_pdf_page"]) - 1].get_text("text").splitlines() if line.strip()]
    part_rows = []
    part_by_mpn = {}
    for mpn in sorted({row["mpn"] for row in traces}):
        try:
            index = legend_lines.index(mpn)
        except ValueError as exc:
            raise ValueError(f"MPN {mpn} is not an exact standalone label on linked legend page {legend['source_pdf_page']}") from exc
        description = legend_lines[index + 1]
        try:
            quantity = int(legend_lines[index + 2])
        except (IndexError, ValueError) as exc:
            raise ValueError(f"Could not read the listed quantity for {mpn}") from exc
        part_by_mpn[mpn] = {"name": description, "quantity": quantity}

    catalog = read_csv(CATALOG_PATH)
    catalog_index: dict[str, list[dict[str, str]]] = {}
    for product in catalog:
        if value(product, "Meta: schema_brand", "Brands").casefold() != "tapetech":
            continue
        for field in ("SKU", "Meta: schema_mpn", "Meta: _dtb_mpn", "Meta: _dtb_manufacturer_sku"):
            key = (product.get(field) or "").strip().upper()
            if key:
                catalog_index.setdefault(key, []).append(product)

    parts = []
    catalog_rows = []
    for mpn, info in sorted(part_by_mpn.items()):
        by_sku = {value(row, "SKU").upper(): row for row in catalog_index.get(mpn.upper(), []) if value(row, "SKU")}
        matches = list(by_sku.values())
        eligible = [row for row in matches if value(row, "Published") == "1" and value(row, "Meta: _dtb_is_parts") == "1"]
        product = eligible[0] if len(eligible) == 1 and len(matches) == 1 else None
        resolution = "exact_published_tapetech_parts_product" if product else ("ambiguous_exact_catalog_matches" if len(matches) > 1 else ("exact_match_not_published_parts" if matches else "no_exact_tapetech_catalog_match"))
        sku = value(product, "SKU") if product else ""
        pid = f"part-{mpn}"
        note = f"Exact printed MPN and quantity transcribed from Great Lakes PDF page {legend['source_pdf_page']}."
        note += f" Exact published TapeTech parts SKU {sku}." if product else " No exact eligible published TapeTech parts product resolved; product link remains unresolved."
        # Keep the manufacturer's printed MPN as the review identity when no
        # DTB product exists; the external resolution report preserves that
        # distinction and the empty catalog link is not treated as a match.
        parts.append({"part_id": pid, "display_id": mpn, "name": info["name"], "sku": sku or mpn, "quantity": info["quantity"], "notes": note})
        catalog_rows.append({"model": MODEL, "mpn": mpn, "part_id": pid, "catalog_resolution": resolution, "matched_product_sku": sku, "catalog_product_name": value(product, "Name") if product else "", "catalog_published": value(product, "Published") if product else "", "catalog_is_parts": value(product, "Meta: _dtb_is_parts") if product else "", "fitment_verified": False})

    hotspots = []
    source_evidence = []
    for row in traces:
        x, y, w, h = (float(row[key]) for key in ("x_px", "y_px", "width_px", "height_px"))
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > source_width or y + h > source_height:
            raise ValueError(f"Out-of-bounds source label rectangle: {row}")
        ordinal = len(hotspots) + 1
        hotspot_id = f"callout-{MODEL.lower()}-source-p{row['diagram_page']}-{ordinal:03d}"
        mpn = row["mpn"]
        hotspots.append({"hotspot_id": hotspot_id, "part_ref": f"part-{mpn}", "page": int(row["diagram_page"]), "shape": {"type": "rect", "x_px": x, "y_px": y, "width_px": w, "height_px": h}, "normalized": {"x_pct": x / width * 100, "y_pct": y / height * 100, "width_pct": w / width * 100, "height_pct": h / height * 100}})
        source_evidence.append({**row, "hotspot_id": hotspot_id, "source_pdf_sha256": digest(SOURCE_PDF), "source_diagram_webp_sha256": digest(source_image), "source_legend_page": legend["source_pdf_page"], "source_coordinate_space": f"{source_width}x{source_height}", "trace_basis": "manual visual trace of the original Great Lakes drawing; label text checked against the linked parts legend", "production_approved": "False"})

    (TARGET / "assets").mkdir(parents=True, exist_ok=True)
    with Image.open(source_image) as original:
        isolated = original.convert("RGB").crop(CROP_BOX)
    from PIL import ImageDraw
    draw = ImageDraw.Draw(isolated)
    for left, top, right, bottom in WHITEOUT_BOXES:
        draw.rectangle((left - crop_left, top - crop_top, right - crop_left, bottom - crop_top), fill="white")
    asset_path = TARGET / "assets/diagram-page-01.webp"
    isolated.save(asset_path, format="WEBP", lossless=True, method=6)
    old_asset = TARGET / "assets/page-01.webp"
    if old_asset.exists():
        old_asset.unlink()
    source_image_sha256 = digest(source_image)
    isolated_sha256 = digest(asset_path)
    for hotspot in hotspots:
        hotspot["shape"]["x_px"] -= crop_left
        hotspot["shape"]["y_px"] -= crop_top
        shape = hotspot["shape"]
        hotspot["normalized"] = {"x_pct": shape["x_px"] / width * 100, "y_pct": shape["y_px"] / height * 100, "width_pct": shape["width_px"] / width * 100, "height_pct": shape["height_px"] / height * 100}
    for row in source_evidence:
        row["hotspot_x_px_in_isolated_artwork"] = float(row["x_px"]) - crop_left
        row["hotspot_y_px_in_isolated_artwork"] = float(row["y_px"]) - crop_top
        row["isolated_artwork_sha256"] = isolated_sha256
    dataset = {"schema_version": "2.0", "diagram": {"id": "tapetech-40tt", "title": "TapeTech 40TT 2-inch Corner Finisher", "description": "Source-faithful isolated review artwork cropped from the original Great Lakes PDF render without redrawing or reshaping the tool. Callout rectangles trace printed labels; parts and quantities are transcribed from the linked legend. Product links and final approval remain incomplete.", "pages": [{"page": 1, "image": {"src": "assets/diagram-page-01.webp", "natural_width": width, "natural_height": height}, "coordinate_space": {"origin": "top-left", "x_axis": "right", "y_axis": "down", "unit": "px"}}]}, "parts_catalog": parts, "hotspots": hotspots, "ui_defaults": {"shape_render": "rect", "show_labels": False, "hotspot_style": "outline", "tap_target_min_px": 24}, "validation": {"require_unique_hotspot_id": True, "require_part_ref_exists": True, "clamp_hotspots_to_page_bounds": False, "normalized_is_derived_from_px": True}}
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    errors = list(Draft7Validator(schema).iter_errors(dataset))
    if errors:
        raise ValueError("DTB v2 schema validation failed: " + "; ".join(error.message for error in errors[:5]))
    (TARGET / "schematic_data.json").write_text(json.dumps(dataset, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for path, rows in ((TARGET / "source-visual-evidence.csv", source_evidence), (TARGET / "catalog-resolution.csv", catalog_rows)):
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader(); writer.writerows(rows)
    summary = {"model": MODEL, "canonical_record_id": "tapetech-40tt", "source_pdf_sha256": digest(SOURCE_PDF), "source_diagram_webp_sha256": source_image_sha256, "isolated_review_artwork_sha256": isolated_sha256, "source_dimensions_px": [source_width, source_height], "isolated_dimensions_px": [width, height], "source_crop_box_px": list(CROP_BOX), "whiteout_boxes_px": [list(box) for box in WHITEOUT_BOXES], "artwork_operation": "lossless crop and removal of page border/title-block remnants only; no redraw or geometry generation", "source_legend_page": int(legend["source_pdf_page"]), "source_callout_occurrences": len(hotspots), "unique_source_mpn_parts": len(parts), "exact_source_identity_verified": True, "leader_targets_visually_traced": len(hotspots), "schema_valid": True, "exact_published_product_links": sum(row["catalog_resolution"] == "exact_published_tapetech_parts_product" for row in catalog_rows), "unresolved_product_links": sum(row["catalog_resolution"] != "exact_published_tapetech_parts_product" for row in catalog_rows), "fitment_verified": 0, "isolated_artwork_approved": False, "production_approved": False, "production_mutations": 0}
    (TARGET / "review-report.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
