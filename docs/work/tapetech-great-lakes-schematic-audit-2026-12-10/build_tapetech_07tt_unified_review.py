#!/usr/bin/env python3
"""Build a review-only 07TT unified-image hotspot draft from OCR/source evidence.

The existing generated package is preserved. This converter accepts only OCR
labels that exactly match a part number and description in the linked Great
Lakes 07TT legend, and derives tight rectangles from OCR text bounds. Component
leader mapping, catalog product resolution, and fitment remain unverified.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import fitz
from PIL import Image, ImageDraw
from jsonschema import Draft7Validator
import numpy as np

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "enhanced-tapetech-library/07TT"
REVIEW = MODEL / "dtb-config/manual-source-visual-review"
PDF = MODEL / "source/07TT__07TT_SCH_v11.pdf"
PACKAGE_JSON = REVIEW / "package-reference/07TT-page1-3-unified-hotspots.json"
OCR_INPUTS = [REVIEW / "ocr-detection-candidates.json", REVIEW / "ocr-detection-candidates-expanded.json"]
ORIGINAL_SOURCE_PNG = REVIEW / "assets/07TT-page1-3-unified.png"
CORRECTED_REVIEW_MODE = "--corrected-review" in sys.argv
SOURCE_PNG = (REVIEW / "assets/07TT-page1-3-unified-corrected-label-review.png"
              if CORRECTED_REVIEW_MODE else ORIGINAL_SOURCE_PNG)
IMAGE_OUT = REVIEW / ("assets/corrected-review-page-01.webp" if CORRECTED_REVIEW_MODE else "assets/page-01.webp")
JSON_OUT = REVIEW / ("schematic_data-corrected-review.json" if CORRECTED_REVIEW_MODE else "schematic_data.json")
TRACE_OUT = REVIEW / ("unified-label-traces-corrected-review.csv" if CORRECTED_REVIEW_MODE else "unified-label-traces.csv")
MANUAL_TRACE_INPUT = REVIEW / ("manual-unified-label-traces-corrected-review.csv" if CORRECTED_REVIEW_MODE else "manual-unified-label-traces.csv")
REGISTER_OUT = REVIEW / ("unified-package-identity-audit-corrected-review.csv" if CORRECTED_REVIEW_MODE else "unified-package-identity-audit.csv")
SOURCE_COVERAGE_OUT = REVIEW / ("source-to-unified-callout-coverage-corrected-review.csv" if CORRECTED_REVIEW_MODE else "source-to-unified-callout-coverage.csv")
SOURCE_OCR_INPUT = REVIEW / "source-drawing-ocr-candidates.json"
DISCREPANCY_INPUT = REVIEW / "unified-artwork-discrepancies.csv"
REPORT_OUT = REVIEW / ("unified-review-corrected-report.json" if CORRECTED_REVIEW_MODE else "unified-review-report.json")
OVERLAY_OUT = REVIEW / ("unified-hotspot-overlay-corrected-review.png" if CORRECTED_REVIEW_MODE else "unified-hotspot-overlay-review.png")
MPN_RE = re.compile(r"^\d{6}[A-Z]?$")
MIN_CONFIDENCE = 0.75
PADDING_PX = 0.5


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_mpn(value: str) -> str:
    return re.sub(r"[^0-9A-Z]", "", value.upper())


def read_legend() -> dict[str, dict[str, object]]:
    doc = fitz.open(PDF)
    result: dict[str, dict[str, object]] = {}
    for page_index in range(4, min(10, len(doc))):
        lines = [line.strip() for line in doc[page_index].get_text("text").splitlines() if line.strip()]
        for index, line in enumerate(lines):
            if not MPN_RE.fullmatch(line):
                continue
            description: list[str] = []
            quantity = None
            for following in lines[index + 1 :]:
                if MPN_RE.fullmatch(following):
                    break
                if quantity is None and following.isdigit():
                    quantity = int(following)
                    break
                description.append(following)
            if quantity is None or not description:
                continue
            record = {"name": " ".join(description), "quantity": quantity, "legend_page": page_index + 1}
            previous = result.get(line)
            if previous and previous != record:
                raise ValueError(f"Conflicting source legend rows for {line}: {previous} / {record}")
            result[line] = record
    if not result:
        raise ValueError("No part rows were parsed from Great Lakes 07TT legend pages 5-10")
    return result


def box_iou(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    intersection = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    if not intersection:
        return 0.0
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return intersection / (area_a + area_b - intersection)


def collect_exact_detections(legend: dict[str, dict[str, object]]) -> list[dict[str, object]]:
    candidates: list[dict[str, object]] = []
    for path in OCR_INPUTS:
        for run in json.loads(path.read_text(encoding="utf-8")):
            scale = float(run["scale"])
            for detection in run["detections"]:
                mpn = clean_mpn(detection["text"])
                confidence = float(detection["confidence"])
                if mpn not in legend or confidence < MIN_CONFIDENCE:
                    continue
                points = [(float(p[0]) / scale, float(p[1]) / scale) for p in detection["box"]]
                candidates.append({
                    "mpn": mpn,
                    "confidence": confidence,
                    "box": (min(x for x, _ in points), min(y for _, y in points),
                            max(x for x, _ in points), max(y for _, y in points)),
                    "recognized_text": detection["text"],
                    "ocr_file": path.name,
                    "ocr_scale": scale,
                    "trace_method": "ocr_candidate",
                })
    # Manually traced labels are accepted only when their visible text is
    # independently checked against the linked Great Lakes legend. These
    # coordinates are measured on the unified output image itself.
    if MANUAL_TRACE_INPUT.exists():
        with MANUAL_TRACE_INPUT.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                mpn = clean_mpn(row["printed_mpn"])
                if mpn not in legend:
                    raise ValueError(f"Manual trace MPN {mpn} is absent from the linked source legend")
                box = tuple(float(row[key]) for key in ("x0", "y0", "x1", "y1"))
                if not (0 <= box[0] < box[2] <= 1448 and 0 <= box[1] < box[3] <= 1086):
                    raise ValueError(f"Manual trace bounds are outside the unified image for {mpn}: {box}")
                candidates.append({
                    "mpn": mpn,
                    "confidence": 1.0,
                    "box": box,
                    "recognized_text": row["printed_mpn"],
                    "ocr_file": MANUAL_TRACE_INPUT.name,
                    "ocr_scale": 1.0,
                    "trace_method": "manual_visual_trace; exact legend identity checked",
                })
    # Merge the same printed label detected by multiple OCR scale/contrast runs.
    # Repeated part numbers at different positions remain distinct occurrences.
    clusters: list[list[dict[str, object]]] = []
    for candidate in sorted(candidates, key=lambda row: (row["trace_method"].startswith("manual"),
                                                         float(row["confidence"])), reverse=True):
        match = next((cluster for cluster in clusters
                      if cluster[0]["mpn"] == candidate["mpn"]
                      and box_iou(cluster[0]["box"], candidate["box"]) >= 0.30), None)
        if match is None:
            clusters.append([candidate])
        else:
            match.append(candidate)
    return [cluster[0] for cluster in clusters]


def tighten_text_bounds(gray: np.ndarray, box: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    """Trim OCR whitespace to the dark printed glyphs inside its OCR region."""
    x0, y0, x1, y1 = box
    left, top = max(0, int(x0)), max(0, int(y0))
    right, bottom = min(gray.shape[1], int(np.ceil(x1))), min(gray.shape[0], int(np.ceil(y1)))
    crop = gray[top:bottom, left:right]
    if crop.size == 0:
        raise ValueError(f"Empty OCR crop for label bounds {box}")
    dark = crop < 150
    row_counts = dark.sum(axis=1)
    threshold = max(3, int(round(crop.shape[1] * 0.045)))
    active = row_counts >= threshold
    runs: list[tuple[int, int]] = []
    start = None
    for index, is_active in enumerate(active.tolist() + [False]):
        if is_active and start is None:
            start = index
        elif not is_active and start is not None:
            if index - start >= 5:
                runs.append((start, index))
            start = None
    if not runs:
        raise ValueError(f"Could not isolate printed glyph rows within OCR bounds {box}")
    center_y = (y0 + y1) / 2
    run_start, run_end = min(runs, key=lambda run: (abs((top + (run[0] + run[1]) / 2) - center_y),
                                                      -int(row_counts[run[0]:run[1]].sum())))
    glyph = dark[run_start:run_end]
    column_counts = glyph.sum(axis=0)
    columns = np.flatnonzero(column_counts >= 2)
    if not len(columns):
        raise ValueError(f"Could not isolate printed glyph columns within OCR bounds {box}")
    tight = (left + float(columns[0]) - PADDING_PX,
             top + float(run_start) - PADDING_PX,
             left + float(columns[-1] + 1) + PADDING_PX,
             top + float(run_end) + PADDING_PX)
    if not (48 <= tight[2] - tight[0] <= 120 and 12 <= tight[3] - tight[1] <= 28):
        raise ValueError(f"Unexpected tightened glyph dimensions {(tight[2]-tight[0], tight[3]-tight[1])} for {box}")
    return tight


def main() -> None:
    legend = read_legend()
    image = Image.open(SOURCE_PNG).convert("RGB")
    if image.size != (1448, 1086):
        raise ValueError(f"Unexpected unified image dimensions: {image.size}")
    IMAGE_OUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(IMAGE_OUT, "WEBP", lossless=True, method=6)
    width, height = image.size
    gray = np.asarray(image.convert("L"))

    package = json.loads(PACKAGE_JSON.read_text(encoding="utf-8"))
    package_rows = package["hotspots"]
    package_mpn_counts = Counter(str(row["part"]) for row in package_rows)
    supported_package_ids = set(package_mpn_counts) & set(legend)
    unsupported_package_ids = set(package_mpn_counts) - set(legend)

    detections = collect_exact_detections(legend)
    hotspots: list[dict[str, object]] = []
    trace_rows: list[dict[str, object]] = []
    part_mpns = sorted({str(row["mpn"]) for row in detections})
    parts = [{
        "part_id": f"part-07tt-{mpn.lower()}",
        "display_id": mpn,
        "name": str(legend[mpn]["name"]),
        "sku": mpn,
        "quantity": legend[mpn]["quantity"],
        "notes": f"MPN, description, and listed quantity transcribed from Great Lakes 07TT PDF legend page {legend[mpn]['legend_page']}; exact storefront product and fitment not verified.",
    } for mpn in part_mpns]
    part_ids = {part["display_id"]: part["part_id"] for part in parts}
    for index, detection in enumerate(sorted(detections, key=lambda row: (row["box"][1], row["box"][0])), 1):
        mpn = str(detection["mpn"])
        ocr_x0, ocr_y0, ocr_x1, ocr_y1 = detection["box"]
        x0, y0, x1, y1 = tighten_text_bounds(gray, detection["box"])
        x0 = max(0.0, float(x0))
        y0 = max(0.0, float(y0))
        x1 = min(float(width), float(x1))
        y1 = min(float(height), float(y1))
        x, y, w, h = x0, y0, x1 - x0, y1 - y0
        hotspot_id = f"callout-07tt-unified-{index:03d}"
        hotspots.append({
            "hotspot_id": hotspot_id,
            "part_ref": part_ids[mpn],
            "page": 1,
            "shape": {"type": "rect", "x_px": round(x, 3), "y_px": round(y, 3),
                      "width_px": round(w, 3), "height_px": round(h, 3)},
            "normalized": {"x_pct": x / width * 100, "y_pct": y / height * 100,
                           "width_pct": w / width * 100, "height_pct": h / height * 100},
        })
        trace_rows.append({
            "hotspot_id": hotspot_id,
            "printed_mpn": mpn,
            "legend_description": legend[mpn]["name"],
            "legend_quantity": legend[mpn]["quantity"],
            "legend_page": legend[mpn]["legend_page"],
            "ocr_text": detection["recognized_text"],
            "ocr_confidence": round(float(detection["confidence"]), 5),
            "ocr_evidence_file": detection["ocr_file"],
            "ocr_scale": detection["ocr_scale"],
            "ocr_bounds_px": json.dumps({"x": round(float(ocr_x0), 3), "y": round(float(ocr_y0), 3),
                                           "width": round(float(ocr_x1-ocr_x0), 3), "height": round(float(ocr_y1-ocr_y0), 3)}),
            "hotspot_bounds_px": json.dumps({"x": round(x, 3), "y": round(y, 3),
                                               "width": round(w, 3), "height": round(h, 3)}),
            "verification_status": ("exact_source_legend_mpn; manual visual label trace; leader endpoint/catalog link/fitment pending"
                                    if str(detection["trace_method"]).startswith("manual")
                                    else "exact_source_legend_mpn; OCR label bounds; visual overlay review; leader endpoint/catalog link/fitment pending"),
            "trace_method": str(detection["trace_method"]),
        })

    document = {
        "schema_version": "2.0",
        "diagram": {
            "id": "tapetech-07tt-unified-review",
            "title": ("TapeTech 07TT Corrected Unified Pages 1-3 Review" if CORRECTED_REVIEW_MODE else "TapeTech 07TT Unified Pages 1-3 Schematic Review"),
            "description": ("Review-only copy with five source-confirmed callout text corrections. Hotspots include source-legend-checked labels; remaining label extraction, leader endpoints, catalog links, and fitment are unresolved." if CORRECTED_REVIEW_MODE else "Review-only derivative of the saved unified 07TT pages 1-3 package. Hotspots include only OCR labels that exactly match a part number in the linked Great Lakes legend. The remaining package labels are unresolved and omitted from this partial draft."),
            "pages": [{
                "page": 1,
                "image": {"src": ("assets/corrected-review-page-01.webp" if CORRECTED_REVIEW_MODE else "assets/page-01.webp"), "natural_width": width, "natural_height": height},
                "coordinate_space": {"origin": "top-left", "x_axis": "right", "y_axis": "down", "unit": "px"},
            }],
        },
        "parts_catalog": parts,
        "hotspots": hotspots,
        "ui_defaults": {"shape_render": "rect", "show_labels": False,
                        "hotspot_style": "outline", "tap_target_min_px": 24},
        "validation": {"require_unique_hotspot_id": True, "require_part_ref_exists": True,
                        "clamp_hotspots_to_page_bounds": False, "normalized_is_derived_from_px": True},
    }
    schema = json.loads((ROOT.parents[2] / "frontend/public/brands/schematic_data.schema.json").resolve().read_text(encoding="utf-8"))
    errors = list(Draft7Validator(schema).iter_errors(document))
    if errors:
        raise ValueError("DTB v2 schema validation failed: " + "; ".join(e.message for e in errors))
    JSON_OUT.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Auditable overlay: green rectangles are exact MPNs also present in the
    # linked source legend; no guessed leader targets are drawn or implied.
    overlay = Image.open(IMAGE_OUT).convert("RGB")
    draw = ImageDraw.Draw(overlay)
    for index, hotspot in enumerate(hotspots, 1):
        s = hotspot["shape"]
        x, y, w, h = (float(s[key]) for key in ("x_px", "y_px", "width_px", "height_px"))
        draw.rectangle((round(x), round(y), round(x + w), round(y + h)), outline=(0, 160, 40), width=2)
        draw.text((round(x), max(0, round(y - 12))), str(index), fill=(0, 140, 30),
                  stroke_width=1, stroke_fill="white")
    overlay.save(OVERLAY_OUT, "PNG", optimize=True)

    with TRACE_OUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(trace_rows[0]))
        writer.writeheader()
        writer.writerows(trace_rows)
    audit_rows = []
    accepted_by_mpn = Counter(str(row["mpn"]) for row in detections)
    untraced_source_supported_ids = sorted(mpn for mpn in supported_package_ids if accepted_by_mpn[mpn] == 0)
    for mpn, occurrence_count in sorted(package_mpn_counts.items()):
        audit_rows.append({
            "package_mpn": mpn,
            "package_occurrences": occurrence_count,
            "exact_source_legend_identity": mpn in legend,
            "source_legend_description": legend.get(mpn, {}).get("name", ""),
            "source_legend_page": legend.get(mpn, {}).get("legend_page", ""),
            "accepted_unified_ocr_occurrences": accepted_by_mpn[mpn],
            "disposition": (("source_identity_supported; one or more review occurrence boxes present" if accepted_by_mpn[mpn]
                             else "source_identity_supported; no unified occurrence traced yet; do not publish") if mpn in legend
                            else "no exact part-number match in linked Great Lakes 07TT legend; do not publish"),
        })
    with REGISTER_OUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(audit_rows[0]))
        writer.writeheader()
        writer.writerows(audit_rows)

    # Reconcile original source-page callouts to the unified image separately
    # from generated-package identities. This makes source omissions visible
    # even when the recovered package never recorded a candidate hotspot.
    source_rows: dict[str, dict[str, object]] = {}
    for source_page in json.loads(SOURCE_OCR_INPUT.read_text(encoding="utf-8")):
        for detection in source_page["detections"]:
            mpn = clean_mpn(detection["text"])
            confidence = float(detection["confidence"])
            if mpn not in legend or confidence < 0.70:
                continue
            entry = source_rows.setdefault(mpn, {"pages": set(), "occurrences": 0, "max_confidence": 0.0})
            entry["pages"].add(int(source_page["source_page"]))
            entry["occurrences"] += 1
            entry["max_confidence"] = max(float(entry["max_confidence"]), confidence)
    with DISCREPANCY_INPUT.open(encoding="utf-8-sig", newline="") as handle:
        discrepancy_rows = list(csv.DictReader(handle))
    discrepancies_by_source = {row["source_pdf_callout_text"]: row for row in discrepancy_rows}
    coverage_rows = []
    for mpn, evidence in sorted(source_rows.items()):
        count = accepted_by_mpn[mpn]
        discrepancy = discrepancies_by_source.get(mpn, {})
        coverage_rows.append({
            "source_mpn": mpn,
            "source_pages_with_exact_legend_label": ";".join(str(page) for page in sorted(evidence["pages"])),
            "source_ocr_occurrences": evidence["occurrences"],
            "source_ocr_max_confidence": round(float(evidence["max_confidence"]), 4),
            "legend_description": legend[mpn]["name"],
            "legend_page": legend[mpn]["legend_page"],
            "unified_hotspot_occurrences": count,
            "unified_image_printed_label_candidate": discrepancy.get("unified_artwork_text", ""),
            "artwork_discrepancy_status": discrepancy.get("disposition", "no recorded text discrepancy"),
            "coverage_status": ("source-supported callout has no unified hotspot; inspect label/artwork before mapping" if not count
                                else "unified hotspot count is below source-page OCR occurrence count; trace remaining occurrences" if count < int(evidence["occurrences"])
                                else "source OCR occurrence count covered by unified hotspots; leader/product/fitment review pending"),
        })
    with SOURCE_COVERAGE_OUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(coverage_rows[0]))
        writer.writeheader()
        writer.writerows(coverage_rows)

    report = {
        "model": "07TT",
        "source_pdf": "source/07TT__07TT_SCH_v11.pdf",
        "source_pdf_sha256": sha256(PDF),
        "unified_package_image_sha256": sha256(ORIGINAL_SOURCE_PNG),
        "review_artwork_source_sha256": sha256(SOURCE_PNG),
        "corrected_review_artwork": CORRECTED_REVIEW_MODE,
        "review_image_sha256": sha256(IMAGE_OUT),
        "source_legend_pages": "5-10",
        "source_legend_part_identities_parsed": len(legend),
        "source_supported_callout_identities_on_pages_1_to_3_ocr_review": len(source_rows),
        "source_supported_callout_identities_without_unified_hotspot": sum(1 for row in coverage_rows if row["unified_hotspot_occurrences"] == 0),
        "source_page_callout_occurrences_from_exact_legend_ocr": sum(int(row["source_ocr_occurrences"]) for row in coverage_rows),
        "unified_hotspot_occurrences_linked_to_source_page_ids": sum(int(row["unified_hotspot_occurrences"]) for row in coverage_rows),
        "estimated_source_occurrence_deficit_for_followup": sum(max(0, int(row["source_ocr_occurrences"]) - int(row["unified_hotspot_occurrences"])) for row in coverage_rows),
        "source_occurrence_deficit_is_estimated_from_ocr_not_independent_visual_count": True,
        "source_to_unified_coverage_register": SOURCE_COVERAGE_OUT.name,
        "saved_unified_package_occurrences": len(package_rows),
        "saved_unified_package_unique_mpn_labels": len(package_mpn_counts),
        "saved_package_mpn_identities_without_exact_legend_match": len(unsupported_package_ids),
        "saved_package_mpn_identities_with_exact_legend_match": len(supported_package_ids),
        "untraced_source_supported_package_mpn_identities": untraced_source_supported_ids,
        "tightly_boxed_ocr_occurrences_with_exact_legend_mpn": len(hotspots),
        "tightly_boxed_unique_source_mpn_identities": len(parts),
        "ocr_confidence_floor": MIN_CONFIDENCE,
        "manual_visual_trace_occurrences": sum(row["trace_method"].startswith("manual") for row in detections),
        "known_unified_artwork_discrepancy_register": "unified-artwork-discrepancies.csv",
        "catalog_evidence_register": ("corrected-label-source-catalog-evidence.csv" if CORRECTED_REVIEW_MODE else None),
        "confirmed_source_artwork_label_errors": sum(row["disposition"].startswith("confirmed") for row in discrepancy_rows),
        "confirmed_label_errors_corrected_in_review_copy": sum("corrected in review copy" in row["disposition"] for row in discrepancy_rows),
        "confirmed_label_errors_unfixed_in_this_artwork": sum(
            row["disposition"].startswith("confirmed") and
            (not CORRECTED_REVIEW_MODE or "corrected in review copy" not in row["disposition"])
            for row in discrepancy_rows
        ),
        "candidate_unresolved_artwork_mismatches_requiring_leader_confirmation": sum(row["disposition"].startswith("candidate") for row in discrepancy_rows),
        "hotspot_padding_px": PADDING_PX,
        "schema_valid": True,
        "leader_targets_verified": False,
        "all_unified_callouts_traced": False,
        "catalog_product_links_verified": False,
        "fitment_verified": False,
        "independent_review_complete": False,
        "production_approved": False,
        "production_mutations": 0,
        "review_status": "partial precision review; only exact legend identities accepted; remaining label extraction and all leader/product/fitment verification are pending",
    }
    REPORT_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"hotspot_occurrences": len(hotspots), "unique_source_parts": len(parts),
                      "package_occurrences": len(package_rows),
                      "package_mpn_identities_without_exact_legend_match": len(unsupported_package_ids),
                      "schema_valid": True, "staging_or_production_mutations": 0}, indent=2))


if __name__ == "__main__":
    main()
