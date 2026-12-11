#!/usr/bin/env python3
"""Promote the eight live TapeTech source datasets into Columbia's layout.

The selected inputs are recorded in tapetech-columbia-style-staging-manifest.csv.
This script preserves their source-derived diagram geometry and hotspot data,
copies page images into the existing schematic media package, moves the active
JSON source paths to category/model folders, and updates current path indexes.
It does not contact WordPress or publish/reconcile production records.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
TASK = ROOT / "docs/work/tapetech-great-lakes-schematic-audit-2026-12-10"
LIBRARY = TASK / "enhanced-tapetech-library"
STAGING_MANIFEST = TASK / "tapetech-columbia-style-staging-manifest.csv"
FRONTEND_ROOT = ROOT / "frontend/public/brands/TapeTech/Schematics"
MEDIA_ROOT = ROOT / "products/launch/media/schematics/diagrams"
MEDIA_MANIFEST = MEDIA_ROOT / "schematic_source_manifest.csv"
PARTS_MASTER_CSV = ROOT / "products/launch/universal_parts/references/all_brands_schematic_parts_master.csv"
PARTS_MASTER_JSON = ROOT / "products/launch/universal_parts/references/all_brands_schematic_parts_master.json"
OCCURRENCES_CSV = ROOT / "products/launch/universal_parts/references/universal_part_occurrences.csv"
BRAND_DISPLAY_MAP = ROOT / "drywalltoolbox/wp/wp-content/mu-plugins/dtb-schematics/Data/SchematicBrandDisplayMap.php"
SKU_MAP_GENERATOR = ROOT / "scripts/catalog/gen_sku_schematic_map.py"

# These are the canonical media filenames already used by DTB's filename map.
# 8034TT resolves to the existing 80XXTT record through the exact SKU map.
MEDIA_FILES = {
    "42TT": ["tapetech_42tt_sch-page-001.webp"],
    "48TT": ["tapetech_48tt_sch-page-001.webp"],
    "76TT": ["tapetech_76tt_sch-page-001.webp"],
    "80TT": ["tapetech_8034tt_sch-page-001.webp"],
    "85TT": ["tapetech_85t_sch-page-001.webp"],
    "88TTE": ["tapetech_88tte_sch-page-001.webp", "tapetech_88tte_sch-page-002.webp"],
    "90TT": ["tapetech_90t_sch-page-001.webp"],
    "XHTT": ["tapetech_xhtt_sch-page-001.webp"],
}

OLD_FOLDERS = {
    "42TT": "42TT",
    "48TT": "48TT",
    "76TT": "76TT",
    "80TT": "80XXTT",
    "85TT": "85T",
    "88TTE": "88TTE",
    "90TT": "90T",
    "XHTT": "XHTT",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def dataset_pages(dataset: dict) -> list[int]:
    return [int(page["page"]) for page in dataset.get("diagram", {}).get("pages", [])]


def validate_candidate(model: str, dataset: dict) -> None:
    if dataset.get("schema_version") != "2.0":
        raise ValueError(f"{model}: selected dataset is not native v2")
    pages = set(dataset_pages(dataset))
    hotspot_pages = {int(h.get("page", 1)) for h in dataset.get("hotspots", [])}
    if not pages or (hotspot_pages and pages != hotspot_pages):
        raise ValueError(f"{model}: hotspot pages do not match the declared diagram pages")
    refs = {str(part.get("part_id", "")) for part in dataset.get("parts_catalog", [])}
    if "" in refs or len(refs) != len(dataset.get("parts_catalog", [])):
        raise ValueError(f"{model}: parts_catalog has missing or duplicate part_id values")
    hotspot_ids = [str(h.get("hotspot_id", "")) for h in dataset.get("hotspots", [])]
    if not all(hotspot_ids) or len(set(hotspot_ids)) != len(hotspot_ids):
        raise ValueError(f"{model}: hotspot IDs are missing or duplicated")
    for hotspot in dataset.get("hotspots", []):
        if hotspot.get("part_ref") not in refs:
            raise ValueError(f"{model}: hotspot {hotspot.get('hotspot_id')} has no parts_catalog reference")
        normalized = hotspot.get("normalized")
        if not isinstance(normalized, dict) or not normalized:
            raise ValueError(f"{model}: hotspot {hotspot.get('hotspot_id')} has no normalized geometry")


def replace_exact_paths(path: Path, replacements: dict[str, str]) -> None:
    if not path.exists():
        return
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    content = raw.decode("utf-8-sig" if has_bom else "utf-8")
    for old, new in replacements.items():
        content = content.replace(old, new)
    encoded = content.encode("utf-8")
    path.write_bytes((b"\xef\xbb\xbf" if has_bom else b"") + encoded)


def main() -> None:
    with STAGING_MANIFEST.open(encoding="utf-8-sig", newline="") as stream:
        rows = {row["model"]: row for row in csv.DictReader(stream)}

    planned = {}
    # Preflight every source, current config, output path, and map anchor before
    # the first image or dataset is written.
    display_text = BRAND_DISPLAY_MAP.read_bytes().decode("utf-8-sig")
    generator_text = SKU_MAP_GENERATOR.read_bytes().decode("utf-8-sig")
    if "[ [ 'reference' => 'brands/TapeTech/Schematics/88TTE/schematic_data.json', 'page' => 1 ] ]" not in display_text:
        raise ValueError("SchematicBrandDisplayMap.php: expected 88TTE page-1 source reference was not found")
    if '"TapeTech/Schematics/88TTE/schematic_data.json": ("tapetech-88tte", 1),' not in generator_text:
        raise ValueError("gen_sku_schematic_map.py: expected 88TTE page-1 override was not found")
    if not MEDIA_MANIFEST.is_file() or not PARTS_MASTER_CSV.is_file() or not PARTS_MASTER_JSON.is_file():
        raise FileNotFoundError("A required active source index is missing")

    output_rows = []
    for model, current_folder in OLD_FOLDERS.items():
        row = rows[model]
        if row["status"] != "review_only_v2_staged":
            raise ValueError(f"{model}: unexpected staged status {row['status']!r}")
        source_json = LIBRARY / row["staged_path"]
        dataset = read_json(source_json)
        validate_candidate(model, dataset)
        target_relative = row["target_source_json"]
        target_json = FRONTEND_ROOT / Path(*target_relative.removeprefix("brands/TapeTech/Schematics/").split("/"))
        old_json = FRONTEND_ROOT / current_folder / "schematic_data.json"
        if not old_json.is_file():
            raise FileNotFoundError(f"{model}: expected active source file is missing: {old_json}")
        if target_json.exists() and target_json.resolve() != old_json.resolve():
            raise FileExistsError(f"{model}: Columbia-layout target already exists; refusing to overwrite {target_json}")
        assets = json.loads(row["staged_assets_json"])
        target_filenames = MEDIA_FILES[model]
        source_pages = sorted(dataset_pages(dataset))
        if len(assets) != len(source_pages) or len(target_filenames) != len(source_pages):
            raise ValueError(f"{model}: staged page/image count does not match the canonical media plan")

        page_datasets = []
        for page, asset, target_filename in zip(source_pages, assets, target_filenames):
            source_image = source_json.parent / asset["src"]
            if not source_image.is_file() or sha256(source_image) != asset["sha256"]:
                raise ValueError(f"{model} page {page}: staged image is missing or its recorded checksum differs")
            if not (MEDIA_ROOT / target_filename).is_file() and not (model == "88TTE" and page == 2):
                raise FileNotFoundError(f"{model}: expected existing canonical media file is missing: {target_filename}")
            output_image = MEDIA_ROOT / target_filename
            old_checksum = sha256(output_image) if output_image.is_file() else ""

            page_data = json.loads(json.dumps(dataset))
            page_data["diagram"]["pages"] = [p for p in page_data["diagram"]["pages"] if int(p["page"]) == page]
            if len(page_data["diagram"]["pages"]) != 1:
                raise ValueError(f"{model} page {page}: source page definition is missing or duplicated")
            page_data["diagram"]["pages"][0]["image"]["src"] = target_filename
            page_data["hotspots"] = [h for h in page_data.get("hotspots", []) if int(h.get("page", 1)) == page]
            page_data["hotspots"] = [dict(h, page=page) for h in page_data["hotspots"]]
            page_name = "schematic_data.json" if page == 1 else f"schematic_data{page}.json"
            page_path = target_json.parent / page_name
            page_datasets.append((page, page_path, page_data, source_image, target_filename, old_checksum))

        # The live eight have one active flat source JSON each. The new 88TTE
        # page-2 source is split into schematic_data2.json to match Columbia's
        # per-page source-reference convention and avoid duplicated hotspots.
        planned[model] = {
            "target": target_relative,
            "page_datasets": page_datasets,
            "old_json": old_json,
        }

    # All source and path checks have passed; perform the file promotion now.
    for model, item in planned.items():
        row = rows[model]
        source_json = LIBRARY / row["staged_path"]
        for page, page_path, page_data, source_image, target_filename, old_checksum in item["page_datasets"]:
            shutil.copyfile(source_image, MEDIA_ROOT / target_filename)
            write_json(page_path, page_data)
            output_rows.append({
                "model": model,
                "canonical_record_id": row["canonical_record_id"],
                "category_folder": row["columbia_category"],
                "model_folder": Path(item["target"]).parent.name,
                "source_candidate_json": str(source_json.relative_to(ROOT)).replace("\\", "/"),
                "source_candidate_json_sha256": sha256(source_json),
                "production_source_json": str(page_path.relative_to(ROOT)).replace("\\", "/"),
                "production_source_json_sha256": sha256(page_path),
                "page": page,
                "media_filename": target_filename,
                "previous_media_sha256": old_checksum,
                "source_media_sha256": sha256(source_image),
                "new_media_sha256": sha256(MEDIA_ROOT / target_filename),
                "parts_catalog_count": len(page_data["parts_catalog"]),
                "hotspot_occurrence_count": len(page_data["hotspots"]),
            })

    # Update the two backend source maps and all source indexes before removing
    # the old flat files. Every target remains attached to its existing record ID.
    replacements = {}
    for model, old_folder in OLD_FOLDERS.items():
        new = planned[model]["target"]
        replacements[f"TapeTech/Schematics/{old_folder}/schematic_data.json"] = new.removeprefix("brands/")
        replacements[f"frontend/public/brands/TapeTech/Schematics/{old_folder}/schematic_data.json"] = f"frontend/public/{new}"
    replace_exact_paths(PARTS_MASTER_CSV, replacements)
    replace_exact_paths(PARTS_MASTER_JSON, replacements)
    replace_exact_paths(OCCURRENCES_CSV, replacements)

    display_raw = BRAND_DISPLAY_MAP.read_bytes()
    display_bom = display_raw.startswith(b"\xef\xbb\xbf")
    display_text = display_raw.decode("utf-8-sig" if display_bom else "utf-8")
    for model, item in planned.items():
        old_folder = OLD_FOLDERS[model]
        display_text = display_text.replace(
            f"brands/TapeTech/Schematics/{old_folder}/schematic_data.json",
            item["target"],
        )
    old_88 = "[ [ 'reference' => 'brands/TapeTech/Schematics/Handles/88TTE/schematic_data.json', 'page' => 1 ] ]"
    new_88 = "[ [ 'reference' => 'brands/TapeTech/Schematics/Handles/88TTE/schematic_data.json', 'page' => 1 ], [ 'reference' => 'brands/TapeTech/Schematics/Handles/88TTE/schematic_data2.json', 'page' => 2 ] ]"
    if old_88 not in display_text:
        raise ValueError("SchematicBrandDisplayMap.php: expected 88TTE page-1 source reference was not found")
    display_text = display_text.replace(old_88, new_88)
    BRAND_DISPLAY_MAP.write_bytes((b"\xef\xbb\xbf" if display_bom else b"") + display_text.encode("utf-8"))

    generator_raw = SKU_MAP_GENERATOR.read_bytes()
    generator_bom = generator_raw.startswith(b"\xef\xbb\xbf")
    generator_text = generator_raw.decode("utf-8-sig" if generator_bom else "utf-8")
    old_override = '"TapeTech/Schematics/88TTE/schematic_data.json": ("tapetech-88tte", 1),'
    newline = "\r\n" if "\r\n" in generator_text else "\n"
    new_override = (
        '"TapeTech/Schematics/Handles/88TTE/schematic_data.json": ("tapetech-88tte", 1),' + newline
        + '    "TapeTech/Schematics/Handles/88TTE/schematic_data2.json": ("tapetech-88tte", 2),'
    )
    if old_override not in generator_text:
        raise ValueError("gen_sku_schematic_map.py: expected 88TTE page-1 override was not found")
    generator_text = generator_text.replace(old_override, new_override)
    SKU_MAP_GENERATOR.write_bytes((b"\xef\xbb\xbf" if generator_bom else b"") + generator_text.encode("utf-8"))

    # Refresh checksums for the seven existing media pages and add 88TTE page 2.
    with MEDIA_MANIFEST.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fieldnames = reader.fieldnames
        manifest_rows = list(reader)
    by_filename = {row["filename"]: row for row in manifest_rows}
    for output in output_rows:
        filename = output["media_filename"]
        image = MEDIA_ROOT / filename
        if filename not in by_filename:
            model = output["model"]
            if model != "88TTE" or output["page"] != 2:
                raise ValueError(f"schematic source manifest lacks expected existing file {filename}")
            by_filename[filename] = {
                "schematic_id": "tapetech_88tte",
                "brand": "tapetech",
                "sku_or_alias": "88tte",
                "page": "2",
                "filename": filename,
                "checksum_sha256": sha256(image),
                "size_bytes": str(image.stat().st_size),
            }
            manifest_rows.append(by_filename[filename])
        else:
            by_filename[filename]["checksum_sha256"] = sha256(image)
            by_filename[filename]["size_bytes"] = str(image.stat().st_size)
    with MEDIA_MANIFEST.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(manifest_rows)

    # Remove only the eight superseded active flat JSON files after all target
    # files and references have been written.
    for item in planned.values():
        item["old_json"].unlink()

    manifest_path = TASK / "tapetech-live-eight-columbia-integration-manifest.csv"
    with manifest_path.open("w", encoding="utf-8", newline="") as stream:
        fields = list(output_rows[0])
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"Integrated {len(planned)} live TapeTech records into Columbia category/model source paths.")
    print(f"Wrote {len(output_rows)} page datasets/media rows; see {manifest_path.relative_to(ROOT)}.")
    print("No WordPress production API or deployment action was called.")


if __name__ == "__main__":
    main()
