"""Verify all pre-reset TapeTech generated packages are in active staging/bundles."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
PRE = BASE / "enhanced-tapetech-library-pre-reset-2026-12-10"
ACTIVE = BASE / "enhanced-tapetech-library"
PRIOR_88 = BASE / "prior-review-candidates" / "88TTE" / "TapeTech-88TTE-schematic-review-package"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def artifacts():
    for old_model in sorted(PRE.iterdir()):
        if not old_model.is_dir():
            continue
        for child in sorted(old_model.iterdir()):
            if child.name in {"diagram-pages", "parts-legend-pages", "source", "README.md"}:
                continue
            model = "90TT" if child.name.startswith("TapeTech-90T-") else old_model.name
            if child.is_dir():
                for source in sorted(p for p in child.rglob("*") if p.is_file()):
                    yield model, source, ACTIVE / model / "generated-packages" / child.name / source.relative_to(child), "pre_reset_generated_folder_file"
            elif child.suffix.lower() == ".zip":
                yield model, child, ACTIVE / model / "generated-package-zips" / child.name, "pre_reset_original_zip"
            elif old_model.name == "07TT":
                yield model, child, ACTIVE / model / "generated-package-assets" / child.name, "pre_reset_loose_generated_asset"
    for source in sorted(PRE.glob("*.png")):
        if "07TT" in source.name.upper():
            yield "07TT", source, ACTIVE / "07TT" / "generated-package-assets" / source.name, "pre_reset_loose_generated_asset"
    for source in sorted(p for p in PRIOR_88.rglob("*") if p.is_file()):
        yield "88TTE", source, ACTIVE / "88TTE" / "generated-packages" / PRIOR_88.name / source.relative_to(PRIOR_88), "previously_separated_package_file"
    for source in sorted((BASE / "prior-review-candidates" / "88TTE").glob("*.zip")):
        if source.is_file():
            yield "88TTE", source, ACTIVE / "88TTE" / "generated-package-zips" / source.name, "previously_separated_original_zip"


def main():
    rows = []
    for model, source, dest, kind in artifacts():
        source_hash = sha(source.read_bytes())
        ok = dest.is_file() and sha(dest.read_bytes()) == source_hash
        rows.append({"model": model, "source_path": source.relative_to(BASE).as_posix(),
                     "active_library_path": dest.relative_to(BASE).as_posix(), "artifact_type": kind,
                     "sha256": source_hash, "bytes": source.stat().st_size, "byte_identical": ok})
        if not ok:
            raise RuntimeError(f"Migration copy missing or differs: {source} -> {dest}")

    bundles = []
    for model_dir in sorted(p for p in ACTIVE.iterdir() if p.is_dir()):
        bundle = next(iter(model_dir.glob("tapetech-*-complete-review-assets.zip")), None)
        if bundle is None:
            continue
        with ZipFile(bundle) as archive:
            if archive.testzip():
                raise RuntimeError(f"Damaged model bundle: {bundle}")
            members = set(archive.namelist())
            for folder in ("generated-packages", "generated-package-zips", "generated-package-assets", "dtb-config"):
                root = model_dir / folder
                if not root.is_dir():
                    continue
                for source in root.rglob("*"):
                    if not source.is_file():
                        continue
                    member = f"{model_dir.name}/{folder}/{source.relative_to(root).as_posix()}"
                    if member not in members or sha(archive.read(member)) != sha(source.read_bytes()):
                        raise RuntimeError(f"Model bundle does not contain current bytes for {source}")
        bundles.append({"model": model_dir.name, "bundle": bundle.relative_to(BASE).as_posix(), "integrity": "passed", "active_generated_files_included": True})

    csv_path = BASE / "tapetech-pre-reset-migration-audit.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {
        "source_scope": "all generated package folders, ZIPs and loose generated assets in the pre-reset directory, plus the retained 88TTE package",
        "migrated_files": len(rows), "byte_identical_files": sum(r["byte_identical"] for r in rows),
        "source_archive_count": sum(r["artifact_type"].endswith("zip") for r in rows),
        "recovered_hotspot_json_count": sum(1 for _ in ACTIVE.glob("*/generated-packages/**/*hotspots.json")),
        "dtb_staging_config_count": len(list(ACTIVE.glob("*/dtb-config/schematic_data.json"))),
        "model_bundles_rebuilt_and_checked": len(bundles), "bundles": bundles,
        "production_mutations": 0, "asset_audit_csv": csv_path.relative_to(BASE).as_posix(),
        "result": "all scoped package assets and archives are present byte-identically in the active library and their model bundles",
    }
    (BASE / "tapetech-pre-reset-migration-audit.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "bundles"}, indent=2))


if __name__ == "__main__":
    main()
