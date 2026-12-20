#!/usr/bin/env python3
"""Build a friendly category/tool directory from the Level5 schematic export."""
from __future__ import annotations
import csv, json, re, shutil
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "docs" / "schematics" / "Level5"
PDFS = LIB / "pdfs"
CATEGORIES = {
    "auto-taper": "01 Automatic Taper",
    "minishot": "02 MiniShot",
    "handles": "03 Tool Handles",
    "flat-boxes": "04 Flat Boxes",
    "pump": "05 Compound Pump",
    "corner-finisher": "06 Corner Finishers",
    "corner-applicator": "07 Corner Applicators",
    "roller": "08 Corner Roller",
    "spotter": "09 Nail Spotters",
    "tube": "10 Compound Tube",
}

def clean(value: str) -> str:
    value = re.sub(r"\s+", " ", value or "").strip()
    value = re.sub(r"\s*\[#?\d+\]\s*$", "", value)
    return value

def folder(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", clean(value)).strip("._-")[:100] or "Unnamed Tool"

def main() -> None:
    with (LIB / "schematics.csv").open(encoding="utf-8-sig", newline="") as f:
        schematics = list(csv.DictReader(f))
    with (LIB / "parts.csv").open(encoding="utf-8-sig", newline="") as f:
        parts = list(csv.DictReader(f))
    by_pdf: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in parts:
        by_pdf[row["pdf_url"]].append(row)
    for category in CATEGORIES.values():
        (LIB / "Library" / category).mkdir(parents=True, exist_ok=True)
    overview = ["# LEVEL5 Schematic Library", "", "Browse by tool category, then by tool or assembly. Each tool folder contains the source schematic PDF and a readable parts list.", "", "Source page: https://www.level5tools.com/parts-components/#", ""]
    for key, category in CATEGORIES.items():
        entries = [s for s in schematics if any(p.get("row_source", "").endswith(":" + key) for p in by_pdf.get(s["pdf_url"], []))]
        overview += [f"## {category}", ""]
        for entry in entries:
            title = clean(entry["tool_schematic"])
            tool_dir = LIB / "Library" / category / folder(title)
            tool_dir.mkdir(parents=True, exist_ok=True)
            pdf_name = entry.get("pdf_file", "")
            source = PDFS / pdf_name
            if source.is_file():
                shutil.copy2(source, tool_dir / "Schematic.pdf")
            records = by_pdf.get(entry["pdf_url"], [])
            # There may be multiple schematic headings with a shared source PDF;
            # retain only rows for this exact heading in each tool's local list.
            records = [r for r in records if r["tool_schematic"] == entry["tool_schematic"]]
            with (tool_dir / "Parts.csv").open("w", encoding="utf-8-sig", newline="") as f:
                fields = ["Schematic #", "Part #", "Description / Name", "Price"]
                w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
                for r in records:
                    w.writerow({"Schematic #":r["schematic_number"], "Part #":r["part_number"], "Description / Name":r["description"], "Price":r["price"]})
            md = [f"# {title}", "", f"**Category:** {category[3:]}", f"**Compatible with SKU(s):** {entry.get('compatible_skus') or 'Not listed'}", f"**Source PDF:** {entry.get('pdf_url','')}", f"**Parts listed:** {len(records)}", "", "| Schematic # | Part # | Description / Name | Price |", "|---:|---|---|---:|"]
            for r in records:
                desc = r["description"].replace("|", "&#124;")
                md.append(f"| {r['schematic_number']} | {r['part_number']} | {desc} | {r['price']} |")
            (tool_dir / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")
            overview.append(f"- [{title}](Library/{category}/{folder(title)}/README.md) ({len(records)} parts)")
        if not entries: overview.append("- No schematic rows found in current export.")
        overview.append("")
    overview += ["## Master indexes", "", "- [All schematic records](schematics.csv)", "- [All displayed part rows](parts.csv)", "- [Capture summary](capture-summary.json)", ""]
    (LIB / "README.md").write_text("\n".join(overview), encoding="utf-8")
    summary = {"categories": len(CATEGORIES), "tool_folders": sum(1 for _ in (LIB / "Library").glob("*/*/README.md")), "parts_indexed": len(parts)}
    (LIB / "library-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__": main()
