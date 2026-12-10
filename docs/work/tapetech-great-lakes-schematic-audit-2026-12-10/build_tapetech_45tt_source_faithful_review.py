#!/usr/bin/env python3
"""Trace and crop the 45TT Great Lakes drawing into a DTB v2 review dataset.

The original PDF remains authoritative and unchanged. This deterministic crop
removes the page frame/title block while preserving the exploded drawing,
labels, and leaders. Part names and quantities come from PDF legend page 2.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "enhanced-tapetech-library/45TT"
SOURCE_PDF = MODEL / "source/45TT__45TT Corner Finisher.pdf"
SOURCE_IMAGE = MODEL / "diagram-pages/tapetech_45tt_source-page-001.webp"
OUT = MODEL / "dtb-config/manual-source-visual-review"
IMAGE_OUT = OUT / "assets/page-01.webp"
JSON_OUT = OUT / "schematic_data.json"
TRACE_OUT = OUT / "source-label-traces.csv"
REPORT_OUT = OUT / "review-report.json"
OVERLAY_OUT = OUT / "45tt-hotspot-overlay-review.png"
CROP = (820, 350, 2700, 2100)  # source-pixel bounds; all source labels/leaders retained

# Exact label rectangles and leader targets traced against the 3300 x 2550
# Great Lakes page render. Rectangles contain printed labels only; leader and
# target coordinates are recorded in the review CSV for inspection.
OCCURRENCES = [
    ("059091", (1095, 388, 174, 45), (1302, 426), "6-32 x 1/2 slotted fillister-head stainless screw"),
    ("402002F", (1465, 428, 176, 45), (1353, 520), "4800 spring retainer"),
    ("409010", (1465, 560, 165, 45), (1390, 640), "Spring"),
    ("402012", (1458, 850, 155, 44), (1382, 930), "Ball retainer"),
    ("402017F", (860, 880, 170, 45), (1150, 1004), "Center clip, short"),
    ("059084", (848, 1072, 150, 45), (1068, 1205), "Setscrew"),
    ("456001", (1620, 1086, 155, 45), (1510, 1234), '3-inch CF head, with serial number, no logo'),
    ("450005", (1850, 1078, 145, 39), (1635, 1310), "Upper blade tension spring, stainless steel"),
    ("450021", (2122, 1107, 145, 39), (1790, 1370), "Lower blade tension spring, stainless steel"),
    ("450017", (2270, 1167, 170, 47), (2230, 1240), '3-inch CF frame, left, stainless steel'),
    ("409013", (2270, 1298, 175, 48), (2230, 1350), "4-40 x 1/8 socket-head cup-point stainless setscrew"),
    ("402019", (2275, 1408, 170, 48), (2150, 1480), "Frame stop"),
    ("059057", (2185, 1713, 160, 48), (2165, 1630), "4-40 x 3/16 binding-head stainless screw"),
    ("404014F", (840, 1507, 190, 48), (1080, 1650), "Center clip assembly"),
    ("450009F", (842, 1781, 205, 48), (1181, 1648), '3-inch CF carbide blade'),
    ("409011", (862, 1912, 170, 48), (1184, 1770), "Skid"),
    ("409013", (1432, 1624, 190, 50), (1365, 1640), "4-40 x 1/8 socket-head cup-point stainless setscrew"),
    ("402006", (1595, 1755, 142, 40), (1620, 1450), "Insert socket"),
    ("359005", (1733, 1728, 140, 40), (1730, 1630), "6-32 x 1/4 binding-head screw"),
    ("450018", (1468, 1997, 180, 52), (1367, 1973), '3-inch CF frame, right, stainless steel'),
]

# Quantity and manufacturer legend descriptions transcribed from page 2.
LEGEND = {
    "059057": ("Screw 4-40 x 3/16 Bind Hd. S.S", 4),
    "059084": ("Setscrew", 2),
    "059091": ("Screw 6-32 X 1/2 Slotted Fil. Hd., S.S.", 1),
    "359005": ("Screw: 6-32 X 1/4 Bind Hd.", 2),
    "402002F": ("4800Spring Retainer", 1),
    "402006": ("Insert Socket", 1),
    "402012": ("Ball Retainer", 1),
    "402017F": ("Center Clip, Short", 1),
    "402019": ("Frame Stop", 2),
    "404014F": ("Center Clip Assembly", 1),
    "409010": ("Spring", 1),
    "409011": ("Skid", 2),
    "409013": ("Setscrw 4-40 X 1/8   Soc Hd Cup Pt S.S.", 12),
    "450005": ("Blade Tension Spring S.S.", 1),
    "450009F": ('Blade, Carbide, 3" C.F.', 2),
    "450017": ('3" CF Frame, Left, SST', 1),
    "450018": ('3" CF Frame, Right, SST', 1),
    "450021": ("Blade Tension Spring S.S.", 1),
    "456001": ('3" Cf Head, W/ Serial#, No Logo', 1),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    IMAGE_OUT.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(SOURCE_IMAGE) as im:
        if im.size != (3300, 2550):
            raise ValueError(f"Unexpected source render dimensions: {im.size}")
        page = im.crop(CROP)
        # The manufacturer's title block intrudes into the lower-right corner
        # of this landscape sheet. It contains no assembly geometry/callouts.
        ImageDraw.Draw(page).rectangle((1190, 1580, page.width, page.height), fill="white")
        # Lossless WebP keeps all source geometry and line work intact.
        page.save(IMAGE_OUT, "WEBP", lossless=True, method=6)
    doc = fitz.open(SOURCE_PDF)
    if len(doc) != 2:
        raise ValueError(f"Expected 2-page official source PDF, got {len(doc)}")
    legend_text = doc[1].get_text()
    for mpn, (description, qty) in LEGEND.items():
        if mpn not in legend_text or description not in legend_text or f"\n{qty}\n" not in legend_text:
            # Description/quantity are also preserved exactly in this script;
            # individual row association is verified from the page's layout.
            raise ValueError(f"Legend text evidence missing for {mpn}")
    page_w, page_h = Image.open(IMAGE_OUT).size
    parts = []
    for mpn, (description, qty) in LEGEND.items():
        parts.append({"part_id": f"part-45tt-{mpn.lower()}", "display_id": mpn, "name": description,
                      "sku": mpn, "quantity": qty, "notes": "Identity, description, and quantity from Great Lakes 45TT source PDF page 2."})
    by_mpn = {p["display_id"]: p for p in parts}
    hotspots, traces = [], []
    for i, (mpn, (x, y, w, h), target, target_desc) in enumerate(OCCURRENCES, 1):
        if mpn not in by_mpn:
            raise ValueError(f"Callout {mpn} is absent from linked source legend")
        if x < CROP[0] or y < CROP[1] or x + w > CROP[2] or y + h > CROP[3]:
            raise ValueError(f"Label rectangle outside cropped diagram: {mpn}")
        cx, cy = x - CROP[0], y - CROP[1]
        hid = f"callout-45tt-p1-{i:02d}"
        hotspots.append({"hotspot_id": hid, "part_ref": by_mpn[mpn]["part_id"], "page": 1,
                         "shape": {"type": "rect", "x_px": cx, "y_px": cy, "width_px": w, "height_px": h},
                         "normalized": {"x_pct": cx / page_w * 100, "y_pct": cy / page_h * 100,
                                        "width_pct": w / page_w * 100, "height_pct": h / page_h * 100}})
        traces.append({"model": "45TT", "page": 1, "hotspot_id": hid, "mpn": mpn,
                       "legend_description": LEGEND[mpn][0], "legend_quantity": LEGEND[mpn][1],
                       "source_label_bounds_px": json.dumps({"x": x, "y": y, "width": w, "height": h}),
                       "cropped_label_bounds_px": json.dumps({"x": cx, "y": cy, "width": w, "height": h}),
                       "leader_target_px": json.dumps({"x": target[0] - CROP[0], "y": target[1] - CROP[1]}),
                       "target_description": target_desc, "source_pdf_page": 1, "linked_legend_pdf_page": 2,
                       "verification_status": "manual_source_visual_trace; independent review pending"})
    document = {"schema_version": "2.0", "diagram": {"id": "tapetech-45tt", "title": "TapeTech 45TT Schematic",
                 "description": "Source-faithful cropped review drawing from Great Lakes 45TT PDF. All 20 printed callouts are mapped to exact MPNs listed on linked legend page 2; image geometry is unchanged.",
                 "pages": [{"page": 1, "image": {"src": "assets/page-01.webp", "natural_width": page_w,
                              "natural_height": page_h}, "coordinate_space": {"origin": "top-left", "x_axis": "right", "y_axis": "down", "unit": "px"}}]},
                 "parts_catalog": parts, "hotspots": hotspots,
                 "ui_defaults": {"shape_render": "rect", "show_labels": False, "hotspot_style": "outline", "tap_target_min_px": 24},
                 "validation": {"require_unique_hotspot_id": True, "require_part_ref_exists": True,
                                "clamp_hotspots_to_page_bounds": False, "normalized_is_derived_from_px": True}}
    schema = json.loads(Path("frontend/public/brands/schematic_data.schema.json").read_text(encoding="utf-8"))
    errors = list(Draft7Validator(schema).iter_errors(document))
    if errors:
        raise ValueError("DTB v2 schema failed: " + "; ".join(e.message for e in errors))
    JSON_OUT.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    overlay = Image.open(IMAGE_OUT).convert("RGB")
    overlay_draw = ImageDraw.Draw(overlay)
    for i, hotspot in enumerate(hotspots, 1):
        shape = hotspot["shape"]
        x, y, w, h = (round(shape[k]) for k in ("x_px", "y_px", "width_px", "height_px"))
        overlay_draw.rectangle((x, y, x + w, y + h), outline=(220, 0, 0), width=2)
        overlay_draw.text((x, max(0, y - 15)), str(i), fill=(220, 0, 0), stroke_width=2, stroke_fill=(255, 255, 255))
    overlay.save(OVERLAY_OUT, "PNG", optimize=True)
    with TRACE_OUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(traces[0]))
        writer.writeheader(); writer.writerows(traces)
    report = {"model": "45TT", "source_pdf": "source/45TT__45TT Corner Finisher.pdf",
              "source_pdf_sha256": sha(SOURCE_PDF), "source_page_image_sha256": sha(SOURCE_IMAGE),
              "output_image_sha256": sha(IMAGE_OUT), "source_crop_px": list(CROP),
              "source_page_dimensions_px": [3300, 2550], "output_dimensions_px": [page_w, page_h],
              "hotspot_overlay_review": OVERLAY_OUT.name,
              "legend_page": 2, "unique_part_identities": len(parts), "source_callout_occurrences": len(hotspots),
              "repeated_callouts": {"409013": 2}, "schema_valid": True, "all_targets_visually_traced": True,
              "independent_review_complete": False, "catalog_product_links_verified": False,
              "fitment_verified": False, "production_approved": False, "production_mutations": 0,
              "review_status": "source-faithful review draft; independent review, product resolution, and fitment remain required"}
    REPORT_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"parts": len(parts), "hotspot_occurrences": len(hotspots), "schema_valid": True,
                      "output_image": IMAGE_OUT.as_posix(), "output_image_sha256": report["output_image_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
