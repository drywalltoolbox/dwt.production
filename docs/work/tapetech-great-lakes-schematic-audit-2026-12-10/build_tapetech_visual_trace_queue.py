#!/usr/bin/env python3
"""Build a source-bound queue for package MPNs lacking PDF text rectangles."""
from __future__ import annotations

import csv
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "enhanced-tapetech-library"
REGISTER = ROOT / "tapetech-source-vector-draft-register.csv"
PAGE_MANIFEST = ROOT / "great-lakes-enhanced-page-manifest.csv"
OUTPUT = ROOT / "tapetech-visual-trace-queue.csv"
CATALOG = ROOT.parents[2] / "products/launch/official/dtb_official_catalog.csv"
SOURCE_IDENTITY_AUDIT = ROOT / "tapetech-candidate-legend-reconciliation.csv"

def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def catalog_value(row, *keys):
    for key in keys:
        value = (row.get(key) or "").strip()
        if value:
            return value
    return ""

def main():
    page_manifest = read_csv(PAGE_MANIFEST)
    page_map = {}
    for row in page_manifest:
        page_map.setdefault(row["model"], []).append(row)
    catalog_index = {}
    for product in read_csv(CATALOG):
        brand = catalog_value(product, "Meta: schema_brand", "Brands").casefold()
        if brand != "tapetech":
            continue
        for field in ("SKU", "Meta: schema_mpn", "Meta: _dtb_mpn", "Meta: _dtb_manufacturer_sku"):
            key = (product.get(field) or "").strip().upper()
            if key:
                catalog_index.setdefault(key, []).append(product)
    source_identity_index = {}
    for source_row in read_csv(SOURCE_IDENTITY_AUDIT):
        key = (source_row["model"], source_row["candidate_mpn"].strip())
        source_identity_index.setdefault(key, []).append(source_row)
    queue = []
    for register in read_csv(REGISTER):
        model = register["model"]
        raw_uncovered = register["uncovered_review_mpns"] or "[]"
        try:
            uncovered = json.loads(raw_uncovered)
        except json.JSONDecodeError:
            # The source-vector register currently serializes Python list reprs.
            uncovered = ast.literal_eval(raw_uncovered)
        if not isinstance(uncovered, list) or any(not isinstance(value, str) for value in uncovered):
            raise ValueError(f"Invalid uncovered MPN list for {model}: {raw_uncovered!r}")
        manual_trace_file = LIB / model / "dtb-config/manual-source-visual-review/source-label-traces.csv"
        # candidate_mpn preserves the identity used by an imported/generated
        # package when a manual source review proves that its printed label
        # identity was wrong. The `mpn` column remains the source-verified MPN.
        manually_traced = {
            (r.get("candidate_mpn") or r["mpn"]).strip()
            for r in read_csv(manual_trace_file)
        } if manual_trace_file.is_file() else set()
        manual_trace_occurrences = len(read_csv(manual_trace_file)) if manual_trace_file.is_file() else 0
        if not uncovered:
            continue
        pending_uncovered = [mpn for mpn in uncovered if mpn not in manually_traced]
        if not pending_uncovered:
            continue
        model_dir = LIB / model
        candidate_by_mpn = {}
        for path in sorted((model_dir / "dtb-config").rglob("callout-occurrence-evidence.csv")):
            with path.open(encoding="utf-8-sig", newline="") as f:
                for occurrence in csv.DictReader(f):
                    mpn = (occurrence.get("mpn") or "").strip()
                    if mpn in pending_uncovered:
                        candidate_by_mpn.setdefault(mpn, []).append({"evidence_file": path.relative_to(LIB).as_posix(), "source_occurrence_id": occurrence.get("source_occurrence_id", ""), "printed_label": occurrence.get("printed_label", ""), "candidate_label_bounds_px_unverified": occurrence.get("label_bounds_px", ""), "candidate_leader_geometry_unverified": occurrence.get("leader_geometry", ""), "verification_status": occurrence.get("verification_status", "")})
        catalog = {}
        catalog_file = model_dir / "dtb-config/source-pdf-derived/catalog-resolution.csv"
        if catalog_file.is_file():
            with catalog_file.open(encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    catalog.setdefault(row["source_mpn"], row)
        rows = page_map.get(model, [])
        diagrams = [r for r in rows if r["page_role"] == "diagram"]
        legends = [r for r in rows if r["page_role"] == "parts_legend"]
        diagram_assets = [{"pdf_page": r["source_pdf_page"], "webp": r["output_webp"], "sha256": r["output_sha256"], "dimensions_px": f"{r['width_px']}x{r['height_px']}"} for r in diagrams]
        for mpn in pending_uncovered:
            match = catalog.get(mpn, {})
            identities = source_identity_index.get((model, mpn), [])
            identity_statuses = sorted({r["legend_match_status"] for r in identities})
            identity_pages = sorted({p for r in identities for p in (r["matching_source_pdf_pages"] or "").split(";") if p})
            identity_evidence = next((r["source_text_evidence"] for r in identities if r.get("source_text_evidence")), "")
            matches_by_sku = {}
            for product in catalog_index.get(mpn.upper(), []):
                sku = catalog_value(product, "SKU")
                if sku:
                    matches_by_sku.setdefault(sku.upper(), product)
            catalog_matches = list(matches_by_sku.values())
            eligible = [p for p in catalog_matches if catalog_value(p, "Published") == "1" and catalog_value(p, "Meta: _dtb_is_parts") == "1"]
            if len(catalog_matches) > 1:
                catalog_status, product = "ambiguous_exact_catalog_matches", None
            elif len(eligible) == 1 and len(catalog_matches) == 1:
                catalog_status, product = "exact_published_tapetech_parts_product", eligible[0]
            elif len(catalog_matches) == 1:
                catalog_status, product = "exact_match_not_published_parts", catalog_matches[0]
            else:
                catalog_status, product = "no_exact_tapetech_catalog_match", None
            compatible = []
            if product:
                try:
                    compatible = json.loads(catalog_value(product, "Meta: _dtb_compatible_tool_skus") or "[]")
                except json.JSONDecodeError:
                    compatible = []
            item = {"model": model, "canonical_record_id": register["canonical_record_id"], "mpn": mpn, "candidate_occurrence_count": len(candidate_by_mpn.get(mpn, [])), "candidate_occurrences_json": json.dumps(candidate_by_mpn.get(mpn, []), ensure_ascii=False), "source_pdf": rows[0]["source_pdf"] if rows else "", "source_pdf_sha256": rows[0]["source_pdf_sha256"] if rows else "", "diagram_pages": ";".join(r["source_pdf_page"] for r in diagrams), "diagram_assets_json": json.dumps(diagram_assets, ensure_ascii=False), "linked_legend_pages": ";".join(r["source_pdf_page"] for r in legends), "source_identity_status": ";".join(identity_statuses) if identity_statuses else "not_audited", "source_identity_pages": ";".join(identity_pages), "source_identity_evidence_excerpt": identity_evidence[:500], "catalog_resolution": catalog_status, "exact_catalog_sku": catalog_value(product, "SKU") if product else "", "catalog_product_name": catalog_value(product, "Name") if product else "", "catalog_published": catalog_value(product, "Published") if product else "", "catalog_is_parts": catalog_value(product, "Meta: _dtb_is_parts") if product else "", "catalog_compatible_tool_skus": json.dumps(compatible), "catalog_metadata_lists_model": model in compatible, "catalog_fitment_review_required": True, "visual_trace_status": "pending_source_visual_trace", "required_review": "Trace the printed label rectangle on the original Great Lakes drawing and visually confirm its leader terminates at the component. Exact source identity and catalog matches are evidence only; independently review fitment before production."}
            queue.append(item)
    fields = list(queue[0]) if queue else []
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(queue)
    models = sorted({r["model"] for r in queue})
    for model in models:
        rows = [r for r in queue if r["model"] == model]
        path = LIB / model / "dtb-config/visual-trace-queue.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    for model_dir in LIB.iterdir():
        stale_sidecar = model_dir / "dtb-config/visual-trace-queue.csv"
        if model_dir.is_dir() and stale_sidecar.is_file() and model_dir.name not in models:
            stale_sidecar.unlink()
    status_counts = {}
    for item in queue:
        status_counts[item["catalog_resolution"]] = status_counts.get(item["catalog_resolution"], 0) + 1
    manual_paths = sorted(LIB.glob("*/dtb-config/manual-source-visual-review/source-label-traces.csv"))
    manual_rows = [r for path in manual_paths for r in read_csv(path)]
    conflicts = []
    for report_path in sorted(LIB.glob("*/dtb-config/manual-source-visual-review/review-report.json")):
        report = json.loads(report_path.read_text(encoding="utf-8"))
        for conflict in report.get("conflicts", []):
            conflicts.append({"model": report["model"], **conflict, "review_report": report_path.relative_to(LIB).as_posix()})
    conflict_fields = ["model", "mpn", "source_description", "leader_target", "linked_legend_page", "nearest_legend_identity", "resolution", "review_report"]
    with (ROOT / "tapetech-manual-source-identity-conflicts.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=conflict_fields); writer.writeheader(); writer.writerows(conflicts)
    summary = {"pending_uncovered_model_mpn_pairs": len(queue), "manually_traced_model_mpn_pairs": len({(r["model"], r["mpn"]) for r in manual_rows}), "manually_traced_occurrences": len(manual_rows), "unresolved_manual_source_identity_conflicts": len(conflicts), "source_identity_conflict_register": "tapetech-manual-source-identity-conflicts.csv", "affected_models": models, "candidate_occurrence_links_preserved": sum(r["candidate_occurrence_count"] for r in queue), "catalog_resolution_counts": status_counts, "source_identity_matches_from_linked_page_audit": sum(bool(r["source_identity_status"] and r["source_identity_status"] != "not_audited") for r in queue), "estimated_candidate_coordinates_marked_unverified": True, "fitment_verified": 0, "production_mutations": 0, "queue": str(OUTPUT.relative_to(ROOT))}
    (ROOT / "tapetech-visual-trace-queue-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
