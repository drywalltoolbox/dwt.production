#!/usr/bin/env python3
"""Stage source-faithful DTB v2 drafts from selectable PDF callout labels.

Hotspots use PDF text bounding boxes for exact MPN tokens. For models with
linked parts lists, only tokens present in that PDF's list pages are included.
This is still review data: label rectangles do not prove leader targets,
catalog SKU resolution, fitment, or production readiness.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from pathlib import Path

import fitz
from PIL import Image
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "enhanced-tapetech-library"
PDFS = ROOT / "great-lakes-source-pdfs"
PAGE_MANIFEST = ROOT / "great-lakes-enhanced-page-manifest.csv"
CROSSWALK = ROOT / "tapetech-dtb-architecture-crosswalk.csv"
SCHEMA = json.loads(Path("frontend/public/brands/schematic_data.schema.json").read_text(encoding="utf-8"))
OUTPUT_REGISTER = ROOT / "tapetech-source-vector-draft-register.csv"
SUMMARY = ROOT / "tapetech-source-vector-draft-summary.json"
TOKEN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{3,13}$")
UNLISTED_MODEL_CODE_RE = re.compile(r"^\d{5,6}[A-Z]{0,2}$", re.I)

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def safe_id(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._:-]+", "-", value).strip("-.:_")
    return value[:120] or "item"

def normalize_code(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", value).upper()

def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def parse_legend(pdf: fitz.Document, page_rows: list[dict]) -> dict[str, dict]:
    parts = {}
    for row in page_rows:
        page_no = int(row["source_pdf_page"])
        page = pdf[page_no - 1]
        lines = [line.strip() for line in page.get_text("text").splitlines() if line.strip()]
        codes = []
        for word in page.get_text("words"):
            token = word[4].strip()
            if TOKEN_RE.fullmatch(token) and any(c.isdigit() for c in token):
                codes.append(token)
        for token in codes:
            code = normalize_code(token)
            if code in parts:
                continue
            line_match = next((re.match(r"^\s*(\S+)\s+(\d+)\s+(.+?)\s*$", line) for line in lines if re.match(r"^\s*(\S+)\s+\d+\s+", line) and normalize_code(re.match(r"^\s*(\S+)", line).group(1)) == code), None)
            if line_match:
                parts[code] = {"printed_code": line_match.group(1), "description": line_match.group(3), "quantity": int(line_match.group(2)), "source_page": page_no}
                continue
            exact_line_index = next((i for i, line in enumerate(lines) if normalize_code(line) == code), None)
            following = [x for x in lines[exact_line_index + 1:exact_line_index + 5] if x.lower() not in {"each", "quantity each"}] if exact_line_index is not None else []
            description = next((x for x in following if not re.fullmatch(r"\d+", x) and not x.lower().startswith(("kit ", "updated ")) and not re.fullmatch(r"\d+ of \d+", x, re.I)), "")
            qty = 0
            for item in following:
                if re.fullmatch(r"\d+", item):
                    qty = int(item); break
            parts[code] = {"printed_code": token, "description": description, "quantity": qty, "source_page": page_no}
    return parts

def fallback_codes(model: str) -> set[str]:
    codes = set()
    for path in sorted((LIB / model / "dtb-config").rglob("callout-occurrence-evidence.csv")):
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                value = (row.get("mpn") or "").strip()
                if value:
                    codes.add(normalize_code(value))
    return codes

def candidate_occurrences(model: str) -> list[dict]:
    rows = []
    for path in sorted((LIB / model / "dtb-config").rglob("callout-occurrence-evidence.csv")) if (LIB / model / "dtb-config").exists() else []:
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                value = (row.get("mpn") or "").strip()
                if value:
                    rows.append({"source": path.relative_to(LIB).as_posix(), "mpn": value, "key": normalize_code(value)})
    return rows

def main():
    page_rows = read_csv(PAGE_MANIFEST)
    crosswalk = {r["great_lakes_model"]: r for r in read_csv(CROSSWALK)}
    by_model = {}
    for row in page_rows:
        by_model.setdefault(row["model"], []).append(row)
    validator = Draft7Validator(SCHEMA)
    register = []
    for model, rows in by_model.items():
        pdf_path = PDFS / rows[0]["source_pdf"]
        pdf = fitz.open(pdf_path)
        legend_rows = [r for r in rows if r["page_role"] == "parts_legend"]
        legend_parts = parse_legend(pdf, legend_rows)
        source_codes = set(legend_parts)
        code_source = "linked_parts_legend_exact_text"
        if not legend_parts:
            source_codes = fallback_codes(model)
            code_source = "preserved_candidate_identity_exact_source_text"
        # Two models have no prior extracted hotspot package. Their original
        # drawing's conventional numeric MPN labels are the only direct source.
        if not source_codes:
            source_codes = {normalize_code(w[4]) for row in rows if row["page_role"] == "diagram" for w in pdf[int(row["source_pdf_page"]) - 1].get_text("words") if UNLISTED_MODEL_CODE_RE.fullmatch(w[4])}
            code_source = "source_diagram_numeric_part_code_pattern_review_required"
        diagram_rows = [r for r in rows if r["page_role"] == "diagram"]
        if not diagram_rows:
            pdf.close(); continue
        record = crosswalk[model]
        target = LIB / model / "dtb-config" / "source-pdf-derived"
        assets_dir = target / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        pages, hotspots, evidence = [], [], []
        parts = {}
        for diagram_page, row in enumerate(diagram_rows, start=1):
            page_no = int(row["source_pdf_page"])
            pdf_page = pdf[page_no - 1]
            image_source = ROOT / row["output_webp"]
            with Image.open(image_source) as image:
                image_width, image_height = image.size
            page_width, page_height = pdf_page.rect.width, pdf_page.rect.height
            scale_x, scale_y = image_width / page_width, image_height / page_height
            image_name = f"page-{diagram_page:02d}.webp"
            image_target = assets_dir / image_name
            shutil.copy2(image_source, image_target)
            pages.append({"page": diagram_page, "image": {"src": f"assets/{image_name}", "natural_width": image_width, "natural_height": image_height}, "coordinate_space": {"origin": "top-left", "x_axis": "right", "y_axis": "down", "unit": "px"}})
            for word in pdf_page.get_text("words"):
                token = word[4].strip()
                if not TOKEN_RE.fullmatch(token) or not any(c.isdigit() for c in token):
                    continue
                part_key = normalize_code(token)
                if part_key not in source_codes:
                    continue
                x0, y0, x1, y1 = map(float, word[:4])
                # Transform the exact PDF text span into the preserved 300 DPI
                # page image coordinate system. Clamp only floating point edge
                # noise; do not expand to guessed leader/component geometry.
                x, y = x0 * scale_x, y0 * scale_y
                w, h = (x1 - x0) * scale_x, (y1 - y0) * scale_y
                x = max(0.0, min(x, image_width - 0.01)); y = max(0.0, min(y, image_height - 0.01))
                w = max(0.1, min(w, image_width - x)); h = max(0.1, min(h, image_height - y))
                pid = "part-" + safe_id(part_key)
                legend = legend_parts.get(part_key)
                if pid not in parts:
                    display = legend["printed_code"] if legend else token
                    description = legend["description"] if legend and legend["description"] else f"TapeTech part {display}"
                    quantity = legend["quantity"] if legend else 0
                    note = (f"Great Lakes source PDF page {legend['source_page']}; printed MPN and listed quantity extracted from linked parts legend. Exact catalog SKU/product match remains to be verified." if legend else "Printed MPN extracted from the Great Lakes source schematic. No separate linked parts legend is present in the source PDF; quantity and exact catalog SKU/product match remain unverified.")
                    parts[pid] = {"part_id": pid, "display_id": display, "name": description[:500], "sku": display, "quantity": quantity, "notes": note}
                hid = f"callout-{safe_id(model)}-p{diagram_page}-{len(hotspots)+1:04d}"
                hotspots.append({"hotspot_id": hid, "part_ref": pid, "page": diagram_page, "shape": {"type": "rect", "x_px": x, "y_px": y, "width_px": w, "height_px": h}, "normalized": {"x_pct": x / image_width * 100, "y_pct": y / image_height * 100, "width_pct": w / image_width * 100, "height_pct": h / image_height * 100}})
                evidence.append({"hotspot_id": hid, "page": diagram_page, "printed_label": token, "part_ref": pid, "x_px": round(x, 3), "y_px": round(y, 3), "width_px": round(w, 3), "height_px": round(h, 3), "source_pdf_page": page_no, "source_pdf_sha256": row["source_pdf_sha256"], "linked_legend_page": legend["source_page"] if legend else "", "identity_basis": code_source, "leader_target_verified": False, "catalog_product_verified": False})
        pdf.close()
        errors = sorted(validator.iter_errors({"schema_version": "2.0", "diagram": {"id": record["canonical_dtb_record_id"], "title": f"TapeTech {model} Great Lakes source schematic", "description": "Source-derived DTB v2 review draft. Hotspot rectangles use selectable MPN text bounding boxes from the manufacturer PDF and link only to the exact printed part identity. Leader targets, catalog products, and fitment remain subject to review.", "pages": pages}, "parts_catalog": list(parts.values()), "hotspots": hotspots, "ui_defaults": {"shape_render": "rect", "show_labels": False, "hotspot_style": "outline", "tap_target_min_px": 24}, "validation": {"require_unique_hotspot_id": True, "require_part_ref_exists": True, "clamp_hotspots_to_page_bounds": False, "normalized_is_derived_from_px": True}}), key=lambda e: list(e.absolute_path)) if hotspots and parts else []
        schema_doc = {"schema_version": "2.0", "diagram": {"id": record["canonical_dtb_record_id"], "title": f"TapeTech {model} Great Lakes source schematic", "description": "Source-derived DTB v2 review draft. Hotspot rectangles use selectable MPN text bounding boxes from the manufacturer PDF and link only to the exact printed part identity. Leader targets, catalog products, and fitment remain subject to review.", "pages": pages}, "parts_catalog": list(parts.values()), "hotspots": hotspots, "ui_defaults": {"shape_render": "rect", "show_labels": False, "hotspot_style": "outline", "tap_target_min_px": 24}, "validation": {"require_unique_hotspot_id": True, "require_part_ref_exists": True, "clamp_hotspots_to_page_bounds": False, "normalized_is_derived_from_px": True}}
        schema_valid = bool(hotspots and parts) and not errors
        if schema_valid:
            (target / "schematic_data.json").write_text(json.dumps(schema_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            with (target / "callout-vector-evidence.csv").open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(evidence[0])); writer.writeheader(); writer.writerows(evidence)
        candidate_rows = candidate_occurrences(model)
        candidate_ids = {r["key"] for r in candidate_rows}
        vector_ids = {normalize_code(r["printed_label"]) for r in evidence}
        overlap = candidate_ids & vector_ids
        report = {"model": model, "canonical_record_id": record["canonical_dtb_record_id"], "source_pdf": str(pdf_path.relative_to(ROOT)), "source_pdf_sha256": sha(pdf_path), "diagram_source_pages": [int(r["source_pdf_page"]) for r in diagram_rows], "linked_legend_pages": [int(r["source_pdf_page"]) for r in legend_rows], "identity_source": code_source, "legend_part_identities": len(legend_parts), "source_part_identity_count": len(source_codes), "source_vector_hotspot_rectangles": len(hotspots), "review_package_occurrences": len(candidate_rows), "review_package_unique_mpns": len(candidate_ids), "review_mpns_with_source_vector_rectangles": len(overlap), "review_mpns_without_source_vector_rectangles": len(candidate_ids - vector_ids), "uncovered_review_mpns": sorted(candidate_ids - vector_ids), "schema_valid": schema_valid, "schema_errors": [{"path": list(e.absolute_path), "message": e.message} for e in errors], "leader_geometry_verified": False, "catalog_links_verified": False, "production_approved": False, "production_mutations": 0, "draft_path": str((target / "schematic_data.json").relative_to(LIB)) if schema_valid else "", "disposition": "partial source-derived review draft; label rectangles map selectable PDF MPN text to the same printed identity. Schema validity does not establish complete callout coverage; leader-to-component identity, exact catalog resolution, and fitment remain unverified"}
        (target / "conversion-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        register.append(report)
    fields = list(register[0])
    with OUTPUT_REGISTER.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(register)
    summary = {"models_audited": len(register), "models_with_schema_valid_source_vector_draft": sum(r["schema_valid"] for r in register), "source_vector_hotspots": sum(r["source_vector_hotspot_rectangles"] for r in register), "review_package_occurrences": sum(r["review_package_occurrences"] for r in register), "review_package_unique_mpns": sum(r["review_package_unique_mpns"] for r in register), "review_mpns_with_source_vector_rectangles": sum(r["review_mpns_with_source_vector_rectangles"] for r in register), "review_mpns_without_source_vector_rectangles": sum(r["review_mpns_without_source_vector_rectangles"] for r in register), "leader_geometry_verified": 0, "catalog_links_verified": 0, "complete_callout_coverage_established": False, "production_mutations": 0, "register": str(OUTPUT_REGISTER.relative_to(ROOT))}
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
