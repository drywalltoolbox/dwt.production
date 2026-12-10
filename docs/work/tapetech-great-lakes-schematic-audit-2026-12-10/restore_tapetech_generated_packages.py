"""Merge prior generated TapeTech packages into the active library without deleting sources."""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
ACTIVE = BASE / "enhanced-tapetech-library"
PRE_RESET = BASE / "enhanced-tapetech-library-pre-reset-2026-12-10"
PRIOR = BASE / "prior-review-candidates"
ALIASES = {"90T": "90TT", "85T": "85TT", "FH-TT": "FHTT", "XH-TT": "XHTT"}
SKIP_DIRS = {"diagram-pages", "parts-legend-pages", "source"}
register: list[dict[str, str]] = []


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical(name: str) -> str:
    key = name.strip().upper()
    return ALIASES.get(key, key)


def inspect_zip(path: Path, fallback: str) -> tuple[str, list[str]]:
    with ZipFile(path) as zf:
        names = [n for n in zf.namelist() if safe(n)]
        declared = ""
        for n in names:
            if n.lower().endswith("manifest.json"):
                try:
                    obj = json.loads(zf.read(n).decode("utf-8-sig"))
                    declared = obj.get("drawing", {}).get("model_or_tool", "")
                except (UnicodeDecodeError, json.JSONDecodeError):
                    pass
                if declared:
                    break
        return canonical(declared or fallback), names


def safe(member: str) -> bool:
    p = PurePosixPath(member)
    return bool(p.parts) and not p.is_absolute() and ".." not in p.parts


def copy_file(src: Path, dest: Path, source_root: Path, kind: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if not dest.is_file() or sha(src) != sha(dest):
            raise RuntimeError(f"Existing destination conflicts with source: {dest}")
    else:
        shutil.copy2(src, dest)
    register.append({"source": src.relative_to(source_root).as_posix(), "destination": dest.relative_to(BASE).as_posix(),
                     "kind": kind, "sha256": sha(src), "bytes": str(src.stat().st_size)})


def copy_directory(src: Path, dest: Path, source_root: Path) -> None:
    for f in sorted(src.rglob("*")):
        if f.is_file():
            copy_file(f, dest / f.relative_to(src), source_root, "generated_package_member")


def extract_zip(zpath: Path, dest: Path) -> None:
    with ZipFile(zpath) as zf:
        for name in zf.namelist():
            if not safe(name) or name.endswith("/"):
                continue
            target = dest.joinpath(*PurePosixPath(name).parts)
            resolved = target.resolve()
            if dest.resolve() not in resolved.parents and resolved != dest.resolve():
                raise RuntimeError(f"Unsafe ZIP member path in {zpath}: {name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            data = zf.read(name)
            if target.exists() and target.read_bytes() != data:
                raise RuntimeError(f"ZIP extraction destination conflicts with existing file: {target}")
            if not target.exists():
                target.write_bytes(data)
            register.append({"source": f"{zpath.relative_to(BASE).as_posix()}::{name}",
                             "destination": target.relative_to(BASE).as_posix(), "kind": "extracted_original_zip_member",
                             "sha256": hashlib.sha256(data).hexdigest(), "bytes": str(len(data))})


def main() -> None:
    if not ACTIVE.is_dir() or not PRE_RESET.is_dir():
        raise RuntimeError("Both active and pre-reset TapeTech directories must exist")
    for old_model in sorted(PRE_RESET.iterdir()):
        if not old_model.is_dir():
            continue
        fallback = canonical(old_model.name)
        for child in sorted(old_model.iterdir()):
            if child.name in SKIP_DIRS or child.name == "README.md":
                continue
            if child.is_dir():
                model = fallback
                manifest = next((p for p in child.rglob("manifest.json") if p.is_file()), None)
                if manifest:
                    try:
                        declared = json.loads(manifest.read_text(encoding="utf-8-sig")).get("drawing", {}).get("model_or_tool", "")
                        model = canonical(declared or model)
                    except (OSError, json.JSONDecodeError):
                        pass
                dest = ACTIVE / model / "generated-packages" / child.name
                copy_directory(child, dest, PRE_RESET)
            elif child.suffix.lower() == ".zip":
                model, names = inspect_zip(child, fallback)
                dest_zip = ACTIVE / model / "generated-package-zips" / child.name
                copy_file(child, dest_zip, PRE_RESET, "original_generated_package_zip")
                # An unpacked sibling with the same package name is already copied above.
                unpacked_sibling = old_model / child.stem
                if not unpacked_sibling.is_dir():
                    extract_zip(child, ACTIVE / model / "generated-packages" / child.stem)
            elif fallback == "07TT":
                copy_file(child, ACTIVE / fallback / "generated-package-assets" / child.name, PRE_RESET, "unbundled_generated_asset")

    for loose in sorted(PRE_RESET.glob("*.png")):
        if "07TT" in loose.name.upper():
            copy_file(loose, ACTIVE / "07TT/generated-package-assets" / loose.name, PRE_RESET, "unbundled_generated_asset")

    # 88TTE was moved aside during the prior audit. Restore its original files and folder into the active model directory.
    src_dir = PRIOR / "88TTE" / "TapeTech-88TTE-schematic-review-package"
    src_zip = PRIOR / "88TTE" / "TapeTech-88TTE-schematic-review-package.zip"
    if src_dir.is_dir():
        copy_directory(src_dir, ACTIVE / "88TTE/generated-packages" / src_dir.name, BASE)
    if src_zip.is_file():
        copy_file(src_zip, ACTIVE / "88TTE/generated-package-zips" / src_zip.name, BASE, "original_generated_package_zip")

    out = BASE / "tapetech-generated-package-merge-register.csv"
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["source", "destination", "kind", "sha256", "bytes"])
        writer.writeheader()
        writer.writerows(register)
    print(json.dumps({"merged_files": len(register), "models_with_generated_packages": len({r['destination'].split('/')[1] for r in register}),
                      "restored_package_folders": sum("generated_package_member" in r["kind"] for r in register),
                      "original_zip_files_preserved": sum("original_generated_package_zip" == r["kind"] for r in register),
                      "register": out.relative_to(BASE).as_posix()}, indent=2))


if __name__ == "__main__":
    main()
