#!/usr/bin/env python3
"""Build a source-faithful 48TT crop, parts map, and hotspot review dataset."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "enhanced-tapetech-library/48TT"
SOURCE_PDF = MODEL / "source/48TT__48TT Corner Finisher.pdf"
SOURCE_IMAGE = MODEL / "diagram-pages/tapetech_48tt_source-page-001.webp"
OUT = MODEL / "dtb-config/manual-source-visual-review"
IMAGE_OUT = OUT / "assets/page-01.webp"
JSON_OUT = OUT / "schematic_data.json"
TRACE_OUT = OUT / "source-label-traces.csv"
REPORT_OUT = OUT / "review-report.json"
OVERLAY_OUT = OUT / "48tt-hotspot-overlay-review.png"
CROP = (400, 330, 2400, 2150)

# Source pixel label boxes and leader targets. These are traced against the
# original 3300x2550 Great Lakes page, not transferred from the generated ZIP.
OCCURRENCES = [
    # Source-page pixel bounds, traced from the original drawing grid. Each box
    # encloses the printed MPN label; targets identify its leader endpoint.
    ("059091", (700, 455, 155, 48), (1008, 481), "Screw"),
    ("402002F", (695, 605, 170, 48), (807, 530), "Spring retainer"),
    ("409010", (1140, 505, 175, 48), (872, 602), "Spring"),
    ("402012", (1140, 655, 180, 48), (911, 740), "Ball retainer"),
    ("480002F", (1185, 802, 200, 34), (922, 1190), "Wear pad"),
    ("480008F", (1215, 837, 210, 34), (926, 1248), "Adjust arm, left"),
    ("486001F", (1355, 900, 190, 48), (1110, 1074), "3-inch CF head EasyRoll, no logo"),
    ("489022", (1355, 965, 160, 48), (1142, 1010), "4-40 x 31/64 screw"),
    ("480021", (1560, 865, 155, 48), (1197, 1210), "Inside tension spring"),
    ("480005", (1760, 895, 165, 48), (1397, 1210), "Outside tension spring"),
    ("480015F", (1895, 945, 195, 48), (1817, 1005), "EasyRoll frame, left"),
    ("489013", (1995, 1025, 185, 48), (1902, 1095), "6-32 x 1/8 setscrew"),
    ("480017F", (600, 975, 195, 48), (616, 1015), "Center clip"),
    ("059084", (470, 1125, 170, 48), (900, 1300), "Setscrew"),
    ("402006", (2045, 1140, 180, 48), (1980, 1340), "Insert socket"),
    ("359005", (2165, 1280, 185, 48), (2080, 1370), "6-32 x 1/4 binding-head screw"),
    ("489023", (425, 1625, 185, 48), (565, 1516), "Flat washer, #6 stainless steel"),
    ("489028", (450, 1745, 180, 48), (620, 1555), "O-ring 568-108"),
    ("480026", (520, 1805, 195, 70), (710, 1585), "Grooved wheel"),
    ("484014F", (625, 1930, 205, 48), (607, 1775), "Center clip assembly"),
    ("480027", (970, 1815, 190, 48), (790, 1625), "Bushing"),
    ("489023", (1065, 1935, 195, 48), (918, 1630), "Flat washer, #6 stainless steel"),
    ("489029", (1245, 1975, 180, 48), (965, 1650), "6-32 x 5/8 socket-head stainless screw"),
    ("059037", (1295, 1675, 165, 48), (1095, 1654), "4-40 x 1/4 binding-head stainless screw"),
    ("409011", (1265, 1820, 170, 48), (1110, 1920), "Skid"),
    ("450009F", (1480, 1755, 195, 48), (1500, 1610), '3-inch CF carbide blade'),
    ("480016F", (1480, 2005, 195, 48), (1600, 2030), "EasyRoll frame, right"),
    ("480007F", (1265, 1515, 210, 48), (1450, 1725), "Adjust arm, right"),
    ("489020", (1705, 1495, 180, 48), (1700, 1625), "4-40 x 5/16 Nylock pan-head screw"),
]

LEGEND = {
    "059037": ("Screw 4-40 X 1/4 Bind Hd. S.S", 2),
    "059084": ("Setscrew", 2),
    "059091": ("Screw 6-32 X 1/2 Slotted Fil. Hd., S.S.", 1),
    "359005": ("Screw: 6-32 X 1/4 Bind Hd.", 2),
    "402002F": ("4800Spring Retainer", 1),
    "402006": ("Insert Socket", 1),
    "402012": ("Ball Retainer", 1),
    "409010": ("Spring", 1),
    "409011": ("Skid", 2),
    "450009F": ('Blade, Carbide, 3" C.F.', 2),
    "480002F": ("4040Wear Pad", 2),
    "480005": ("Outside Tension Spring", 1),
    "480007F": ("Adjust Arm, Right", 1),
    "480008F": ("Adjust Arm, Left", 1),
    "480015F": ("Easyroll Frame, Left", 1),
    "480016F": ("Easyroll Frame, Right", 1),
    "480017F": ("Center Clip", 1),
    "480021": ("Inside Tension Spring", 1),
    "480026": ("Wheel, Grooved", 2),
    "480027": ("Bushing", 2),
    "484014F": ("Center Clip Ass'Y", 1),
    "486001F": ('3" Cf Head Easyroll, No Logo', 1),
    "489013": ("6-32 X 1/8 Setscrew", 12),
    "489020": ("Screw, 4-40 X 5/16 Nylock Pan Hd.", 2),
    "489022": ("Screw, 4-40 X 31/64", 2),
    "489023": ("Flat Washer, #6 S.S.", 4),
    "489028": ('O"Ring 568-108', 4),
    "489029": ("Screw, 6-32 X 5/8 Soc. Hd. S.S.", 2),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    IMAGE_OUT.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(SOURCE_IMAGE) as im:
        if im.size != (3300, 2550):
            raise ValueError(f"Unexpected 48TT source render dimensions: {im.size}")
        page = im.crop(CROP)
        # Mask only the source-page title block; all exploded parts/callouts
        # fall outside this rectangle and remain unaltered.
        ImageDraw.Draw(page).rectangle((1600, 1595, page.width, page.height), fill="white")
        page.save(IMAGE_OUT, "WEBP", lossless=True, method=6)
    source = fitz.open(SOURCE_PDF)
    if len(source) != 2:
        raise ValueError(f"Expected two pages in source PDF, got {len(source)}")
    legend_text = source[1].get_text()
    for mpn, (desc, qty) in LEGEND.items():
        if mpn not in legend_text or desc not in legend_text:
            raise ValueError(f"Missing exact source legend evidence for {mpn}")
    # Ensure every occurrence identity is both in the supplied source legend
    # and in the extracted callout occurrence inventory.
    candidate = list(csv.DictReader((MODEL / "dtb-config/callout-occurrence-evidence.csv").open(encoding="utf-8-sig", newline="")))
    if [r["mpn"] for r in candidate] != [row[0] for row in OCCURRENCES[:len(candidate)]]:
        raise ValueError("Manual occurrence sequence differs from preserved candidate occurrence register")
    if {row[0] for row in OCCURRENCES[len(candidate):]} != {"480007F", "489020"}:
        raise ValueError("Unexpected source-only labels outside preserved candidate register")
    page_w, page_h = Image.open(IMAGE_OUT).size
    parts = [{"part_id": f"part-48tt-{mpn.lower()}", "display_id": mpn, "name": desc,
              "sku": mpn, "quantity": qty,
              "notes": "Identity, description, and quantity from Great Lakes 48TT source PDF page 2."}
             for mpn, (desc, qty) in LEGEND.items()]
    part_by_mpn = {p["display_id"]: p for p in parts}
    hotspots, trace_rows = [], []
    for i, (mpn, (x, y, w, h), target, target_desc) in enumerate(OCCURRENCES, 1):
        if mpn not in part_by_mpn:
            raise ValueError(f"Callout identity {mpn} has no linked legend row")
        if x < CROP[0] or y < CROP[1] or x + w > CROP[2] or y + h > CROP[3]:
            raise ValueError(f"Callout label rectangle outside crop: {mpn}")
        cx, cy = x - CROP[0], y - CROP[1]
        hid = f"callout-48tt-p1-{i:02d}"
        hotspots.append({"hotspot_id": hid, "part_ref": part_by_mpn[mpn]["part_id"], "page": 1,
                         "shape": {"type": "rect", "x_px": cx, "y_px": cy, "width_px": w, "height_px": h},
                         "normalized": {"x_pct": cx / page_w * 100, "y_pct": cy / page_h * 100,
                                        "width_pct": w / page_w * 100, "height_pct": h / page_h * 100}})
        trace_rows.append({"model": "48TT", "page": 1, "hotspot_id": hid, "mpn": mpn,
                           "legend_description": LEGEND[mpn][0], "legend_quantity": LEGEND[mpn][1],
                           "source_label_bounds_px": json.dumps({"x": x, "y": y, "width": w, "height": h}),
                           "cropped_label_bounds_px": json.dumps({"x": cx, "y": cy, "width": w, "height": h}),
                           "source_pdf_page": 1, "linked_legend_pdf_page": 2,
                           "verification_status": "manual_source_label_trace; leader endpoint and independent review pending"})
    document = {"schema_version": "2.0", "diagram": {"id": "tapetech-48tt", "title": "TapeTech 48TT Schematic",
                 "description": "Source-faithful cropped review drawing from the Great Lakes 48TT PDF. The source callout occurrences link to exact MPN identities on legend page 2; all drawing geometry is retained unchanged.",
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
    draw = ImageDraw.Draw(overlay)
    for i, hotspot in enumerate(hotspots, 1):
        shape = hotspot["shape"]
        x, y, w, h = (round(shape[k]) for k in ("x_px", "y_px", "width_px", "height_px"))
        draw.rectangle((x, y, x + w, y + h), outline=(220, 0, 0), width=2)
        draw.text((x, max(0, y - 15)), str(i), fill=(220, 0, 0), stroke_width=2, stroke_fill=(255, 255, 255))
    overlay.save(OVERLAY_OUT, "PNG", optimize=True)
    with TRACE_OUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(trace_rows[0]))
        writer.writeheader(); writer.writerows(trace_rows)
    report = {"model": "48TT", "source_pdf": "source/48TT__48TT Corner Finisher.pdf",
              "source_pdf_sha256": sha(SOURCE_PDF), "source_page_image_sha256": sha(SOURCE_IMAGE),
              "output_image_sha256": sha(IMAGE_OUT), "source_crop_px": list(CROP),
              "source_page_dimensions_px": [3300, 2550], "output_dimensions_px": [page_w, page_h],
              "hotspot_overlay_review": OVERLAY_OUT.name, "legend_page": 2,
              "unique_part_identities": len(parts), "source_callout_occurrences": len(hotspots),
              "repeated_callouts": {"489023": 2}, "schema_valid": True, "label_rectangles_visually_traced": True,
              "leader_targets_verified": False, "independent_review_complete": False,
              "catalog_product_links_verified": False, "fitment_verified": False, "production_approved": False,
              "production_mutations": 0,
              "review_status": "source-faithful label hotspot draft; leader endpoint review, independent review, product resolution, and fitment remain required"}
    REPORT_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"parts": len(parts), "hotspot_occurrences": len(hotspots), "schema_valid": True,
                      "output_image": IMAGE_OUT.as_posix(), "output_image_sha256": report["output_image_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
