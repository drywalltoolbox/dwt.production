#!/usr/bin/env python3
"""Stage TapeTech v2 review datasets in Columbia's category/model layout.

Outputs remain inside the enhanced library and are deliberately not placed in
frontend/public/brands, where the DTB hotspot migration reader discovers data.
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path, PurePosixPath
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "enhanced-tapetech-library"
CONFIG = ROOT / "tapetech-dtb-record-integration-config.csv"
SCHEMA = json.loads(Path("frontend/public/brands/schematic_data.schema.json").read_text(encoding="utf-8"))
STAGING = "dtb-config/columbia-style-review"
OUT = ROOT / "tapetech-columbia-style-staging-manifest.csv"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def migration_blockers(document: dict) -> list[str]:
    """Flag obvious source-data defects without changing the v2 contract."""
    blockers = []
    parts = document.get("parts_catalog", [])
    if not parts:
        blockers.append("empty_parts_catalog")
    if not document.get("hotspots"):
        blockers.append("no_hotspots")
    for part in parts:
        label = str(part.get("display_id", "")).strip()
        name = str(part.get("name", "")).strip().casefold()
        qty = part.get("quantity")
        if name in {"part number description", "part number", "unknown part"}:
            blockers.append(f"generic_part_name:{label or part.get('part_id', 'unknown')}")
        if qty is not None and (not isinstance(qty, (int, float)) or qty < 0 or qty > 100):
            blockers.append(f"implausible_quantity:{label or part.get('part_id', 'unknown')}={qty}")
    part_ids = {str(p.get("part_id", "")) for p in parts}
    for hotspot in document.get("hotspots", []):
        if hotspot.get("part_ref") not in part_ids:
            blockers.append(f"unresolved_part_ref:{hotspot.get('hotspot_id', 'unknown')}")
    for error in Draft7Validator(SCHEMA).iter_errors(document):
        path = "/".join(str(item) for item in error.absolute_path) or "$"
        blockers.append(f"schema_invalid:{path}:{error.message}")
    return sorted(set(blockers))


def main() -> None:
    rows = []
    with CONFIG.open(encoding="utf-8-sig", newline="") as handle:
        configs = list(csv.DictReader(handle))
    for config in configs:
        model = config["great_lakes_model"]
        library_model = {"08TT": "08TT"}.get(model, model)
        source_candidates = [
            LIB / library_model / "dtb-config/manual-source-visual-review/schematic_data.json",
            LIB / library_model / "dtb-config/corrected-review/schematic_data.json",
            LIB / library_model / "dtb-config/source-pdf-derived/schematic_data.json",
        ]
        source = next((path for path in source_candidates if path.is_file()), source_candidates[-1])
        if not source.is_file():
            rows.append({"model": model, "canonical_record_id": config["canonical_record_id"], "category_group": config["category_group"], "columbia_category": config["columbia_category"], "target_source_json": config["planned_columbia_style_source_json"], "selected_source_dataset": "", "staged_path": "", "source_sha256": "", "staged_sha256": "", "status": "missing_source_vector_review_draft"})
            continue
        relative_target = Path(config["planned_columbia_style_source_json"])
        target = LIB / library_model / STAGING / relative_target
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        # Preserve the canonical v2 schema exactly; review state is recorded in
        # this external manifest so no non-schema keys enter the dataset.
        document = json.loads(target.read_text(encoding="utf-8"))
        blockers = migration_blockers(document)
        staged_assets = []
        for page in document.get("diagram", {}).get("pages", []):
            image_src = page.get("image", {}).get("src", "")
            relative_asset = PurePosixPath(image_src)
            if relative_asset.is_absolute() or ".." in relative_asset.parts or not relative_asset.parts:
                raise ValueError(f"Unsafe image.src for {model}: {image_src!r}")
            source_asset = source.parent.joinpath(*relative_asset.parts)
            if not source_asset.is_file():
                raise FileNotFoundError(f"Missing referenced source asset for {model}: {source_asset}")
            target_asset = target.parent.joinpath(*relative_asset.parts)
            target_asset.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source_asset, target_asset)
            staged_assets.append({"src": image_src, "sha256": sha(target_asset), "bytes": target_asset.stat().st_size})
        rows.append({"model": model, "canonical_record_id": config["canonical_record_id"], "category_group": config["category_group"], "columbia_category": config["columbia_category"], "target_source_json": config["planned_columbia_style_source_json"], "selected_source_dataset": source.relative_to(LIB).as_posix(), "staged_path": target.relative_to(LIB).as_posix(), "source_sha256": sha(source), "staged_sha256": sha(target), "status": "review_only_v2_staged", "migration_blockers": json.dumps(blockers, separators=(",", ":")), "staged_asset_count": len(staged_assets), "staged_assets_json": json.dumps(staged_assets, separators=(",", ":"))})
    fields = list(rows[0]) if rows else []
    with OUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    summary = {"models_configured": len(rows), "review_datasets_staged": sum(r["status"] == "review_only_v2_staged" for r in rows), "datasets_with_migration_blockers": sum(bool(json.loads(r.get("migration_blockers", "[]"))) for r in rows), "migration_blocker_count": sum(len(json.loads(r.get("migration_blockers", "[]"))) for r in rows), "staged_page_assets": sum(int(r.get("staged_asset_count", 0)) for r in rows), "columbia_source_category_counts": dict(sorted(Counter(r["columbia_category"] for r in rows).items())), "manual_source_trace_datasets_selected": [r["model"] for r in rows if "manual-source-visual-review" in r.get("selected_source_dataset", "")], "missing_source_drafts": sum(r["status"] != "review_only_v2_staged" for r in rows), "staging_root": STAGING, "inside_live_source_roots": False, "production_approved": False, "production_mutations": 0, "manifest": OUT.name}
    (ROOT / "tapetech-columbia-style-staging-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
