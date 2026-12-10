#!/usr/bin/env python3
"""Remove source-vector false positives that mistake drawing IDs for parts.

Writes corrected review-only DTB v2 datasets under each affected model's
dtb-config/corrected-review. Original source PDFs, extraction drafts, and
candidate evidence remain unchanged. No substitute identity or hotspot is
invented where the extracted item cannot be supported as a part callout.
"""
from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "enhanced-tapetech-library"
CROSSWALK = ROOT / "tapetech-dtb-record-integration-config.csv"
OUT = ROOT / "tapetech-corrected-model-label-callouts.csv"


def main() -> None:
    aliases = {}
    with CROSSWALK.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            aliases[row["great_lakes_model"]] = {
                row["great_lakes_model"].strip().upper(),
                row["canonical_record_id"].replace("tapetech-", "").replace("-", "").upper(),
            }
    rows = []
    for model in sorted(aliases):
        source = LIB / model / "dtb-config/source-pdf-derived/schematic_data.json"
        if not source.is_file():
            continue
        doc = json.loads(source.read_text(encoding="utf-8-sig"))
        invalid = []
        retained = []
        for part in doc.get("parts_catalog", []):
            label = str(part.get("display_id", "")).strip().upper()
            generic = str(part.get("name", "")).strip().casefold() in {
                "part number description", "part number", "unknown part"
            }
            if generic or label in aliases[model]:
                invalid.append(part)
            else:
                retained.append(part)
        if not invalid:
            continue
        bad_refs = {str(part.get("part_id", "")) for part in invalid}
        removed_hotspots = [h for h in doc.get("hotspots", []) if str(h.get("part_ref", "")) in bad_refs]
        doc["parts_catalog"] = retained
        doc["hotspots"] = [h for h in doc.get("hotspots", []) if str(h.get("part_ref", "")) not in bad_refs]
        doc["diagram"]["description"] = (
            "Corrected source-vector review draft. Extraction false positives matching the drawing/model identity "
            "or generic parts-list headings were removed with their hotspots. Original source and extraction evidence "
            "are preserved; omitted callouts require source-led remapping before production."
        )
        target = LIB / model / "dtb-config/corrected-review/schematic_data.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        for page in doc.get("diagram", {}).get("pages", []):
            src = source.parent / str(page.get("image", {}).get("src", ""))
            dst = target.parent / str(page.get("image", {}).get("src", ""))
            if src.is_file():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
        for part in invalid:
            rows.append({
                "model": model,
                "source_draft": source.relative_to(LIB).as_posix(),
                "corrected_draft": target.relative_to(LIB).as_posix(),
                "removed_part_id": part.get("part_id", ""),
                "removed_display_id": part.get("display_id", ""),
                "removed_name": part.get("name", ""),
                "removed_quantity": part.get("quantity", ""),
                "removed_hotspot_ids": json.dumps([h.get("hotspot_id", "") for h in removed_hotspots]),
                "disposition": "removed_unsubstantiated_model_title_or_generic_heading; no replacement invented",
            })
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else [])
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"corrected_models": len({r['model'] for r in rows}), "removed_false_part_rows": len(rows), "removed_false_hotspot_occurrences": sum(len(json.loads(r["removed_hotspot_ids"])) for r in rows), "correction_ledger": OUT.name, "production_mutations": 0}, indent=2))


if __name__ == "__main__":
    main()
