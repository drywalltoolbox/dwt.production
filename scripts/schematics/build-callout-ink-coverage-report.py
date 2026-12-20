#!/usr/bin/env python3
"""Build a read-only page inventory for schematic callout-ink coverage."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SCHEMATIC_ROOT = REPOSITORY_ROOT / "frontend" / "public" / "brands"


def as_list(value):
    return value if isinstance(value, list) else []


def read_page_definitions(document):
    diagram = document.get("diagram") if isinstance(document.get("diagram"), dict) else {}
    raw_pages = diagram.get("pages")
    if raw_pages is None:
        raw_pages = document.get("diagramPages")
    if raw_pages is None:
        raw_pages = document.get("pages")

    pages = []
    for index, raw_page in enumerate(as_list(raw_pages), start=1):
        if isinstance(raw_page, dict):
            number = raw_page.get("page", raw_page.get("page_number", index))
            image = raw_page.get("image") if isinstance(raw_page.get("image"), dict) else {}
            image_src = image.get("src", raw_page.get("src", ""))
        else:
            number = raw_page
            image_src = ""
        try:
            number = int(number)
        except (TypeError, ValueError):
            number = index
        pages.append({"number": number, "image": str(image_src or "")})
    return pages


def inventory_file(path):
    document = json.loads(path.read_text(encoding="utf-8-sig"))
    relative_path = path.relative_to(SCHEMATIC_ROOT).as_posix()
    brand = relative_path.split("/", 1)[0]
    diagram = document.get("diagram") if isinstance(document.get("diagram"), dict) else {}
    schematic_id = str(diagram.get("id") or document.get("id") or path.parent.name)
    schema = str(document.get("schema_version") or "legacy")
    pages = read_page_definitions(document)
    hotspots = as_list(document.get("hotspots"))
    coordinates = document.get("coordinates") if isinstance(document.get("coordinates"), dict) else {}

    observed_pages = set(page["number"] for page in pages)
    for hotspot in hotspots:
        if isinstance(hotspot, dict):
            try:
                observed_pages.add(int(hotspot.get("page", 1)))
            except (TypeError, ValueError):
                pass
    for coordinate in coordinates.values():
        if isinstance(coordinate, dict):
            try:
                observed_pages.add(int(coordinate.get("pageNumber", coordinate.get("page", 1))))
            except (TypeError, ValueError):
                pass
    if not observed_pages:
        observed_pages.add(1)
    declared_pages = {page["number"] for page in pages}

    page_rows = []
    for page_number in sorted(observed_pages):
        page_hotspots = []
        for hotspot in hotspots:
            if not isinstance(hotspot, dict):
                continue
            try:
                hotspot_page = int(hotspot.get("page", 1))
            except (TypeError, ValueError):
                continue
            if hotspot_page == page_number:
                page_hotspots.append(hotspot)

        shape_counts = Counter()
        ink_regions = 0
        for hotspot in page_hotspots:
            shape = hotspot.get("shape") if isinstance(hotspot.get("shape"), dict) else {}
            shape_type = str(shape.get("type") or hotspot.get("shape_type") or "unspecified")
            shape_counts[shape_type] += 1
            ink_regions += len(as_list(hotspot.get("label_ink_regions")))

        page_coordinates = []
        for part_ref, coordinate in coordinates.items():
            if not isinstance(coordinate, dict):
                continue
            try:
                coordinate_page = int(coordinate.get("pageNumber", coordinate.get("page", 1)))
            except (TypeError, ValueError):
                continue
            if coordinate_page == page_number:
                page_coordinates.append((part_ref, coordinate))
                shape_counts[str(coordinate.get("shape") or "unspecified")] += 1

        page_info = next((item for item in pages if item["number"] == page_number), {})
        if hotspots:
            source_format = "v2 occurrence hotspots"
        elif page_coordinates:
            source_format = "legacy per-part coordinates"
        else:
            source_format = "page metadata only"
        label_refs = sum(bool(hotspot.get("label_ink_regions")) for hotspot in page_hotspots)
        page_rows.append({
            "brand": brand,
            "schematic_id": schematic_id,
            "title": str(diagram.get("title") or document.get("title") or ""),
            "page": page_number,
            "schema_version": schema,
            "declared_page_definition": page_number in declared_pages,
            "source_format": source_format,
            "source_file": relative_path,
            "image": page_info.get("image", ""),
            "hotspot_occurrences": len(page_hotspots),
            "legacy_coordinate_regions": len(page_coordinates),
            "geometry_counts": ";".join(f"{key}:{shape_counts[key]}" for key in sorted(shape_counts)),
            "occurrences_with_label_ink": label_refs,
            "label_ink_regions": ink_regions,
            "label_ink_coverage": f"{label_refs}/{len(page_hotspots)}" if page_hotspots else "not-authored",
        })
    return page_rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    output_dir = args.output_dir if args.output_dir.is_absolute() else REPOSITORY_ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    errors = []
    for path in sorted(SCHEMATIC_ROOT.rglob("schematic_data*.json")):
        if path.name.lower() in {"schematic_data.schema.json", "schematic_data_template.json"}:
            continue
        try:
            rows.extend(inventory_file(path))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError, ValueError) as error:
            errors.append((path.relative_to(SCHEMATIC_ROOT).as_posix(), str(error)))

    csv_path = output_dir / "page-coverage.csv"
    fieldnames = list(rows[0]) if rows else []
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        if fieldnames:
            writer.writeheader()
            writer.writerows(rows)

    by_brand = defaultdict(list)
    for row in rows:
        by_brand[row["brand"]].append(row)

    report = [
        "# Schematic callout ink coverage inventory",
        "",
        "Generated from tracked `frontend/public/brands/**/schematic_data.json` source files. This is a local source inventory, not a declaration that every file is a published runtime schematic.",
        "",
        f"- Source files read: {len({row['source_file'] for row in rows})}",
        f"- Source pages inventoried: {len(rows)}",
        f"- Coordinate-only page references without a matching page definition: {sum(not row['declared_page_definition'] for row in rows)}",
        f"- Files that failed parsing: {len(errors)}",
        "- `label_ink_regions` is distinct metadata for raster label recoloring; hotspot geometry alone is not counted as label ink coverage.",
        "",
        "| Brand folder | Files | Page references | Hotspot/coordinate rows | Explicit label-ink regions | Formats |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for brand, brand_rows in sorted(by_brand.items()):
        files = {row["source_file"] for row in brand_rows}
        interactions = sum(row["hotspot_occurrences"] + row["legacy_coordinate_regions"] for row in brand_rows)
        ink = sum(row["label_ink_regions"] for row in brand_rows)
        formats = sorted({row["source_format"] for row in brand_rows})
        report.append(f"| {brand} | {len(files)} | {len(brand_rows)} | {interactions} | {ink} | {', '.join(formats)} |")

    report.extend(["", "## Page detail", "", "See [`page-coverage.csv`](page-coverage.csv) for every declared or coordinate-referenced source page, its schema, image reference, geometry counts, and explicit ink-region coverage. Rows with `declared_page_definition=false` need source-page interpretation before they are treated as runtime pages.", ""])
    if errors:
        report.extend(["## Parse errors", ""])
        report.extend(f"- `{path}`: {message}" for path, message in errors)
        report.append("")
    (output_dir / "report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote {csv_path} and {output_dir / 'report.md'} ({len(rows)} pages; {len(errors)} parse errors).")


if __name__ == "__main__":
    main()
