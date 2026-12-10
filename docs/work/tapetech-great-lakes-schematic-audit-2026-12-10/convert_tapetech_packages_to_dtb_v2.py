#!/usr/bin/env python3
"""Convert preserved TapeTech review package hotspots to DTB v2 staging configs.

This writes only beneath enhanced-tapetech-library/<model>/dtb-config. It does
not modify the production source data or imply that source geometry is approved.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from pathlib import Path

from PIL import Image
from jsonschema import Draft7Validator

ROOT = Path(__file__).parent
LIB = ROOT / "enhanced-tapetech-library"
SCHEMA_PATH = Path("frontend/public/brands/schematic_data.schema.json")
CROSSWALK = ROOT / "tapetech-dtb-architecture-crosswalk.csv"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def json_write(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def candidates(model: str):
    return sorted((LIB / model / "generated-packages").rglob("*hotspots.json"))


def source_image(path: Path, data: dict) -> Path:
    model = path.parts[-4] if path.parts[-4] in {p.name for p in LIB.iterdir() if p.is_dir()} else None
    # Images explicitly referenced by package manifests take precedence.
    for key in ("image",):
        value = data.get(key)
        if isinstance(value, str):
            p = (path.parent / value).resolve()
            if p.is_file():
                return p
    package_root = path.parent
    if path.parent.name.lower() == "hotspots":
        package_root = path.parent.parent
    if data.get("model") == "07TT" and "page" not in data:
        expected = package_root / "07TT-page1-3-unified.webp"
        if expected.is_file():
            return expected
    preferred = [p for p in package_root.rglob("*.webp") if not any(x in p.name.lower() for x in ("source-page", "audit", "uploaded-original"))]
    if preferred:
        return sorted(preferred)[0]
    png = [p for p in package_root.rglob("*.png") if not any(x in p.name.lower() for x in ("source-page", "audit"))]
    if png:
        return sorted(png)[0]
    raise FileNotFoundError(f"No suitable package image for {path}")


def arr_xywh(value):
    if isinstance(value, dict):
        if all(k in value for k in ("x", "y", "width", "height")):
            return [value[k] for k in ("x", "y", "width", "height")]
        if all(k in value for k in ("left", "top", "width", "height")):
            return [value[k] for k in ("left", "top", "width", "height")]
    if isinstance(value, (tuple, list)) and len(value) >= 4:
        return list(value[:4])
    return None


def occurrences(data):
    hs = data.get("hotspots", [])
    if not hs and isinstance(data.get("pages"), list):
        hs = [h for p in data["pages"] for h in p.get("hotspots", [])]
    return hs


def image_dims(data, image):
    with Image.open(image) as im:
        actual = im.size
    w = int(data.get("imageWidth") or data.get("width") or (data.get("drawing") or {}).get("width_px") or actual[0])
    h = int(data.get("imageHeight") or data.get("height") or (data.get("drawing") or {}).get("height_px") or actual[1])
    # The image itself is the coordinate authority; report metadata mismatch rather than scale silently.
    return actual[0], actual[1], (w, h)


def bounds_for(h, width, height):
    b = arr_xywh(h.get("label_bounds_px"))
    if b:
        return [float(v) for v in b]
    b = arr_xywh(h.get("label_bounds"))
    if b:
        vals = [float(v) for v in b]
        if all(0 <= v <= 1 for v in vals):
            return [vals[0] * width, vals[1] * height, vals[2] * width, vals[3] * height]
        return vals
    b = arr_xywh(h)
    if b:
        vals = [float(v) for v in b]
        # Top-level xywh in the 07TT unified package is normalized.
        if all(0 <= v <= 1 for v in vals):
            return [vals[0] * width, vals[1] * height, vals[2] * width, vals[3] * height]
        return vals
    return None


def id_for(value, prefix):
    value = str(value or "").strip()
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,119}", value):
        return value
    return prefix + hashlib.sha1(value.encode()).hexdigest()[:14]


def package_qa(path, data):
    text = " ".join([path.as_posix(), json.dumps(data.get("approval", {})), str(data.get("status", "")), str(data.get("production_approved", data.get("production_approval", ""))) ]).lower()
    files = list(path.parent.glob("*validat*.json")) + list(path.parent.glob("README*"))
    file_text = " ".join(p.read_text(encoding="utf-8", errors="ignore")[:50000] for p in files if p.is_file()).lower()
    blob = text + " " + file_text
    if "production_approved\": true" in blob or "production_approval\": true" in blob:
        return "package declares production approval; separate source geometry and link QA still retained"
    if "failed" in blob or "incorrect" in blob or "missing" in blob or "not_reconciled" in blob:
        return "package QA reports unresolved/failed items; see original validation files"
    if "unverified" in blob or "approximate" in blob or "not certified" in blob or "review" in blob:
        return "review candidate; geometry or mapping is not certified"
    return "package-level QA evidence is incomplete; independent verification required"


def get_models():
    with CROSSWALK.open(encoding="utf-8-sig", newline="") as f:
        return {r["great_lakes_model"]: r for r in csv.DictReader(f)}


def existing_parts(row):
    p = Path(row["existing_json"])
    if not p.is_file():
        return {}
    d = read_json(p)
    out = {}
    for item in d.get("parts_catalog", d.get("parts", [])):
        keys = {str(item.get(k, "")).strip().upper() for k in ("part_id", "id", "sku", "source_sku", "display_id")}
        for key in keys - {""}:
            out[key] = item
    return out


def main():
    validator = Draft7Validator(SCHEMA)
    model_rows = get_models()
    registers, summary = [], []
    for model, row in model_rows.items():
        files = candidates(model)
        if not files:
            continue
        page_sources = []
        raw_occ = []
        package_infos = []
        for i, p in enumerate(files):
            data = read_json(p)
            img = source_image(p, data)
            iw, ih, declared = image_dims(data, img)
            # Combined 07TT pages are a single package rendering; page 4 is its second supplied image.
            source_page = int(data.get("page") or data.get("source_page") or (data.get("drawing") or {}).get("source_pages", [i + 1])[0])
            page = 1 if model == "07TT" and "page1-3" in p.name else (2 if model == "07TT" else i + 1)
            dest = LIB / model / "dtb-config" / "assets" / f"page-{page}{img.suffix.lower()}"
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(img, dest)
            page_sources.append({"page": page, "image": {"src": f"assets/{dest.name}", "natural_width": iw, "natural_height": ih}, "coordinate_space": {"origin": "top-left", "x_axis": "right", "y_axis": "down", "unit": "px"}})
            package_infos.append({"path": str(p.relative_to(LIB)), "sha256": sha(p), "image": str(img.relative_to(LIB)), "image_sha256": sha(img), "image_dimensions_px": [iw, ih], "declared_dimensions_px": list(declared), "dimensions_match": list(declared) == [iw, ih], "candidate_qa": package_qa(p, data), "candidate_status": data.get("status"), "production_approved_field": data.get("production_approved", data.get("production_approval")), "source_pages": (data.get("drawing") or {}).get("source_pages") or [source_page]})
            for j, h in enumerate(occurrences(data), start=1):
                raw_occ.append((page, p, h, iw, ih, data, j))
        parts_lookup = existing_parts(row)
        parts = {}
        hotspots = []
        seen_hotspot = set()
        sidecars = []
        unresolved = []
        for page, src, h, iw, ih, data, j in raw_occ:
            mpn = str(h.get("mpn") or h.get("part") or h.get("part_ref") or "").strip()
            label = str(h.get("printed_label") or mpn or "").strip()
            if not mpn:
                unresolved.append({"source": str(src.relative_to(LIB)), "occurrence": h.get("id"), "reason": "missing part identity"})
                continue
            pid = id_for(mpn, "part-")
            old = parts_lookup.get(mpn.upper(), {})
            desc = h.get("description") or old.get("name") or label or f"Part {mpn}"
            quantity_ann = h.get("quantity_annotation", h.get("source_quantity_annotation", h.get("quantity_text")))
            if isinstance(quantity_ann, str):
                m = re.search(r"\b(?:X\s*)?(\d+)\s*X?\b", quantity_ann, re.I)
                quantity_ann = int(m.group(1)) if m else None
            qty = old.get("quantity")
            if qty is None:
                qty = quantity_ann if isinstance(quantity_ann, (int, float)) else 0
            parts[pid] = {"part_id": pid, "display_id": mpn, "name": str(desc)[:500], "sku": mpn, "quantity": qty, **({"notes": "Quantity retained from exact current DTB record."} if old.get("quantity") is not None else {"notes": "Quantity 0 means this review package did not establish the parts-list quantity; reconcile against linked Great Lakes legend before production."})}
            b = bounds_for(h, iw, ih)
            valid = bool(b and b[2] > 0 and b[3] > 0 and b[0] >= 0 and b[1] >= 0 and b[0] + b[2] <= iw + 1e-5 and b[1] + b[3] <= ih + 1e-5)
            hid0 = str(h.get("id") or h.get("occurrence_id") or f"{model}-p{page}-{j:03d}")
            hid = id_for(f"{model}-{page}-{hid0}", "callout-")
            while hid in seen_hotspot:
                hid = id_for(hid + str(j), "callout-")
            seen_hotspot.add(hid)
            if valid:
                x, y, w, he = b
                hotspots.append({"hotspot_id": hid, "part_ref": pid, "page": page, "shape": {"type": "rect", "x_px": x, "y_px": y, "width_px": w, "height_px": he}, "normalized": {"x_pct": x / iw * 100, "y_pct": y / ih * 100, "width_pct": w / iw * 100, "height_pct": he / ih * 100}})
            else:
                unresolved.append({"source": str(src.relative_to(LIB)), "occurrence": hid0, "reason": "label bounds missing or outside package image", "bounds_px": b})
            sidecars.append({"model": model, "page": page, "hotspot_id": hid if valid else "", "source_file": str(src.relative_to(LIB)), "source_occurrence_id": hid0, "printed_label": label, "mpn": mpn, "quantity_annotation": quantity_ann, "description": h.get("description", ""), "label_bounds_px": json.dumps(h.get("label_bounds_px", h.get("label_bounds")), ensure_ascii=False), "target_anchor_px": json.dumps(h.get("target_anchor_px", h.get("anchor_px", h.get("anchor"))), ensure_ascii=False), "leader_geometry": json.dumps(h.get("leader_polyline_px", h.get("leader_line_px", h.get("leader_line"))), ensure_ascii=False), "target_description": h.get("target_description", ""), "verification_status": h.get("verification", h.get("text_status", h.get("mapping_status", h.get("status", "not specified")))), "source_association_issue": h.get("source_association_issue", h.get("source_concern", "")), "bounds_conversion_valid": valid})
        # Repeated source occurrences share a catalog record; use the current record's exact quantity when available.
        document = {"schema_version": "2.0", "diagram": {"id": row["canonical_dtb_record_id"], "title": f"TapeTech {row['great_lakes_model']} Schematic", "description": "DTB v2 staging conversion of preserved schematic package data. Callout geometry and part mapping remain subject to package QA and source reconciliation." , "pages": page_sources}, "parts_catalog": list(parts.values()), "hotspots": hotspots, "ui_defaults": {"shape_render": "rect", "show_labels": False, "hotspot_style": "outline", "tap_target_min_px": 24}, "validation": {"require_unique_hotspot_id": True, "require_part_ref_exists": True, "clamp_hotspots_to_page_bounds": False, "normalized_is_derived_from_px": True}}
        errors = sorted(validator.iter_errors(document), key=lambda e: list(e.absolute_path))
        output = LIB / model / "dtb-config"
        json_write(output / "schematic_data.json", document)
        if sidecars:
            with (output / "callout-occurrence-evidence.csv").open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(sidecars[0]))
                w.writeheader(); w.writerows(sidecars)
        report = {"model": model, "canonical_record_id": row["canonical_dtb_record_id"], "source_package_files": package_infos, "converted_callout_occurrences": len(raw_occ), "converted_hotspots": len(hotspots), "unresolved_occurrences": unresolved, "schema_valid": not errors, "schema_errors": [{"path": list(e.absolute_path), "message": e.message} for e in errors], "qa_disposition": "staging conversion only; preserve candidate-level QA and complete source/legend/leader verification before production use", "user_asserted_approval": False, "independent_production_approval_verified": False, "production_files_modified": False}
        json_write(output / "conversion-report.json", report)
        summary.append({"model": model, "record": row["canonical_dtb_record_id"], "package_sets": len(files), "occurrences": len(raw_occ), "hotspots": len(hotspots), "unresolved": len(unresolved), "schema_valid": not errors, "report": str((output / "conversion-report.json").relative_to(LIB))})
    with (LIB / "dtb-conversion-register.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]) if summary else [])
        w.writeheader(); w.writerows(summary)
    json_write(LIB / "dtb-conversion-summary.json", {"models_converted": len(summary), "records": summary, "production_mutations": 0, "source_packages_preserved": True})
    print(json.dumps({"models_converted": len(summary), "records": summary}, indent=2))


if __name__ == "__main__":
    main()
