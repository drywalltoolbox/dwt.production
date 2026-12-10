"""Build a diagram-only, source-faithful 90TT review asset from the Great Lakes render."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from PIL import Image
from PIL import ImageDraw


ROOT = Path(__file__).resolve().parent / "enhanced-tapetech-library" / "90TT"
CONFIG = ROOT / "dtb-config" / "source-pdf-derived"
SOURCE_IMAGE = ROOT / "diagram-pages" / "tapetech_90tt_source-page-001.webp"
SOURCE_DATA = CONFIG / "schematic_data.json"
SOURCE_LEDGER = ROOT / "generated-packages" / "TapeTech-90T-schematic-review-package" / "qa" / "source-ledger.json"
OUT = CONFIG / "source-faithful-crop-review"
ASSETS = OUT / "assets"

# Coordinates are in the original 5100 x 3300 Great Lakes PDF render. The crop
# removes the page frame and title block while retaining all drawing geometry,
# labels, leaders, arrowheads, and the complete assembly with breathing room.
CROP = (600, 180, 4850, 2750)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    source = Image.open(SOURCE_IMAGE).convert("RGB")
    if source.size != (5100, 3300):
        raise ValueError(f"Unexpected source dimensions: {source.size}")
    image = source.crop(CROP)
    image_path = ASSETS / "tapetech-90tt-source-faithful-diagram-only.png"
    image.save(image_path, format="PNG", optimize=True)

    data = json.loads(SOURCE_DATA.read_text(encoding="utf-8"))
    width, height = image.size
    page = data["diagram"]["pages"][0]
    page["image"] = {
        "src": "assets/tapetech-90tt-source-faithful-diagram-only.png",
        "natural_width": width,
        "natural_height": height,
    }
    for hotspot in data["hotspots"]:
        shape = hotspot["shape"]
        shape["x_px"] = round(shape["x_px"] - CROP[0], 3)
        shape["y_px"] = round(shape["y_px"] - CROP[1], 3)
        if shape["x_px"] < 0 or shape["y_px"] < 0 or shape["x_px"] + shape["width_px"] > width or shape["y_px"] + shape["height_px"] > height:
            raise ValueError(f"Hotspot outside crop: {hotspot['hotspot_id']}")
        hotspot["normalized"] = {
            "x_pct": shape["x_px"] / width * 100,
            "y_pct": shape["y_px"] / height * 100,
            "width_pct": shape["width_px"] / width * 100,
            "height_pct": shape["height_px"] / height * 100,
        }
    review_data_path = OUT / "schematic_data_review.json"
    review_data_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    catalog_rows = list(csv.DictReader((CONFIG / "catalog-resolution.csv").open(encoding="utf-8-sig", newline="")))
    source_rows = list(csv.DictReader((CONFIG / "callout-vector-evidence.csv").open(encoding="utf-8-sig", newline="")))
    source_ledger = json.loads(SOURCE_LEDGER.read_text(encoding="utf-8"))
    ledger_callouts = source_ledger["callouts"]
    if len(ledger_callouts) != len(data["hotspots"]) or len(source_rows) != len(data["hotspots"]):
        raise ValueError("Source, hotspot, and vector occurrence counts must agree before aligning evidence.")
    catalog_by_id = {row["part_id"]: row for row in catalog_rows}
    traces_by_label = defaultdict(list)
    for trace in ledger_callouts:
        traces_by_label[trace["printed_text"]].append(trace)
    for traces in traces_by_label.values():
        traces.sort(key=lambda trace: trace["leader_origin_xy"][1])
    used_traces = defaultdict(int)
    overlay = image.copy()
    draw = ImageDraw.Draw(overlay)
    ledger_path = OUT / "callout-ledger-review.csv"
    with ledger_path.open("w", encoding="utf-8-sig", newline="") as stream:
        fields = ["hotspot_id", "printed_label", "occurrence", "part_ref", "quantity", "label_x_px", "label_y_px", "label_width_px", "label_height_px", "leader_origin_crop_px", "leader_tip_crop_px", "candidate_target_description", "catalog_resolution", "leader_target_verified", "fitment_verified", "status"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for index, (hotspot, evidence) in enumerate(zip(data["hotspots"], source_rows), 1):
            shape = hotspot["shape"]
            part = catalog_by_id.get(hotspot["part_ref"], {})
            printed_label = evidence.get("printed_label", "")
            if printed_label != hotspot["part_ref"].removeprefix("part-"):
                raise ValueError(f"Part identity mismatch at occurrence {index}: {printed_label} vs {hotspot['part_ref']}")
            trace_index = used_traces[printed_label]
            trace = traces_by_label[printed_label][trace_index]
            used_traces[printed_label] += 1
            leader_points = []
            for point in (trace["leader_origin_xy"], trace["leader_tip_xy"]):
                leader_points.append([
                    round(point[0] * 5100 - CROP[0], 2),
                    round(point[1] * 3300 - CROP[1], 2),
                ])
            draw.rectangle((shape["x_px"], shape["y_px"], shape["x_px"] + shape["width_px"], shape["y_px"] + shape["height_px"]), outline=(220, 20, 60), width=5)
            draw.line((tuple(leader_points[0]), tuple(leader_points[1])), fill=(0, 110, 220), width=5)
            tx, ty = leader_points[1]
            draw.ellipse((tx - 12, ty - 12, tx + 12, ty + 12), outline=(0, 110, 220), width=5)
            writer.writerow({
                "hotspot_id": hotspot["hotspot_id"],
                "printed_label": printed_label,
                "occurrence": index,
                "part_ref": hotspot["part_ref"],
                "quantity": "unverified",
                "label_x_px": shape["x_px"],
                "label_y_px": shape["y_px"],
                "label_width_px": shape["width_px"],
                "label_height_px": shape["height_px"],
                "leader_origin_crop_px": json.dumps(leader_points[0]),
                "leader_tip_crop_px": json.dumps(leader_points[1]),
                "candidate_target_description": trace.get("target_description", ""),
                "catalog_resolution": part.get("catalog_resolution", "unverified"),
                "leader_target_verified": "false",
                "fitment_verified": "true" if hotspot["part_ref"] == "part-704040" else "false",
                "status": "review_only",
            })

    report = {
        "model": "90TT",
        "canonical_record_id": "tapetech-90t",
        "status": "review_draft",
        "source_image": str(SOURCE_IMAGE.relative_to(ROOT.parent)),
        "source_image_sha256": sha256(SOURCE_IMAGE),
        "output_image": str(image_path.relative_to(ROOT)),
        "output_image_sha256": sha256(image_path),
        "source_dimensions_px": list(source.size),
        "crop_box_source_px": list(CROP),
        "output_dimensions_px": [width, height],
        "callout_occurrences": len(data["hotspots"]),
        "unique_printed_mpns": len(data["parts_catalog"]),
        "source_label_rectangles_preserved_and_translated": True,
        "mechanical_geometry_source_faithful": True,
        "leader_target_review": "candidate overlay visually reviewed; independent reviewer confirmation remains pending",
        "catalog_resolution": "one exact published TapeTech parts SKU (704040); remaining four source identities unresolved in exact catalog reconciliation",
        "live_catalog_readback": {
            "verified_on": "2026-12-10",
            "exact_sku": "704040",
            "product_id": 37267,
            "status": "publish",
            "is_replacement_part": True,
            "compatible_tool_skus": ["90T"],
            "source": "MCP DTB GET /wc/v3/products?sku=704040",
        },
        "quantity_and_fitment": "unverified",
        "production_approved": False,
        "note": "Deterministic crop from the Great Lakes source render; no generated or reconstructed mechanical geometry. Review-only until leader targets pass independent review, remaining product identities resolve, quantity evidence is established, and the package receives production approval.",
    }
    report["quantity_and_fitment"] = "quantity remains unverified; exact published product 704040 explicitly identifies compatibility with 90T and lists 90T in the live compatible-tool field; remaining four MPNs have no exact published TapeTech product match"
    report["candidate_leader_traces"] = len(ledger_callouts)
    report["candidate_leader_traces_independently_verified"] = 0
    report["live_record_comparison"] = {
        "read_on": "2026-12-10",
        "route": "/dtb/v1/schematics/tapetech-90t",
        "catalog_version": 79,
        "lifecycle_state": "attached",
        "live_part_refs": ["700042", "704040", "709034", "709043", "722039"],
        "live_hotspot_occurrences": 5,
        "source_occurrences": 6,
        "discrepancies": [
            {"source_mpn": "722039B", "live_part_ref": "722039", "live_product_id": 37164, "finding": "Exact printed identifier differs; do not resolve the source callout to product SKU 722039."},
            {"source_mpn": "709043", "source_occurrences": 2, "live_occurrences": 1, "finding": "One repeated S-hook callout occurrence is absent from the current live projection."},
        ],
        "exact_live_part_link": {"mpn": "704040", "product_id": 37267, "status": "publish", "compatible_tool_skus": ["90T"]},
        "live_record_mutated": False,
    }
    overlay_path = OUT / "hotspot-leader-overlay-review.png"
    overlay.save(overlay_path, format="PNG", optimize=True)
    (OUT / "live-record-comparison-review.json").write_text(json.dumps(report["live_record_comparison"], indent=2) + "\n", encoding="utf-8")
    (OUT / "README.md").write_text(
        "# 90TT source-faithful crop review\n\n"
        "This is a review-only crop from the preserved Great Lakes 90TT source render. The crop preserves source pixels and mechanical geometry while removing the page frame and title block. `schematic_data_review.json` carries the six exact source label rectangles translated into this crop. `callout-ledger-review.csv` includes candidate leader endpoints from the recovered package ledger; the blue overlay is a visual review aid, not a production asset.\n\n"
        "Current live comparison is in `live-record-comparison-review.json`. The live 90T record has an exact-identity discrepancy (`722039B` in the source versus `722039` live) and omits one of the two `709043` occurrences. Only `704040` has an exact published product, and live product data explicitly lists compatibility with 90T. The other four source MPNs have no exact published TapeTech part product.\n\n"
        "No live data was changed. Do not publish this draft until independent review verifies all six leader targets, all required product relationships are resolved from exact identities, missing quantity evidence is addressed where the model requires it, and the package is approved.\n",
        encoding="utf-8",
    )
    (OUT / "review-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
