"""Audit TapeTech Great Lakes assets against DTB's current schematic contract."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image
from jsonschema import Draft7Validator

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
LIB = BASE / "enhanced-tapetech-library"
DATA_ROOT = ROOT / "frontend/public/brands/TapeTech/Schematics"
SOURCE_MANIFEST = BASE / "great-lakes-tapetech-schematic-manifest.csv"
PAGE_MANIFEST = BASE / "great-lakes-enhanced-page-manifest.csv"
CROSSWALK = BASE / "tapetech-dtb-architecture-crosswalk.csv"
PROD_MANIFEST = ROOT / "products/launch/media/schematics/diagrams/schematic_source_manifest.csv"
SCHEMA_PATH = ROOT / "frontend/public/brands/schematic_data.schema.json"
CANDIDATE_DIR = BASE / "prior-review-candidates/88TTE/TapeTech-88TTE-schematic-review-package"
BUNDLE_REGISTER = BASE / "tapetech-model-bundle-register.csv"
CANDIDATE_REGISTER = BASE / "tapetech-review-candidate-register.csv"
SOURCE_CATEGORY_FOLDERS = {
    "Automatic Tapers": "AutomaticTapers",
    "Corner Tools": "CornerBoxes",
    "Pumps": "Pumps",
    "Handles": "Handles",
    "Finishing Boxes": "FinishingBoxes",
}
SOURCE_MODEL_CATEGORIES = {
    "08TT": "Applicators",
    "CA07TT": "Applicators",
    "15TTE": "CornerRollers",
    "40TT": "CornerBoxes",
    "42TT": "CornerBoxes",
    "45TT": "CornerBoxes",
    "48TT": "CornerBoxes",
    "48XTT": "CornerBoxes",
}
SOURCE_MODEL_FOLDERS = {
    "08TT": "CA08TT",
    "80TT": "80XXTT",
    "81TT": "81XXTT",
    "85TT": "85T",
    "90TT": "90T",
}


def planned_columbia_style_source_json(model: str, x: dict[str, str]) -> str:
    """Return the current Columbia-style category/model source path for TapeTech."""
    category = SOURCE_MODEL_CATEGORIES.get(model, SOURCE_CATEGORY_FOLDERS.get(x["canonical_category_group"]))
    if not category:
        raise ValueError(f"No Columbia-style source category folder for {model}: {x['canonical_category_group']}")
    model_folder = SOURCE_MODEL_FOLDERS.get(model, model)
    return f"brands/TapeTech/Schematics/{category}/{model_folder}/schematic_data.json"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    fields = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    source_rows = {r["model"]: r for r in read_csv(SOURCE_MANIFEST) if r["scope"] == "IN_SCOPE"}
    crosswalk = {r["great_lakes_model"]: r for r in read_csv(CROSSWALK)}
    pages = read_csv(PAGE_MANIFEST)
    prod = read_csv(PROD_MANIFEST)
    bundles = read_csv(BUNDLE_REGISTER) if BUNDLE_REGISTER.exists() else []
    candidate_register = read_csv(CANDIDATE_REGISTER) if CANDIDATE_REGISTER.exists() else []
    schema_validator = Draft7Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8-sig")))
    candidate_manifest = json.loads((CANDIDATE_DIR / "manifest.json").read_text(encoding="utf-8")) if CANDIDATE_DIR.exists() else {}
    candidate_validation = json.loads((CANDIDATE_DIR / "qa/validation.json").read_text(encoding="utf-8")) if CANDIDATE_DIR.exists() else {}
    prod_by_name = {r["filename"]: r for r in prod if r["brand"].lower() == "tapetech"}
    prod_by_record_page = {(r["schematic_id"], int(r["page"])): r for r in prod if r["brand"].lower() == "tapetech"}

    page_map: list[dict[str, object]] = []
    model_audit: list[dict[str, object]] = []
    integration: list[dict[str, object]] = []
    issues: list[str] = []

    for model, src in sorted(source_rows.items()):
        x = crosswalk[model]
        data_path = ROOT / x["existing_json"] if x["existing_json"] else None
        data = json.loads(data_path.read_text(encoding="utf-8-sig")) if data_path and data_path.is_file() else None
        schema_ver = str(data.get("schema_version", "missing")) if data else "missing"
        parts = (data.get("parts_catalog") or data.get("parts") or []) if data else []
        hotspots = data.get("hotspots", []) if data else []
        pages_cfg = (data.get("diagram", {}).get("pages", []) or []) if data else []
        if data and not pages_cfg:
            pages_cfg = [{"page": n} for n in (data.get("diagramPages") or [])]
        refs = {p.get("part_ref") for p in hotspots}
        part_ids = {p.get("part_id") for p in parts}
        dangling = sum(ref not in part_ids for ref in refs)
        duplicate_hotspot_ids = len(hotspots) - len({h.get("hotspot_id") for h in hotspots})
        schema_errors = list(schema_validator.iter_errors(data)) if data and schema_ver == "2.0" else []
        page_nums = [p.get("page") for p in pages_cfg]
        old_name_refs = [p.get("image", {}).get("src", "") for p in pages_cfg]
        model_pages = [p for p in pages if p["model"] == model]
        planned_source_json = planned_columbia_style_source_json(model, x)
        diagram_pages = [p for p in model_pages if p["page_role"] == "diagram"]
        legend_pages = [p for p in model_pages if p["page_role"] == "parts_legend"]
        pdf = BASE / "great-lakes-source-pdfs" / src["local_filename"]
        pdf_ok = pdf.is_file() and sha(pdf) == src["sha256"]
        model_folder = LIB / model
        model_pdf_copy = model_folder / "source" / src["local_filename"]
        pdf_copy_ok = model_pdf_copy.is_file() and sha(model_pdf_copy) == src["sha256"]
        canonical_candidates = []
        collisions = []
        canonical_suffix = x["canonical_dtb_record_id"].removeprefix("tapetech-")
        canonical_schematic_id = "tapetech_" + canonical_suffix
        diagram_page_index = {int(dp["source_pdf_page"]): n for n, dp in enumerate(diagram_pages, start=1)}
        for dp in diagram_pages:
            old_media = prod_by_record_page.get((canonical_schematic_id, diagram_page_index[int(dp["source_pdf_page"])]))
            if old_media:
                media_path = ROOT / "products/launch/media/schematics/diagrams" / old_media["filename"]
                collisions.append(media_path.relative_to(ROOT).as_posix())
                canonical_candidates.append(old_media["filename"])

        model_audit.append({
            "great_lakes_model": model,
            "canonical_record_id": x["canonical_dtb_record_id"],
            "record_json": x["existing_json"],
            "record_file_exists": bool(data),
            "current_schema_version": schema_ver,
            "current_page_count": len(pages_cfg),
            "source_diagram_pages": len(diagram_pages),
            "current_parts_count": len(parts),
            "current_hotspots_count": len(hotspots),
            "dangling_hotspot_part_refs": dangling,
            "duplicate_hotspot_ids": duplicate_hotspot_ids,
            "current_v2_schema_validation": ("valid" if not schema_errors else "invalid") if schema_ver == "2.0" else "legacy_or_missing",
            "current_v2_schema_error_count": len(schema_errors),
            "source_parts_legend_pages": len(legend_pages),
            "source_pdf_hash_verified": pdf_ok,
            "source_pdf_copy_hash_verified": pdf_copy_ok,
            "existing_production_media_pages_for_record": len(collisions),
            "existing_production_media_paths": ";".join(collisions),
            "prior_candidate_occurrences": candidate_validation.get("counts", {}).get("source_occurrences", 0) if model == "88TTE" else "",
            "prior_candidate_verified_mappings": candidate_validation.get("counts", {}).get("verified_mappings", 0) if model == "88TTE" else "",
            "prior_candidate_geometry_status": candidate_validation.get("checks", {}).get("mechanical_geometry", {}).get("status", "") if model == "88TTE" else "",
            "prior_candidate_leader_status": candidate_validation.get("checks", {}).get("leader_targets", {}).get("status", "") if model == "88TTE" else "",
            "disposition": "review_before_replacing_existing_record" if data else "new_record_candidate",
            "evidence_state": "asset_and_identity_audited_callouts_not_visually_verified",
        })

        for row in model_pages:
            asset = BASE / row["output_webp"]
            with Image.open(asset) as im:
                dimensions = f"{im.width}x{im.height}"
                image_format = im.format
            render_hash_ok = sha(asset) == row["output_sha256"]
            prod_name = Path(row["output_webp"]).name
            prod_row = prod_by_name.get(prod_name)
            page_map.append({
                "great_lakes_model": model,
                "canonical_record_id": x["canonical_dtb_record_id"],
                "canonical_group": x["canonical_category_group"],
                "columbia_category": SOURCE_MODEL_CATEGORIES.get(model, SOURCE_CATEGORY_FOLDERS.get(x["canonical_category_group"], "")),
                "source_pdf": src["local_filename"],
                "source_pdf_sha256": src["sha256"],
                "source_pdf_page": row["source_pdf_page"],
                "page_role": row["page_role"],
                "diagram_page_index": diagram_page_index.get(int(row["source_pdf_page"]), ""),
                "related_source_pages": row["related_parts_legend_pages"] if row["page_role"] == "diagram" else row["related_diagram_pages"],
                "work_asset": row["output_webp"],
                "work_asset_sha256": row["output_sha256"],
                "dimensions": dimensions,
                "format": image_format,
                "work_render_hash_verified": render_hash_ok,
                "current_dtb_source_json": x["existing_json"],
                "planned_columbia_style_source_json": planned_source_json,
                "current_dtb_page_numbers": ";".join(map(str, page_nums)),
                "current_dtb_image_src_names": ";".join(old_name_refs),
                "existing_production_media_match": (prod_by_record_page.get((canonical_schematic_id, diagram_page_index[int(row["source_pdf_page"])])) or {}).get("filename", "") if row["page_role"] == "diagram" else "",
                "existing_production_media_sha256": (prod_by_record_page.get((canonical_schematic_id, diagram_page_index[int(row["source_pdf_page"])])) or {}).get("checksum_sha256", "") if row["page_role"] == "diagram" else "",
                "planned_canonical_media_filename": ((prod_by_record_page.get((canonical_schematic_id, diagram_page_index[int(row["source_pdf_page"])])) or {}).get("filename") or f"{canonical_schematic_id}_sch-page-{diagram_page_index[int(row['source_pdf_page'])]:03d}.webp") if row["page_role"] == "diagram" else "",
                "replacement_state": "do_not_overwrite_without_approved_art_and_coordinate_rebuild" if row["page_role"] == "diagram" and prod_by_record_page.get((canonical_schematic_id, diagram_page_index[int(row["source_pdf_page"])])) else ("new_manifest_row_candidate_requires_canonical_filename_review" if row["page_role"] == "diagram" else "source_evidence_only_not_a_diagram_page"),
            })

        integration.append({
            "great_lakes_model": model,
            "canonical_record_id": x["canonical_dtb_record_id"],
            "api_brand_id": "tape-tech",
            "category_group": x["canonical_category_group"],
            "columbia_category": SOURCE_MODEL_CATEGORIES.get(model, SOURCE_CATEGORY_FOLDERS.get(x["canonical_category_group"], "")),
            "source_pdf": src["local_filename"],
            "source_pdf_sha256": src["sha256"],
            "record_source_json": x["existing_json"],
            "planned_columbia_style_source_json": planned_source_json,
            "diagram_pages": ";".join(r["source_pdf_page"] for r in diagram_pages),
            "parts_legend_pages": ";".join(r["source_pdf_page"] for r in legend_pages),
            "current_record_schema": schema_ver,
            "current_record_pages": len(pages_cfg),
            "required_action": "retain canonical identity; rebuild page definitions and occurrence hotspots from source; exact-match catalog only",
        })

    write_csv(BASE / "tapetech-dtb-page-integration-map.csv", page_map)
    write_csv(BASE / "tapetech-dtb-record-audit.csv", model_audit)
    write_csv(BASE / "tapetech-dtb-record-integration-config.csv", integration)

    summary = {
        "scope": "Great Lakes TapeTech in-scope set",
        "models": len(model_audit),
        "distinct_planned_columbia_style_source_json_paths": len({row["planned_columbia_style_source_json"] for row in integration}),
        "source_pages": len(page_map),
        "drawing_pages": sum(p["page_role"] == "diagram" for p in page_map),
        "legend_pages": sum(p["page_role"] == "parts_legend" for p in page_map),
        "existing_records": sum(bool(m["record_file_exists"]) for m in model_audit),
        "new_record_candidates": sum(not bool(m["record_file_exists"]) for m in model_audit),
        "existing_data_files_with_legacy_schema": sum(m["current_schema_version"] != "2.0" for m in model_audit if m["record_file_exists"]),
        "existing_records_with_dangling_refs": sum(m["dangling_hotspot_part_refs"] > 0 for m in model_audit),
        "existing_records_with_duplicate_hotspot_ids": sum(m["duplicate_hotspot_ids"] > 0 for m in model_audit),
        "current_v2_records_invalid_against_repository_schema": sum(m["current_v2_schema_validation"] == "invalid" for m in model_audit),
        "current_v2_schema_validation_errors": sum(m["current_v2_schema_error_count"] for m in model_audit),
        "source_hashes_verified": sum(bool(m["source_pdf_hash_verified"]) for m in model_audit),
        "model_source_pdf_copies_hash_verified": sum(bool(m["source_pdf_copy_hash_verified"]) for m in model_audit),
        "work_render_hashes_verified": sum(bool(p["work_render_hash_verified"]) for p in page_map),
        "records_requiring_artwork_review": sum(m["existing_production_media_pages_for_record"] > 0 for m in model_audit),
        "prior_88tte_candidate_occurrences": candidate_validation.get("counts", {}).get("source_occurrences", 0),
        "prior_88tte_candidate_verified_mappings": candidate_validation.get("counts", {}).get("verified_mappings", 0),
        "model_zip_bundles": len(bundles),
        "model_zip_bundles_with_archive_integrity_check": sum(r.get("zip_integrity_check") == "passed" for r in bundles),
        "prior_candidate_package_representations": len(candidate_register),
        "prior_candidate_unique_model_identities": len({(r["model"], r["candidate_id"]) for r in candidate_register}),
        "production_mutations": 0,
        "hotspot_coordinates_claimed_verified": 0,
    }
    (BASE / "tapetech-dtb-integration-audit.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    report = [
        "# TapeTech DTB Architecture Fit Audit", "",
        "## Scope and result", "",
        f"The Great Lakes scope is mapped to the existing DTB schematic contract: {summary['models']} model identities, {summary['drawing_pages']} drawing pages, and {summary['legend_pages']} parts-list pages. Every page points to its source PDF/hash, canonical DTB record ID, source JSON path, source-page relationships, and any existing production media filename/hash.", "",
        "This is a source-to-architecture integration configuration. The established owner remains `dtb-schematics`; API brand ID remains `tape-tech`; existing record IDs/categories are preserved. No schema, runtime code, WordPress record, or production media was changed.", "",
        "## Architecture fit decisions", "",
        "- Keep one DTB schematic record per canonical tool/model family, not per Great Lakes listing label or page.",
        "- Use the current v2 `diagram.pages`, `parts_catalog`, and occurrence-level `hotspots` contract; do not add a parallel source format or domain.",
        "- Keep source PDFs and full-page lossless reference renders in this task package. They are evidence/source assets, not yet approved production diagram images.",
        "- Keep each list/legend page related to its model's drawing pages through the page integration map; do not turn BOM rows into hotspot occurrences unless the drawing itself provides a callout.",
        "- Preserve current record identities for 08TT→CA08TT, 80TT→80XXTT, 81TT→81XXTT, 85TT→85T, and 90TT→90T; keep 15TTE distinct from 17TT.",
        "- Group 76TT pump, 85T gooseneck, and 90T filler adapter under the existing `Pumps` category group.",
        "- Product references must be exact authoritative catalog matches. No product URL, SKU, or relationship is inferred here.", "",
        "## Columbia implementation parity", "",
        "TapeTech's replacement source JSONs are planned under `frontend/public/brands/TapeTech/Schematics/{category}/{model}/schematic_data.json`, matching the category/model directory structure already used by Columbia (for example `brands/Columbia/Schematics/Angleheads/AngleHead/schematic_data.json`). The exact per-model paths are recorded in `planned_columbia_style_source_json` in both integration maps. The existing TapeTech source paths remain in their separate current-state columns for auditability; no legacy data is overwritten by generating this crosswalk.",
        "Production diagram pages will continue using the existing canonical WebP naming and `products/launch/media/schematics/diagrams/schematic_source_manifest.csv` contract. Backend records, category/display metadata, exact product links, lifecycle publication, and public API responses remain owned by the existing `dtb-schematics` architecture; the storefront continues to consume that API. This crosswalk changes no runtime or build architecture.",
        f"The {summary['models']} scoped records map to {summary['distinct_planned_columbia_style_source_json_paths']} distinct Columbia-style source JSON paths. 08TT and CA08TT resolve to one canonical record/path; 80TT/81TT, 85TT, and 90TT use their established canonical model folder names.", "",
        "## Audit counts", "",
        f"- Existing DTB records: {summary['existing_records']} of {summary['models']}; new record candidates: {summary['new_record_candidates']}.",
        f"- Existing record files with legacy schema shape: {summary['existing_data_files_with_legacy_schema']}.",
        f"- Existing in-scope v2 records failing `schematic_data.schema.json`: {summary['current_v2_records_invalid_against_repository_schema']} records / {summary['current_v2_schema_validation_errors']} validation errors.",
        f"- Source PDF hashes verified against captured manifest: {summary['source_hashes_verified']} of {summary['models']}.",
        f"- Per-model source PDF copies hash-verified: {summary['model_source_pdf_copies_hash_verified']} of {summary['models']}; work page renders hash-verified: {summary['work_render_hashes_verified']} of {summary['source_pages']}.",
        f"- Records with existing production media assets requiring coordinate-safe replacement: {summary['records_requiring_artwork_review']}.",
        "- Every current hotspot map must be rebuilt or remeasured against the approved isolated artwork; this audit does not assert any source callout/leader as visually verified.", "",
        "The v2 schema findings are source-data defects to resolve in the mapped records: keep exact printed callout and quantity separate from the canonical `part_id`/`part_ref`, use a stable permitted identifier for each part identity, and preserve duplicate printed occurrences as separate hotspot IDs. Do not silently rewrite these existing files or normalize identity from proximity/OCR alone.", "",
        "## Files", "",
        "- `tapetech-model-bundle-register.csv`: per-record ZIP path, SHA-256, byte size, page counts, candidate count, and schema status.",
        "- `tapetech-review-candidate-register.csv`: every prior generated review artifact and its recorded coverage, geometry, leader, and approval state.",
        "- `tapetech-model-bundle-summary.json`: aggregate count of all per-model packages and included source pages.",
        "- `tapetech-dtb-record-integration-config.csv`: canonical identity, current source path, planned Columbia-style source path, and page-role configuration for each model.",
        "- `tapetech-dtb-page-integration-map.csv`: all source PDF pages, work assets, source hashes, current and planned source JSON paths, and production filename collision evidence.",
        "- `tapetech-dtb-record-audit.csv`: current source JSON schema/page/parts/hotspot counts and structural findings.",
        "- `enhanced-tapetech-library/`: source PDFs and complete lossless page renders, not approved isolated/redrawn production artwork.", "",
        "## Per-model ZIP packages", "",
        f"The active model directories contain {summary['model_zip_bundles']} complete ZIP bundles, covering all {summary['source_pages']} source PDF pages. {summary['model_zip_bundles_with_archive_integrity_check']} of {summary['model_zip_bundles']} passed ZIP integrity checks. The bundles include {summary['prior_candidate_unique_model_identities']} distinct prior candidate identities across {summary['prior_candidate_package_representations']} package representations, segregated under review-candidate paths. Each bundle carries its own canonical record/page/source manifest and snapshots current DTB JSON when present.", "",
        "## Existing 88TTE review candidate", "",
        f"A prior review bundle was found nested in 88TTE and moved intact to `prior-review-candidates/88TTE/` so it cannot be mistaken for the canonical source set. It contains {summary['prior_88tte_candidate_occurrences']} occurrence rows, {summary['prior_88tte_candidate_verified_mappings']} verified mappings, and is explicitly marked `review_draft`. Its own validation says mechanical geometry and leader targets failed: generative contour drift was reported, the 880028 spring leader is absent, and the remaining endpoints are estimated. It consolidates the two source pages into one 1536×1024 image, so its coordinates are not transferable to the authoritative two-page 300 DPI assets. Retain it as audit evidence; do not ingest its image or hotspot data into the DTB record.", "",
        "The prior candidate inventory also found a 90T review ZIP incorrectly stored under the old 80TT directory. Its internal model metadata identifies 90T, so the 90T candidate was packaged with Great Lakes 90TT / canonical `tapetech-90t`; the old archive remains evidence of the original misplacement. Two review manifests (88TTE and 90T) claim `user_approved_image: true` while leaving `approved_at` null, and their READMEs describe approval as inferred or not implied. The candidate register marks those approval claims unsupported; no candidate is treated as approved.", "",
        "## Remaining gates", "",
        "1. Transcribe and visually verify each distinct printed callout occurrence and trace each leader against the original PDF; machine text extraction alone cannot set verification status.",
        "2. Produce isolated diagram-only review artwork that retains all technical content and removes page title blocks/context; review each page for clipping and geometry fidelity.",
        "3. Obtain user approval of the review artwork. Then measure hotspots on the approved image, bind maps to its hash, validate exact part references/catalog evidence, and stage architecture-shaped v2 JSON.",
        "4. Before any production asset replacement, reconcile expected filenames/checksums with the source manifest and rebuild every affected coordinate map. Runtime record mutation/publication remains a separate operator-controlled process.", "",
    ]
    (BASE / "tapetech-dtb-architecture-fit-audit.md").write_text("\n".join(report), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()


