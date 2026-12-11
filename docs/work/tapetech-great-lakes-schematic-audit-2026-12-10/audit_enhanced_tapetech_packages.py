#!/usr/bin/env python3
"""Re-audit saved TapeTech enhanced schematic and hotspot package assets.

This audit is intentionally read-only with respect to source assets. It writes
point-in-time CSV/JSON evidence next to this script. Pillow is required only
for media dimension checks.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps

# Assets in this staging library include high-resolution source renders whose
# pixel count is intentionally larger than Pillow's generic upload safeguard.
Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parent / "enhanced-tapetech-library"
OUT = Path(__file__).resolve().parent
MODELS = sorted(p for p in ROOT.iterdir() if p.is_dir())


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return None


def image_info(data: bytes) -> tuple[str, int | None, int | None]:
    try:
        with Image.open(__import__("io").BytesIO(data)) as image:
            return image.format or "unknown", image.width, image.height
    except Exception:
        return "unreadable", None, None


def first(d: dict, *keys: str, default=None):
    for key in keys:
        if key in d and d[key] is not None:
            return d[key]
    return default


def find_hotspots(obj: Any) -> list[dict]:
    """Return the primary occurrence list without traversing duplicate manifests."""
    if not isinstance(obj, dict):
        return []
    direct = obj.get("hotspots")
    if isinstance(direct, list):
        return [x for x in direct if isinstance(x, dict)]
    # DTB v2 callouts live on diagram pages.
    diagram = obj.get("diagram")
    if isinstance(diagram, dict):
        pages = diagram.get("pages")
        if isinstance(pages, list):
            return [x for page in pages if isinstance(page, dict)
                    for x in page.get("hotspots", []) if isinstance(x, dict)]
    # Known package wrappers.
    for key in ("data", "schematic", "package"):
        nested = obj.get(key)
        if isinstance(nested, dict):
            found = find_hotspots(nested)
            if found:
                return found
    return []


def primary_hotspot_json(items: list[tuple[str, bytes]]) -> tuple[str, bytes] | None:
    candidates = []
    for name, data in items:
        base = Path(name).name.lower()
        if base.endswith(".json") and ("hotspot" in base or base == "schematic_data.json" or base == "manifest.json"):
            obj = load_json_bytes(data)
            hotspots = find_hotspots(obj)
            if hotspots:
                score = (0 if "hotspot" in base and "manifest" not in base else 1,
                         0 if "schematic_data" in base else 1,
                         name.count("/"))
                candidates.append((score, name, data))
    if not candidates:
        return None
    _, name, data = sorted(candidates, key=lambda x: x[0])[0]
    return name, data


def load_json_bytes(data: bytes) -> Any:
    try:
        return json.loads(data.decode("utf-8-sig"))
    except Exception:
        return None


def normalized_rect(h: dict) -> dict | None:
    for key in ("label_bounds", "label_rect", "bounds", "rect"):
        value = rect_values(h.get(key))
        if value:
            return value
    if all(k in h for k in ("x", "y", "width", "height")):
        return {k: h[k] for k in ("x", "y", "width", "height")}
    return None


def pixels_rect(h: dict) -> dict | None:
    for key in ("label_bounds_px", "label_rect_px", "bounds_px", "rect_px"):
        value = rect_values(h.get(key))
        if value:
            return value
    return None


def rect_values(value: Any) -> dict | None:
    if isinstance(value, dict):
        if all(k in value for k in ("x", "y", "width", "height")):
            return {k: value[k] for k in ("x", "y", "width", "height")}
        if all(k in value for k in ("left", "top", "width", "height")):
            return {"x": value["left"], "y": value["top"], "width": value["width"], "height": value["height"]}
    if isinstance(value, (list, tuple)) and len(value) >= 4 and all(isinstance(n, (int, float)) for n in value[:4]):
        return dict(zip(("x", "y", "width", "height"), value[:4]))
    return None


def point_values(value: Any):
    if isinstance(value, dict):
        if isinstance(value.get("x"), (int, float)) and isinstance(value.get("y"), (int, float)):
            yield float(value["x"]), float(value["y"])
        else:
            for child in value.values():
                yield from point_values(child)
    elif isinstance(value, (list, tuple)):
        if len(value) == 2 and all(isinstance(n, (int, float)) for n in value):
            yield float(value[0]), float(value[1])
            return
        for child in value:
            yield from point_values(child)


def extract_occurrences(model: str, package: str, source: str, obj: dict,
                        json_hash: str, image_hash: str | None,
                        image_w: int | None, image_h: int | None) -> tuple[list[dict], dict]:
    hs = find_hotspots(obj)
    ids = [str(first(h, "id", "hotspot_id", "occurrence_id", default="")) for h in hs]
    dup_ids = sorted(k for k, v in Counter(ids).items() if k and v > 1)
    bad_bounds = 0
    missing_bounds = 0
    unresolved_refs = 0
    normalized_pixel_mismatches = 0
    invalid_anchor_or_leader_points = 0
    invalid_hit_regions = 0
    label_rect_collisions = 0
    parts = obj.get("parts_catalog", []) if isinstance(obj, dict) else []
    if not parts and isinstance(obj.get("diagram"), dict):
        parts = obj["diagram"].get("parts_catalog", [])
    part_ids = {str(p.get("part_id")) for p in parts if isinstance(p, dict) and p.get("part_id")}
    rows = []
    for index, h in enumerate(hs, 1):
        nr = normalized_rect(h)
        pr = pixels_rect(h)
        coordinate_semantics = "top_left_rect"
        center_px = h.get("label_center_px")
        if nr and pr and image_w and image_h and isinstance(center_px, dict) and all(k in center_px for k in ("x", "y")):
            # 07TT's unified package stores normalized x/y at the label center,
            # while label_bounds_px stores the top-left rectangle.
            if abs(nr["x"] * image_w - center_px["x"]) <= 1.5 and abs(nr["y"] * image_h - center_px["y"]) <= 1.5:
                nr = {"x": nr["x"] - nr["width"] / 2, "y": nr["y"] - nr["height"] / 2,
                      "width": nr["width"], "height": nr["height"]}
                coordinate_semantics = "normalized_label_center_plus_size"
        rect = pr or nr
        if not rect:
            missing_bounds += 1
        else:
            for bounds, max_x, max_y in ((pr, image_w, image_h), (nr, 1.0, 1.0)):
                if bounds:
                    if not all(isinstance(bounds.get(k), (int, float)) for k in ("x", "y", "width", "height")):
                        bad_bounds += 1
                        continue
                    if any(float(bounds[k]) < 0 for k in ("x", "y", "width", "height")):
                        bad_bounds += 1
                    elif max_x and max_y and (bounds["x"] + bounds["width"] > max_x + (1 if max_x > 1 else 0.0001) or bounds["y"] + bounds["height"] > max_y + (1 if max_y > 1 else 0.0001)):
                        bad_bounds += 1
            if pr and nr and image_w and image_h:
                pixel_values = (nr["x"] * image_w, nr["y"] * image_h, nr["width"] * image_w, nr["height"] * image_h)
                actual_values = (pr["x"], pr["y"], pr["width"], pr["height"])
                if any(abs(float(a) - float(b)) > 1.5 for a, b in zip(pixel_values, actual_values)):
                    normalized_pixel_mismatches += 1
        for key in ("anchor_px", "anchor", "leader_line_px", "leader_line", "leader_polyline_px", "leader_polyline", "additional_anchors_px", "additional_anchors"):
            point_values_list = list(point_values(h.get(key)))
            if point_values_list and image_w and image_h:
                is_normalized = key.endswith("_px") is False and all(0 <= x <= 1 and 0 <= y <= 1 for x, y in point_values_list)
                max_x, max_y = ((1.0, 1.0) if is_normalized else (image_w, image_h))
                tolerance = 0.0001 if is_normalized else 1
                if any(x < -tolerance or y < -tolerance or x > max_x + tolerance or y > max_y + tolerance for x, y in point_values_list):
                    invalid_anchor_or_leader_points += 1
        for key, scale_x, scale_y in (("hit_regions_px", image_w, image_h), ("hit_regions", 1.0, 1.0)):
            regions = h.get(key) or []
            if not isinstance(regions, list):
                regions = [regions]
            for region in regions:
                bounds = rect_values(region)
                if not bounds:
                    invalid_hit_regions += 1
                elif any(not isinstance(bounds[k], (int, float)) or bounds[k] < 0 for k in ("x", "y", "width", "height")):
                    invalid_hit_regions += 1
                elif scale_x and scale_y and (bounds["x"] + bounds["width"] > scale_x + (1 if scale_x > 1 else 0.0001) or bounds["y"] + bounds["height"] > scale_y + (1 if scale_y > 1 else 0.0001)):
                    invalid_hit_regions += 1
        ref = first(h, "part_ref", "part_id", "partId")
        if ref and part_ids and str(ref) not in part_ids:
            unresolved_refs += 1
        rows.append({
            "model": model, "package": package, "source_location": source,
            "package_json_sha256": json_hash, "image_sha256": image_hash or "",
            "occurrence_index": index,
            "occurrence_id": first(h, "occurrence_id", "id", "hotspot_id", default=""),
            "mpn": first(h, "mpn", "part_number", "partNumber", "part", "label", "printed_label", default=""),
            "printed_label": first(h, "printed_label", "label_text", "label", "mpn", "part", default=""),
            "quantity": first(h, "source_quantity_annotation", "quantity_text", "quantity_annotation", "quantity", default=""),
            "part_ref": ref or "",
            "label_x": (pr or nr or {}).get("x", ""), "label_y": (pr or nr or {}).get("y", ""),
            "label_width": (pr or nr or {}).get("width", ""), "label_height": (pr or nr or {}).get("height", ""),
            "coordinate_type": "pixels" if pr else ("normalized" if nr else "missing"),
            "coordinate_semantics": coordinate_semantics,
            "anchor_present": bool(first(h, "anchor_px", "anchor", "target_anchor", "target")),
            "leader_present": bool(first(h, "leader_line_px", "leader_line", "leader_polyline_px", "leader_polyline")),
            "mapping_status": first(h, "verification_status", "mapping_status", "status", default="unverified"),
        })
    rects = [pixels_rect(h) or normalized_rect(h) for h in hs]
    for i, left in enumerate(rects):
        if not left:
            continue
        for right in rects[i + 1:]:
            if right and max(left["x"], right["x"]) < min(left["x"] + left["width"], right["x"] + right["width"]) and max(left["y"], right["y"]) < min(left["y"] + left["height"], right["y"] + right["height"]):
                label_rect_collisions += 1
    stats = {"hotspot_occurrences": len(hs), "unique_ids": len(set(ids)),
             "duplicate_ids": ";".join(dup_ids), "missing_label_bounds": missing_bounds,
             "out_of_bounds_or_malformed": bad_bounds, "unresolved_part_refs": unresolved_refs,
             "normalized_pixel_mismatches": normalized_pixel_mismatches,
             "invalid_anchor_or_leader_points": invalid_anchor_or_leader_points,
             "invalid_hit_regions": invalid_hit_regions,
             "label_rect_collisions": label_rect_collisions,
             "parts_catalog_entries": len(parts) if isinstance(parts, list) else 0,
             "hotspot_json_sha256": json_hash}
    return rows, stats


def inspect_package(model: str, package: str, source: str, items: list[tuple[str, bytes]],
                    archive_state: str = "not_applicable") -> tuple[dict, list[dict]]:
    file_names = [name for name, _ in items]
    image_items = [(n, b) for n, b in items if Path(n).suffix.lower() in {".png", ".webp", ".jpg", ".jpeg"}]
    json_items = [(n, b) for n, b in items if n.lower().endswith(".json")]
    csv_items = [(n, b) for n, b in items if n.lower().endswith(".csv")]
    primary = primary_hotspot_json(items)
    main_obj = load_json_bytes(primary[1]) if primary else {}
    package_hash = sha256(primary[1]) if primary else ""
    chosen_image = None
    if isinstance(main_obj, dict):
        flat_hash = main_obj.get("imageSha256") or main_obj.get("image_sha256") or main_obj.get("webpSha256")
        if flat_hash:
            chosen_image = next(((n, b) for n, b in image_items if sha256(b) == flat_hash), None)
        expected = main_obj.get("approved_image") or main_obj.get("image") or {}
        expected_name = expected if isinstance(expected, str) else (expected.get("filename") or expected.get("src") if isinstance(expected, dict) else None)
        if expected_name and not chosen_image:
            chosen_image = next(((n, b) for n, b in image_items if n.endswith(expected_name) or Path(n).name == Path(expected_name).name), None)
        if not chosen_image and isinstance(main_obj.get("diagram"), dict):
            pages = main_obj["diagram"].get("pages", [])
            if pages:
                image = pages[0].get("image", {})
                expected_name = image.get("src") if isinstance(image, dict) else None
                if expected_name:
                    chosen_image = next(((n, b) for n, b in image_items if n.endswith(expected_name) or Path(n).name == Path(expected_name).name), None)
    if not chosen_image and image_items:
        chosen_image = sorted(image_items, key=lambda x: ("source" in x[0].lower(), "audit" in x[0].lower(), x[0]))[0]
    info = {"format": "", "width": None, "height": None, "sha256": ""}
    image_binding = "not_declared"
    if chosen_image:
        fmt, iw, ih = image_info(chosen_image[1])
        info = {"format": fmt, "width": iw, "height": ih, "sha256": sha256(chosen_image[1])}
        declared_hash = (main_obj.get("imageSha256") or main_obj.get("image_sha256") or main_obj.get("webpSha256") or "") if isinstance(main_obj, dict) else ""
        declared_w = first(main_obj, "imageWidth", "width", default=None) if isinstance(main_obj, dict) else None
        declared_h = first(main_obj, "imageHeight", "height", default=None) if isinstance(main_obj, dict) else None
        if isinstance(main_obj, dict):
            for key in ("approved_image", "image"):
                value = main_obj.get(key)
                if isinstance(value, dict) and (value.get("sha256") or value.get("width_px")):
                    declared_hash = value.get("sha256", "")
                    declared_w = value.get("width_px", value.get("width"))
                    declared_h = value.get("height_px", value.get("height"))
                    break
            diagram = main_obj.get("diagram")
            if isinstance(diagram, dict) and diagram.get("pages"):
                dim = diagram["pages"][0].get("image", {})
                declared_w, declared_h = dim.get("natural_width", declared_w), dim.get("natural_height", declared_h)
        if declared_hash and declared_hash == info["sha256"] and declared_w == iw and declared_h == ih:
            image_binding = "hash_and_dimensions_match"
        elif not declared_hash and declared_w == iw and declared_h == ih:
            image_binding = "dimensions_match_hash_not_declared"
        elif declared_hash or declared_w or declared_h:
            image_binding = "declared_hash_or_dimensions_mismatch"
        else:
            image_binding = "image_found_no_binding_metadata"
    occurrence_rows, stats = extract_occurrences(model, package, source, main_obj or {}, package_hash,
                                                  info["sha256"] or None, info["width"], info["height"])
    validation = []
    for n, b in json_items:
        if Path(n).name.lower() in {"validation.json", "qa.json"} or "validation" in Path(n).name.lower():
            obj = load_json_bytes(b)
            if isinstance(obj, dict):
                validation.append(obj)
    validations = validation[0] if validation else {}
    counts = validations.get("counts", {}) if isinstance(validations, dict) else {}
    if not isinstance(counts, dict):
        counts = {}
    source_count = first(validations, "source_occurrences", "source_callout_count", "source_callouts",
                         "callout_occurrences", default=first(counts, "source_occurrences", "source_callouts", default=""))
    declared_mapped = first(validations, "mapped_occurrences", "mapped_callout_count", "mapped_count",
                            "mapped_callouts", default=first(counts, "hotspots", "mapped_occurrences", "mapped_callouts", default=""))
    verified = first(validations, "verified_mappings", "verified_count", default=counts.get("verified_mappings", ""))
    issues = validations.get("issues", []) if isinstance(validations, dict) else []
    if isinstance(issues, dict):
        issues = list(issues.values())
    else:
        issues = list(issues) if isinstance(issues, list) else []
    for issue_key in ("association_issues", "source_association_issues", "other_issues"):
        additional = validations.get(issue_key, []) if isinstance(validations, dict) else []
        if isinstance(additional, dict):
            additional = [{"issue": f"{key}: {value}"} for key, value in additional.items()]
        if isinstance(additional, list):
            issues.extend(additional)
    package_csv = next(((n, b) for n, b in csv_items if "hotspot" in Path(n).name.lower()), None)
    csv_occurrences = csv_read(package_csv[1]) if package_csv else []
    csv_mpn_counts = Counter(str(first(row, "mpn", "part_number", "partNumber", default="")).strip() for row in csv_occurrences)
    json_mpn_counts = Counter(str(first(h, "mpn", "part_number", "partNumber", default="")).strip() for h in find_hotspots(main_obj))
    csv_json_parity = "not_checked"
    if package_csv:
        csv_json_parity = "match" if len(csv_occurrences) == len(find_hotspots(main_obj)) and csv_mpn_counts == json_mpn_counts else "mismatch"
    legend_file = ROOT / model / "dtb-config" / "source-legend-reconciliation.csv"
    legend_rows = []
    if legend_file.is_file():
        legend_rows = list(csv.DictReader(legend_file.read_text(encoding="utf-8-sig").splitlines()))
    legend_by_mpn = {}
    for evidence in legend_rows:
        mpn = (evidence.get("candidate_mpn") or evidence.get("mpn") or "").strip()
        if mpn:
            legend_by_mpn.setdefault(mpn, []).append(evidence.get("legend_match_status", ""))
    package_mpns = Counter(str(first(h, "mpn", "part_number", "partNumber", "part", default="")).strip() for h in find_hotspots(main_obj))
    exact_legend_occurrences = sum(min(count, sum(status == "exact_mpn_found_in_linked_legend" for status in legend_by_mpn.get(mpn, []))) for mpn, count in package_mpns.items())
    known_legend_occurrences = sum(min(count, len(legend_by_mpn.get(mpn, []))) for mpn, count in package_mpns.items())
    approval = main_obj.get("approval", {}) if isinstance(main_obj, dict) else {}
    if not isinstance(approval, dict):
        approval = {}
    report = {
        "model": model, "package": package, "artifact_type": "hotspot_package", "source_location": source,
        "archive_state": archive_state, "files": len(file_names), "json_files": len(json_items),
        "csv_files": len(csv_items), "image_files": len(image_items),
        "package_json": primary[0] if primary else "", "package_json_sha256": package_hash,
        "image_file": chosen_image[0] if chosen_image else "", "image_format": info["format"],
        "image_width": info["width"], "image_height": info["height"], "image_sha256": info["sha256"],
        "image_binding_check": image_binding,
        "source_occurrences_declared": source_count, "mapped_occurrences_declared": declared_mapped,
        "verified_mappings_declared": verified, "hotspot_occurrences": stats["hotspot_occurrences"],
        "unique_hotspot_ids": stats["unique_ids"], "duplicate_hotspot_ids": stats["duplicate_ids"],
        "missing_bounds": stats["missing_label_bounds"], "invalid_bounds": stats["out_of_bounds_or_malformed"],
        "unresolved_part_refs": stats["unresolved_part_refs"], "parts_catalog_entries": stats["parts_catalog_entries"],
        "normalized_pixel_mismatches": stats["normalized_pixel_mismatches"],
        "invalid_anchor_or_leader_points": stats["invalid_anchor_or_leader_points"],
        "invalid_hit_regions": stats["invalid_hit_regions"],
        "label_rect_collisions": stats["label_rect_collisions"],
        "validation_issue_count": len(issues),
        "validation_issues": " | ".join(
            str(i.get("issue", i.get("message", i))) if isinstance(i, dict) else str(i)
            for i in issues
        ),
        "validation_missing": json.dumps(first(validations, "missing", "missing_mpns", default=""), ensure_ascii=False) if isinstance(validations, dict) else "",
        "validation_extra": json.dumps(first(validations, "extra", "invented_mpns", "additional", default=""), ensure_ascii=False) if isinstance(validations, dict) else "",
        "production_approved_claim": first(validations, "production_approved", "production_approval", default="") if isinstance(validations, dict) else "",
        "approval_claim": approval.get("user_approved_image", ""),
        "approval_at": approval.get("approved_at", ""),
        "technical_status": approval.get("technical_status", validations.get("technical_status", "") if isinstance(validations, dict) else ""),
        "browser_test": first(validations, "browser_test", "browser_runtime", default=(validations.get("checks", {}) or {}).get("browser_test", "")) if isinstance(validations, dict) else "",
        "technical_geometry_status": first(validations, "geometry", "geometry_certified", "source_geometry_approved", default="") if isinstance(validations, dict) else "",
        "validation_status": validations.get("status", "") if isinstance(validations, dict) else "",
        "csv_json_callout_parity": csv_json_parity,
        "csv_callout_occurrences": len(csv_occurrences),
        "source_legend_evidence_rows": len(legend_rows),
        "source_legend_exact_mpn_occurrences": exact_legend_occurrences,
        "source_legend_known_mpn_occurrences": known_legend_occurrences,
        "archive_test": archive_state,
        "notes": "Machine checks do not establish printed-label identity, leader target, tight visual trace, exact catalog fitment, or production approval.",
    }
    return report, occurrence_rows


def csv_read(data: bytes) -> list[dict]:
    try:
        return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))
    except Exception:
        return []


def get_package_image(root: Path, source_location: str, image_file: str) -> bytes | None:
    location = root / Path(source_location)
    try:
        if location.is_file() and location.suffix.lower() == ".zip":
            with zipfile.ZipFile(location) as archive:
                member = next((n for n in archive.namelist() if n == image_file or Path(n).name == Path(image_file).name), None)
                return archive.read(member) if member else None
        image_path = location / Path(image_file)
        if image_path.is_file():
            return image_path.read_bytes()
        match = next(iter(location.rglob(Path(image_file).name)), None) if location.is_dir() else None
        return match.read_bytes() if match else None
    except Exception:
        return None


def create_review_contact_sheet(rows: list[dict]) -> None:
    """Make a side-by-side source/enhanced visual index for the 16 unique packages."""
    tile_w, tile_h, columns = 640, 300, 2
    packages = [row for row in rows if row.get("artifact_type") == "hotspot_package" and row.get("image_file")]
    if not packages:
        return
    canvas = Image.new("RGB", (columns * tile_w, ((len(packages) + columns - 1) // columns) * tile_h), "#eef2f6")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    for index, row in enumerate(packages):
        x = (index % columns) * tile_w
        y = (index // columns) * tile_h
        draw.rectangle((x + 4, y + 4, x + tile_w - 4, y + tile_h - 4), fill="white", outline="#9aa8b8", width=1)
        draw.text((x + 10, y + 9), f"{row['model']} | {row['package']} | {row['hotspot_occurrences']} hotspot rows", fill="#142238", font=font)
        pkg_root = ROOT / Path(row["source_location"])
        model_dir = ROOT / row["model"]
        enhanced = get_package_image(ROOT, row["source_location"], row["image_file"])
        source = None
        source_pages = []
        metadata_items = []
        if pkg_root.is_file():
            try:
                with zipfile.ZipFile(pkg_root) as archive:
                    metadata_items = [(n, archive.read(n)) for n in archive.namelist() if n.lower().endswith(".json")]
            except Exception:
                pass
        elif pkg_root.is_dir():
            metadata_items = [(p.relative_to(pkg_root).as_posix(), p.read_bytes()) for p in pkg_root.rglob("*.json")]
        preferred_metadata = sorted(metadata_items, key=lambda item: ("hotspot" not in Path(item[0]).name.lower() and Path(item[0]).name.lower() != "manifest.json", item[0].count("/")))
        for _, metadata in preferred_metadata:
            obj = load_json_bytes(metadata)
            if not isinstance(obj, dict) or not find_hotspots(obj):
                continue
            direct = obj.get("source_page")
            if isinstance(direct, int):
                source_pages = [direct]
                break
            values = {h.get("source_page") for h in find_hotspots(obj) if isinstance(h.get("source_page"), int)}
            if values:
                source_pages = sorted(values)
                break
            scope = str(obj.get("scope", ""))
            match = re.search(r"pages?\s+(\d+)\s*[-–]\s*(\d+)", scope, re.I)
            if match:
                source_pages = list(range(int(match.group(1)), int(match.group(2)) + 1))
                break
        if pkg_root.is_file():
            try:
                with zipfile.ZipFile(pkg_root) as archive:
                    candidates = [n for n in archive.namelist() if "source" in Path(n).name.lower() and Path(n).suffix.lower() in {".png", ".webp", ".jpg", ".jpeg"}]
                    if candidates:
                        source = archive.read(sorted(candidates, key=lambda n: (any(f"page{p}" not in n.lower() for p in source_pages) if source_pages else "page1" not in n.lower(), n))[0])
            except Exception:
                pass
        if source is None:
            source_candidates = []
            if source_pages:
                for page_no in source_pages:
                    source_candidates.extend(sorted((model_dir / "diagram-pages").glob(f"*source-page-{page_no:03d}.*")))
            else:
                source_candidates = sorted((model_dir / "diagram-pages").glob("*source-page-001.*"))
            if source_candidates:
                if len(source_candidates) == 1:
                    source = source_candidates[0].read_bytes()
                else:
                    thumbs = []
                    for candidate in source_candidates:
                        with Image.open(candidate) as im:
                            thumbs.append(ImageOps.contain(im.convert("RGB"), (panel_w if 'panel_w' in locals() else 295, 100)))
                    source_montage = Image.new("RGB", (300, 210), "white")
                    for sidx, thumb in enumerate(thumbs[:4]):
                        source_montage.paste(thumb, ((sidx % 2) * 150 + (150 - thumb.width) // 2, (sidx // 2) * 105 + (105 - thumb.height) // 2))
                    from io import BytesIO
                    buffer = BytesIO()
                    source_montage.save(buffer, format="PNG")
                    source = buffer.getvalue()
        panel_w, panel_h = (tile_w - 30) // 2, tile_h - 55
        for panel, (label, data) in enumerate((("SOURCE", source), ("PACKAGE IMAGE", enhanced))):
            px = x + 10 + panel * (panel_w + 10)
            py = y + 30
            draw.text((px, py), label, fill="#526174", font=font)
            py += 14
            if not data:
                draw.text((px + 8, py + 8), "image unavailable", fill="#a01818", font=font)
                continue
            try:
                from io import BytesIO
                with Image.open(BytesIO(data)) as im:
                    thumb = ImageOps.contain(im.convert("RGB"), (panel_w, panel_h - 20))
                canvas.paste(thumb, (px + (panel_w - thumb.width) // 2, py + (panel_h - 20 - thumb.height) // 2))
            except Exception:
                draw.text((px + 8, py + 8), "unreadable image", fill="#a01818", font=font)
    canvas.save(OUT / "tapetech-enhanced-package-visual-review.jpg", quality=88, optimize=True)


def main() -> None:
    package_rows: list[dict] = []
    occurrence_rows: list[dict] = []
    inventory_rows: list[dict] = []
    zip_rows: list[dict] = []
    config_rows: list[dict] = []
    seen_hotspot_hash: set[tuple[str, str]] = set()

    for model_dir in MODELS:
        model = model_dir.name
        for folder in sorted(model_dir.rglob("*")):
            if folder.is_dir() and folder.parent.name == "generated-packages":
                items = [(p.relative_to(folder).as_posix(), p.read_bytes()) for p in folder.rglob("*") if p.is_file()]
                # Complete review bundles are aggregates, not new callout packages.
                is_aggregate = "complete-review-assets" in folder.name.lower() or "complete" in folder.name.lower()
                primary = primary_hotspot_json(items)
                if primary and not is_aggregate:
                    report, occ = inspect_package(model, folder.name, str(folder.relative_to(ROOT)), items)
                    identity = (model, report["package_json_sha256"])
                    if identity in seen_hotspot_hash:
                        report["artifact_type"] = "duplicate_package_copy"
                    else:
                        seen_hotspot_hash.add(identity)
                        occurrence_rows.extend(occ)
                    package_rows.append(report)
                    inventory_rows.append({"model": model, "artifact_type": "generated_package_folder", "location": str(folder.relative_to(ROOT)), "files": len(items), "sha256": ""})

        for zip_path in sorted(model_dir.rglob("*.zip")):
            digest = sha256(zip_path.read_bytes())
            try:
                with zipfile.ZipFile(zip_path) as archive:
                    bad_member = archive.testzip()
                    infos = [i for i in archive.infolist() if not i.is_dir()]
                    items = [(i.filename, archive.read(i)) for i in infos]
                    state = "crc_ok" if bad_member is None else f"crc_error:{bad_member}"
                    primary = primary_hotspot_json(items)
                    is_aggregate = "complete-review-assets" in zip_path.name.lower() or "complete" in zip_path.name.lower()
                    if primary and not is_aggregate:
                        report, occ = inspect_package(model, zip_path.stem, str(zip_path.relative_to(ROOT)), items, state)
                        identity = (model, report["package_json_sha256"])
                        if identity in seen_hotspot_hash:
                            report["artifact_type"] = "duplicate_package_copy"
                        else:
                            seen_hotspot_hash.add(identity)
                            occurrence_rows.extend(occ)
                        package_rows.append(report)
                    else:
                        state = state + (";aggregate_bundle" if is_aggregate else ";no_primary_hotspot_json")
                    zip_rows.append({"model": model, "zip": str(zip_path.relative_to(ROOT)), "sha256": digest,
                                     "files": len(infos), "bytes": zip_path.stat().st_size, "status": state,
                                     "embedded_hotspot_json": bool(primary), "aggregate_bundle": is_aggregate})
                    inventory_rows.append({"model": model, "artifact_type": "zip", "location": str(zip_path.relative_to(ROOT)), "files": len(infos), "sha256": digest})
            except Exception as exc:
                zip_rows.append({"model": model, "zip": str(zip_path.relative_to(ROOT)), "sha256": digest,
                                 "files": "", "bytes": zip_path.stat().st_size, "status": f"unreadable:{type(exc).__name__}:{exc}",
                                 "embedded_hotspot_json": False, "aggregate_bundle": False})

        for config in sorted(model_dir.rglob("schematic_data.json")):
            obj = load_json(config)
            if not isinstance(obj, dict):
                continue
            rel = str(config.relative_to(ROOT))
            # Keep each architecture/configuration variant visible, without merging alternatives.
            hs = find_hotspots(obj)
            parts = obj.get("parts_catalog", [])
            pages = ((obj.get("diagram") or {}).get("pages") or []) if isinstance(obj.get("diagram"), dict) else []
            images = []
            missing_images = []
            for page in pages:
                image = page.get("image", {})
                src = image.get("src") if isinstance(image, dict) else ""
                images.append(src)
                if src and not (config.parent / Path(src)).is_file():
                    missing_images.append(src)
            rel_lower = rel.lower()
            if "source-pdf-derived" in rel_lower:
                draft_class = "source-pdf-derived"
            elif "manual-source-visual-review" in rel_lower:
                draft_class = "manual-source-visual-review"
            elif "review-candidates" in rel_lower:
                draft_class = "isolated-review-candidate"
            elif "corrected-review" in rel_lower:
                draft_class = "corrected-review"
            elif "columbia-style-review" in rel_lower:
                draft_class = "columbia-style-review-copy"
            else:
                draft_class = "other-staging-variant"
            config_rows.append({"model": model, "config_location": rel, "sha256": sha256(config.read_bytes()),
                                "schema_version": obj.get("schema_version", ""), "hotspot_occurrences": len(hs),
                                "parts_catalog_entries": len(parts) if isinstance(parts, list) else 0,
                                "pages": len(pages), "image_refs": ";".join(images),
                                "missing_local_image_refs": ";".join(missing_images),
                                "draft_class": draft_class})

    # Loose assets: inventory all image and PDF assets not already contained in package folders/zips.
    for model_dir in MODELS:
        for path in sorted(model_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".png", ".webp", ".pdf"}:
                continue
            if "generated-packages" in path.parts or "generated-package-zips" in path.parts:
                continue
            data = path.read_bytes()
            row = {"model": model_dir.name, "artifact_type": "loose_image_or_pdf", "location": str(path.relative_to(ROOT)),
                   "files": 1, "sha256": sha256(data)}
            if path.suffix.lower() != ".pdf":
                fmt, w, h = image_info(data)
                row.update({"media_format": fmt, "width": w, "height": h})
            inventory_rows.append(row)

    def write_csv(name: str, rows: list[dict]) -> None:
        keys = list(dict.fromkeys(k for row in rows for k in row.keys()))
        with (OUT / name).open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)

    write_csv("tapetech-enhanced-package-reaudit.csv", package_rows)
    write_csv("tapetech-enhanced-package-hotspot-occurrences.csv", occurrence_rows)
    write_csv("tapetech-enhanced-package-file-inventory.csv", inventory_rows)
    write_csv("tapetech-enhanced-package-zip-integrity.csv", zip_rows)
    write_csv("tapetech-enhanced-dtb-config-variants.csv", config_rows)
    model_summary_rows = []
    for model in [p.name for p in MODELS]:
        matching = [r for r in package_rows if r["model"] == model and r["artifact_type"] == "hotspot_package"]
        configs = [r for r in config_rows if r["model"] == model]
        model_summary_rows.append({
            "model": model,
            "unique_hotspot_packages": len(matching),
            "package_hotspot_occurrences": sum(int(r["hotspot_occurrences"] or 0) for r in matching),
            "generated_zip_archives": sum(r["model"] == model for r in zip_rows),
            "dtb_config_variants": len(configs),
            "source_pdf_derived_variants": sum(r["draft_class"] == "source-pdf-derived" for r in configs),
            "source_pdf_derived_hotspot_rows": sum(int(r["hotspot_occurrences"] or 0) for r in configs if r["draft_class"] == "source-pdf-derived"),
            "manual_source_visual_variants": sum(r["draft_class"] == "manual-source-visual-review" for r in configs),
            "isolated_review_variants": sum(r["draft_class"] == "isolated-review-candidate" for r in configs),
            "missing_staged_image_refs": sum(len([x for x in str(r["missing_local_image_refs"]).split(";") if x]) for r in configs),
        })
    write_csv("tapetech-enhanced-package-model-summary.csv", model_summary_rows)
    create_review_contact_sheet(package_rows)

    by_model = {}
    for model in [p.name for p in MODELS]:
        candidates = [r for r in package_rows if r["model"] == model and r["artifact_type"] == "hotspot_package"]
        by_model[model] = {
            "package_artifacts": len([r for r in package_rows if r["model"] == model]),
            "unique_hotspot_packages": len(candidates),
            "candidate_hotspot_occurrences": sum(int(r["hotspot_occurrences"] or 0) for r in candidates),
            "verified_mappings_declared": sum(int(r["verified_mappings_declared"] or 0) for r in candidates if str(r["verified_mappings_declared"]).isdigit()),
            "zip_archives": len([r for r in zip_rows if r["model"] == model]),
            "dtb_config_variants": len([r for r in config_rows if r["model"] == model]),
        }
    summary = {
        "audit_version": 1,
        "audit_scope": "All current files under enhanced-tapetech-library, including generated-package folders, every nested ZIP, loose package/source images, PDFs, and all schematic_data.json draft variants.",
        "library_root": str(ROOT),
        "models": len(MODELS),
        "package_artifact_rows": len(package_rows),
        "unique_hotspot_package_payloads": sum(1 for r in package_rows if r["artifact_type"] == "hotspot_package"),
        "duplicate_package_copy_rows": sum(1 for r in package_rows if r["artifact_type"] == "duplicate_package_copy"),
        "unique_package_hotspot_occurrences": sum(int(r["hotspot_occurrences"] or 0) for r in package_rows if r["artifact_type"] == "hotspot_package"),
        "zip_archives": len(zip_rows),
        "zip_integrity_failures": sum(1 for r in zip_rows if not str(r["status"]).startswith("crc_ok")),
        "dtb_config_variants": len(config_rows),
        "dtb_config_hotspot_occurrences_with_repeated_variants": sum(int(r["hotspot_occurrences"] or 0) for r in config_rows),
        "source_pdf_derived_config_count": sum(r["draft_class"] == "source-pdf-derived" for r in config_rows),
        "source_pdf_derived_hotspot_occurrences": sum(int(r["hotspot_occurrences"] or 0) for r in config_rows if r["draft_class"] == "source-pdf-derived"),
        "manual_source_visual_review_config_count": sum(r["draft_class"] == "manual-source-visual-review" for r in config_rows),
        "isolated_review_candidate_config_count": sum(r["draft_class"] == "isolated-review-candidate" for r in config_rows),
        "missing_staged_image_refs": sum(1 for r in config_rows if r["missing_local_image_refs"]),
        "loose_and_package_file_inventory_rows": len(inventory_rows),
        "by_model": by_model,
        "limitations": [
            "Counts and hashes are machine-derived from current local files; archive/manifest claims are not treated as approval.",
            "Leader-to-component correctness, tight trace quality, source identity, exact catalog resolution, and fitment require source/visual review.",
            "Repeated files in aggregate ZIPs and alternate DTB draft variants are inventoried separately but are not added to unique package occurrence totals.",
        ],
    }
    (OUT / "tapetech-enhanced-package-reaudit.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("models", "package_artifact_rows", "unique_hotspot_package_payloads", "duplicate_package_copy_rows", "unique_package_hotspot_occurrences", "zip_archives", "zip_integrity_failures", "dtb_config_variants", "dtb_config_hotspot_occurrences_with_repeated_variants")}, indent=2))


if __name__ == "__main__":
    main()
