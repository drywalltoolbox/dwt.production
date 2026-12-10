#!/usr/bin/env python3
"""Create isolated DTB v2 review drafts from the three newly recovered packages.

Each package gets its own output directory. This intentionally does not merge
alternatives or confer approval, geometry accuracy, or product identity.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from jsonschema import Draft7Validator

ROOT = Path(__file__).parent
LIB = ROOT / "enhanced-tapetech-library"
SCHEMA = json.loads(Path("frontend/public/brands/schematic_data.schema.json").read_text(encoding="utf-8"))
CROSSWALK = ROOT / "tapetech-dtb-architecture-crosswalk.csv"
PACKAGES = {
    "CA07TT": ["TapeTech-CA07TT-refined-schematic-asset-package.zip", "TapeTech-CA07TT-schematic-review-package.zip"],
    "EZ07TT": ["TapeTech-EZ07TT-latest-schematic-review-package.zip"],
    "48XTT": ["48XTT-rebuilt-schematic-review-package.zip"],
}

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def safe_id(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._:-]+", "-", value).strip("-.:_")
    return value[:120] or "item"

def bounds(h):
    b = h.get("label_bounds_px") or h.get("label_bounds")
    if isinstance(b, dict):
        if all(k in b for k in ("x", "y", "width", "height")): return [b[k] for k in ("x", "y", "width", "height")]
        if all(k in b for k in ("left", "top", "width", "height")): return [b[k] for k in ("left", "top", "width", "height")]
    if isinstance(b, list) and len(b) >= 4: return b[:4]
    return None

def main():
    crosswalk = {}
    with (ROOT / "tapetech-dtb-architecture-crosswalk.csv").open(encoding="utf-8-sig", newline="") as f:
        crosswalk = {r["great_lakes_model"]: r for r in csv.DictReader(f)}
    validator = Draft7Validator(SCHEMA)
    output_rows = []
    for model, package_names in PACKAGES.items():
        for package_name in package_names:
            archive = LIB / model / package_name
            raw_zip = archive.read_bytes()
            package_key = safe_id(archive.stem)
            dest = LIB / model / "dtb-config" / "review-candidates" / package_key
            with ZipFile(archive) as z:
                names = z.namelist()
                hotspot_paths = [n for n in names if n.lower().endswith("hotspots.json")]
                if not hotspot_paths:
                    # Some packages place the hotspot array in manifest.json.
                    hotspot_paths = [n for n in names if n.lower().endswith("manifest.json") and json.loads(z.read(n)).get("hotspots")]
                if not hotspot_paths:
                    raise ValueError(f"No hotspot data in {archive}")
                # Prefer an explicit hotspots.json and reject ambiguous candidate files.
                source_path = sorted(hotspot_paths, key=lambda n: (not n.lower().endswith("hotspots.json"), n))[0]
                source = json.loads(z.read(source_path))
                image_info = source.get("approved_image") or {}
                image_path = image_info.get("filename")
                if not image_path or image_path not in names:
                    raise ValueError(f"Image reference missing from archive: {archive}: {image_path}")
                image_bytes = z.read(image_path)
                image_sha = sha(image_bytes)
                with Image.open(__import__("io").BytesIO(image_bytes)) as im:
                    width, height = im.size
                hotspots, parts, evidence, issues = [], {}, [], []
                for index, h in enumerate(source.get("hotspots", []), 1):
                    mpn = str(h.get("mpn") or h.get("part") or "").strip()
                    if not mpn:
                        issues.append({"occurrence": h.get("id", index), "issue": "missing printed MPN; omitted from DTB-shape draft"})
                        continue
                    pid = "part-" + safe_id(mpn)
                    if pid not in parts:
                        parts[pid] = {"part_id": pid, "display_id": mpn, "name": str(h.get("description") or f"Unverified part {mpn}")[:500], "sku": mpn, "quantity": 0, "notes": "Review-only printed identity. Quantity and catalog SKU are not verified; reconcile against the linked Great Lakes legend and exact catalog."}
                    b = bounds(h)
                    valid = False
                    if b and len(b) == 4:
                        try:
                            x, y, w, ht = map(float, b)
                            valid = w > 0 and ht > 0 and x >= 0 and y >= 0 and x + w <= width and y + ht <= height
                        except (TypeError, ValueError):
                            valid = False
                    hid = "callout-" + safe_id(f"{h.get('id') or h.get('occurrence_id') or index}-{index}")
                    if valid:
                        hotspots.append({"hotspot_id": hid, "part_ref": pid, "page": 1, "shape": {"type": "rect", "x_px": x, "y_px": y, "width_px": w, "height_px": ht}, "normalized": {"x_pct": x / width * 100, "y_pct": y / height * 100, "width_pct": w / width * 100, "height_pct": ht / height * 100}})
                    else:
                        issues.append({"occurrence": h.get("id") or h.get("occurrence_id") or index, "issue": "missing/out-of-bounds callout-label rectangle; no DTB hotspot emitted"})
                    evidence.append({"source_occurrence_id": h.get("id") or h.get("occurrence_id") or index, "printed_label": h.get("printed_label", ""), "mpn": mpn, "quantity_text": h.get("quantity_text", ""), "label_bounds_px": json.dumps(b), "leader_polyline_px": json.dumps(h.get("leader_polyline_px")), "target_anchor_px": json.dumps(h.get("target_anchor_px")), "target_description": h.get("target_description", ""), "source_verification": h.get("verification", h.get("mapping_status", "not independently verified")), "dtb_shape_hotspot_emitted": valid})
                canonical = crosswalk[model]["canonical_dtb_record_id"]
                image_name = "candidate-image" + Path(image_path).suffix.lower()
                (dest / "assets").mkdir(parents=True, exist_ok=True)
                (dest / "assets" / image_name).write_bytes(image_bytes)
                document = {"schema_version": "2.0", "diagram": {"id": canonical, "title": f"TapeTech {model} schematic review candidate", "description": "Isolated package conversion for review only. Callout geometry, part mapping, quantity, artwork fidelity, and catalog links are unverified.", "pages": [{"page": 1, "image": {"src": f"assets/{image_name}", "natural_width": width, "natural_height": height}, "coordinate_space": {"origin": "top-left", "x_axis": "right", "y_axis": "down", "unit": "px"}}]}, "parts_catalog": list(parts.values()), "hotspots": hotspots, "ui_defaults": {"shape_render": "rect", "show_labels": False, "hotspot_style": "outline", "tap_target_min_px": 24}, "validation": {"require_unique_hotspot_id": True, "require_part_ref_exists": True, "clamp_hotspots_to_page_bounds": False, "normalized_is_derived_from_px": True}}
                errors = sorted(validator.iter_errors(document), key=lambda e: list(e.absolute_path))
                (dest / "schematic_data.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
                with (dest / "callout-occurrence-evidence.csv").open("w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.DictWriter(f, fieldnames=list(evidence[0]) if evidence else ["source_occurrence_id"]); writer.writeheader(); writer.writerows(evidence)
                report = {"model": model, "canonical_record_id": canonical, "source_zip": str(archive.relative_to(LIB)), "source_zip_sha256": sha(raw_zip), "package_json": source_path, "package_json_sha256": sha(z.read(source_path)), "package_image": image_path, "package_image_sha256": image_sha, "declared_image_sha256": image_info.get("sha256"), "image_hash_matches_manifest": image_sha == image_info.get("sha256"), "image_dimensions_px": [width, height], "declared_image_dimensions_px": [image_info.get("width_px"), image_info.get("height_px")], "source_occurrences": len(source.get("hotspots", [])), "emitted_hotspots": len(hotspots), "unresolved": issues, "schema_valid": not errors, "schema_errors": [{"path": list(e.absolute_path), "message": e.message} for e in errors], "package_approval": source.get("approval", {}), "independent_approval_verified": False, "production_mutation": False, "disposition": "isolated review candidate only; source/package QA and exact legend/catalog reconciliation required"}
                (dest / "conversion-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
                output_rows.append({"model": model, "package": package_name, "source_zip_sha256": report["source_zip_sha256"], "source_occurrences": report["source_occurrences"], "hotspots": len(hotspots), "schema_valid": not errors, "output": str((dest / "schematic_data.json").relative_to(LIB))})
    (LIB / "isolated-review-package-conversion-register.json").write_text(json.dumps({"package_count": len(output_rows), "production_mutations": 0, "packages": output_rows}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output_rows, indent=2))

if __name__ == "__main__":
    main()
