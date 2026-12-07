#!/usr/bin/env python3
"""Prune Columbia's active PDF archive to audited current schematics.

Dry-run by default. Reads the Columbia rows in the reviewed schematic version
audit, preserves all removed-file provenance in a CSV, and requires --apply to
move/delete source PDFs and rewrite active manifests.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "products/launch/media/schematics/columbia_official"
NZ = LIB / "new_zealand_downloads_2026-12-07"
AUDIT = ROOT / "products/launch/media/schematics/partner_review_print_library/schematic-version-audit.csv"
HISTORY = LIB / "cleanup-history-2026-12-07.csv"
NZ_BODY_NAME = "180_Grip_Extendable_Box_Handle.pdf"
NZ_BODY_URL = "https://www.columbiatools.co.nz/cdn/shop/files/180_Grip_Extendable_Box_Handle.pdf?v=15703238471339766157"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="perform the validated cleanup")
    args = ap.parse_args()
    manifest_path = LIB / "official-resource-manifest.csv"
    nz_manifest_path = NZ / "official-resource-manifest.csv"
    manifest, nz_manifest, audit = read_csv(manifest_path), read_csv(nz_manifest_path), read_csv(AUDIT)
    if HISTORY.is_file() and len(manifest) == 55 and not list(NZ.glob("*.pdf")):
        print("Cleanup is already applied: 55 active PDFs and source history present.")
        return 0
    selected = {r["source_filename"]: r for r in audit if r["brand"] == "Columbia" and r["selection_status"] == "SELECTED_CURRENT_PRINT"}
    if len(selected) != 54 or len(manifest) != 96 or len(nz_manifest) != 47:
        raise SystemExit(f"Unexpected inventory/audit counts: selected={len(selected)}, root={len(manifest)}, NZ={len(nz_manifest)}")
    root_by_file = {r["local_filename"]: r for r in manifest}
    if len(root_by_file) != len(manifest) or not set(selected).issubset(root_by_file):
        raise SystemExit("Selected audit entries do not map one-to-one to the official manifest.")
    for filename, row in root_by_file.items():
        file = LIB / filename
        if not file.is_file() or sha(file) != row["sha256"]:
            raise SystemExit(f"Missing or changed root source PDF: {file}")
    for row in nz_manifest:
        file = NZ / row["local_path"] if row["local_path"] else None
        if not file or not file.is_file() or sha(file) != row["sha256"]:
            raise SystemExit(f"Missing or changed NZ source PDF: {row.get('local_path')}")

    body_row = next(r for r in nz_manifest if r["local_path"] == NZ_BODY_NAME)
    body_source = NZ / NZ_BODY_NAME
    body_target = LIB / NZ_BODY_NAME
    body_hash = sha(body_source)
    if body_target.exists() and sha(body_target) != body_hash:
        raise SystemExit(f"Refusing to overwrite different existing PDF: {body_target}")

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    history: list[dict[str, str]] = []
    audit_by_file = {r["source_filename"]: r for r in audit if r["brand"] == "Columbia"}
    for filename, row in root_by_file.items():
        a = audit_by_file.get(filename, {})
        keep = filename in selected
        title = row["title"]
        if filename == "180_Grip_Extendable_Box_Handle_Extension.pdf":
            title = "180 Grip Extendable Box Handle Extension"
        history.append({"original_path": f"columbia_official/{filename}", "title": title,
            "source_url": row["source_url"], "sha256": row["sha256"], "bytes": row["bytes"],
            "action": "RETAIN_CURRENT" if keep else ("REMOVE_DUPLICATE" if a.get("selection_status") == "CONSOLIDATED_IDENTICAL_SOURCE" else ("REMOVE_SUPERSEDED" if a.get("selection_status") == "EXCLUDED_SUPERSEDED" else "REMOVE_NON_SCHEMATIC")),
            "replacement": a.get("retained_replacement", ""), "source_note": "Official Columbia US source; selection follows reviewed version audit."})
    for row in nz_manifest:
        name = row["local_path"]
        if name == NZ_BODY_NAME:
            action, replacement, note = "MOVE_TO_ACTIVE_LIBRARY", NZ_BODY_NAME, "Unique correct body schematic; NZ source page provides the only verified body drawing. Preserved as latest available for this component."
        elif "Manual" in row["title"] or "Guide" in row["title"] or row["title"] in {"English", "Spanish"}:
            action, replacement, note = "REMOVE_NON_SCHEMATIC", "", "Manual/guide excluded from active schematic-only library."
        else:
            action, replacement, note = "REMOVE_REDUNDANT_OR_OLDER", "See matching active title/source in root manifest", "Older or redundant NZ source retained here only as provenance; source title/hash captured."
        history.append({"original_path": f"columbia_official/new_zealand_downloads_2026-12-07/{name}", "title": row["title"],
            "source_url": row["source_url"], "sha256": row["sha256"], "bytes": row["bytes"], "action": action,
            "replacement": replacement, "source_note": note})

    keep_rows = [root_by_file[name].copy() for name in selected]
    extension = next(r for r in keep_rows if r["local_filename"] == "180_Grip_Extendable_Box_Handle_Extension.pdf")
    labels = json.loads(extension["link_labels"])
    labels.insert(0, {"title": "180 Grip Extendable Box Handle Extension", "section": "FLAT BOX HANDLES – HYDRA REACH", "type": "Schematic"})
    extension["title"] = "180 Grip Extendable Box Handle Extension"
    extension["link_labels"] = json.dumps(labels, ensure_ascii=False, separators=(",", ":"))
    body_manifest = {"title": "180 Grip Extendable Box Handle", "section": "FLAT BOX HANDLES – HYDRA REACH", "resource_type": "Schematic",
        "page_count": body_row["pages"], "source_url": body_row["source_url"], "local_filename": NZ_BODY_NAME,
        "local_relative_path": f"products/launch/media/schematics/columbia_official/{NZ_BODY_NAME}", "bytes": body_row["bytes"],
        "sha256": body_hash, "link_labels": json.dumps([{"title": "180 Grip Extendable Box Handle", "section": "FLAT BOX HANDLES – HYDRA REACH", "type": "Schematic"}], ensure_ascii=False, separators=(",", ":")),
        "fetch_status": "downloaded_and_pdf_parsed"}
    keep_rows.append(body_manifest)

    source_json_path = LIB / "source_page_resources.json"
    source_data = json.loads(source_json_path.read_text(encoding="utf-8"))
    keep_urls = {r["source_url"] for r in keep_rows if r is not body_manifest}
    resources = [r for r in source_data["resources"] if r["url"] in keep_urls]
    extension_url = extension["source_url"]
    for resource in resources:
        if resource["url"] == extension_url:
            resource["references"] = labels
    resources.append({"url": NZ_BODY_URL, "references": [{"title": body_manifest["title"], "section": body_manifest["section"], "type": "Schematic"}]})
    source_data.update({"captured_at": "2026-12-07", "resources": resources})

    history_fields = ["original_path", "title", "source_url", "sha256", "bytes", "action", "replacement", "source_note"]
    if len(history) != 143 or len(keep_rows) != 55 or len(resources) != 55:
        raise SystemExit(f"Internal count check failed: history={len(history)} retained={len(keep_rows)} resources={len(resources)}")
    print(f"Planned: retain 55 schematic PDFs; remove 88 files and move one NZ PDF; record {len(history)} source paths.")
    if not args.apply:
        print("Dry run only. Re-run with --apply to make these changes.")
        return 0
    if HISTORY.exists():
        raise SystemExit(f"Cleanup history already exists; refusing to overwrite: {HISTORY}")
    write_csv(HISTORY, history, history_fields)
    if not body_target.exists():
        shutil.copy2(body_source, body_target)
    if sha(body_target) != body_hash:
        raise SystemExit("NZ body PDF copy integrity check failed; no source PDFs removed.")
    write_csv(manifest_path, keep_rows, list(manifest[0]))
    source_json_path.write_text(json.dumps(source_data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    for filename in root_by_file:
        if filename not in selected:
            (LIB / filename).unlink()
    for row in nz_manifest:
        (NZ / row["local_path"]).unlink()
    for row in nz_manifest:
        row["local_path"] = ""
        row["status"] = "archived_metadata_only"
        row["source_note"] = (row.get("source_note", "") + " Source PDF pruned from active archive; see parent cleanup-history-2026-12-07.csv.").strip()
    write_csv(nz_manifest_path, nz_manifest, list(nz_manifest[0]))
    summary_path = NZ / "archive-summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary.update({"saved": 0, "pruned_from_active_archive": 47, "retained_source_metadata_rows": 47,
        "active_pdf_files": 0, "unique_pdf_links": 47, "total_pdf_pages": 0,
        "cleanup_history": "../cleanup-history-2026-12-07.csv", "note": "Original PDFs were audited; current schematic records are in the parent Columbia library. The unique valid extendable box handle body drawing was moved to the parent library."})
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
