"""Build one review-safe source + prior-artifact ZIP for each in-scope TapeTech model."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
ACTIVE = BASE / "enhanced-tapetech-library"
PRE_RESET = BASE / "enhanced-tapetech-library-pre-reset-2026-12-10"
PRIOR = BASE / "prior-review-candidates"
PAGE_MANIFEST = BASE / "great-lakes-enhanced-page-manifest.csv"
RECORD_CONFIG = BASE / "tapetech-dtb-record-integration-config.csv"
RECORD_AUDIT = BASE / "tapetech-dtb-record-audit.csv"
MODEL_ALIASES = {"90T": "90TT", "85T": "85TT", "FH-TT": "FHTT", "XH-TT": "XHTT"}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def model_key(value: str) -> str:
    key = value.strip().upper()
    return MODEL_ALIASES.get(key, key)


def package_bytes(path: Path) -> bytes:
    return path.read_bytes()


def safe_member(name: str) -> str | None:
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        return None
    return p.as_posix()


def candidate_metadata(prefix: str, data: bytes, validation_bytes: bytes | None, source_path: str, manifest_bytes: bytes | None = None) -> dict[str, object]:
    validation: dict = {}
    manifest: dict = {}
    if validation_bytes:
        try:
            validation = json.loads(validation_bytes.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            validation = {}
    if manifest_bytes:
        try:
            manifest = json.loads(manifest_bytes.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            manifest = {}
    approval = validation.get("production_approval", validation.get("production_approved", False))
    checks = validation.get("checks", {})
    geometry = checks.get("mechanical_geometry", {}).get("status")
    if geometry is None:
        geometry = validation.get("geometry_certified", validation.get("source_geometry_approved", validation.get("geometry")))
    if isinstance(geometry, bool):
        geometry = "verified" if geometry else "unverified"
    if geometry in (None, "not_reported"):
        for verified_key in ("geometry_verified", "mechanical_verified"):
            verified = validation.get(verified_key, checks.get(verified_key))
            if isinstance(verified, bool):
                geometry = "verified" if verified else "unverified"
                break
    if geometry in (None, "not_reported"):
        issue_text = " ".join(str(issue) for issue in validation.get("issues", [])) if isinstance(validation.get("issues"), list) else str(validation.get("issues", ""))
        geometry = "unverified" if re.search(r"geometry|mechanical|contour|shape", issue_text, re.I) else "not_reported"
    leaders = validation.get("checks", {}).get("leader_targets", {}).get("status", "not_reported")
    issue_obj = validation.get("association_issues") or validation.get("source_association_issues") or validation.get("association_concerns") or validation.get("issues")
    if issue_obj:
        leaders = "known_association_issues"
    if validation.get("missing"):
        coverage = "missing_callouts"
    elif validation and validation.get("status") != "unverified_artifact_inventory":
        coverage = "reviewed_candidate"
    else:
        coverage = "not_independently_validated"
    source_aliases = validation.get("original_visible_mpns", validation.get("source_mpns", []))
    output_aliases = validation.get("enhanced_visible_mpns", validation.get("visible_callouts", []))
    counts = validation.get("counts", {})
    occurrence_count = ""
    for key in ("source_occurrences", "source_callouts", "source_callout_count", "source_count", "callout_occurrences", "numbered_occurrences", "visible_callouts"):
        if counts.get(key) not in (None, ""):
            occurrence_count = counts[key]
            break
        if validation.get(key) not in (None, ""):
            occurrence_count = validation[key]
            break
    if occurrence_count == "":
        occurrence_count = len(source_aliases) if isinstance(source_aliases, list) else source_aliases or (len(output_aliases) if isinstance(output_aliases, list) else output_aliases or "")
    mapped_count = ""
    for key in ("hotspots", "hotspot_count", "output_occurrences", "mapped_occurrences", "mapped_callouts", "mapped_callout_count", "mapped_count", "mapped_regions"):
        if counts.get(key) not in (None, ""):
            mapped_count = counts[key]
            break
        if validation.get(key) not in (None, ""):
            mapped_count = validation[key]
            break
    if mapped_count == "":
        mapped_count = len(output_aliases) if isinstance(output_aliases, list) else output_aliases or ""
    manifest_approval = manifest.get("approval", {})
    issue_summaries = []
    for key in ("issues", "association_issues", "source_association_issues", "association_concerns"):
        value = validation.get(key)
        if isinstance(value, dict):
            issue_summaries.extend(f"{k}: {v}" for k, v in value.items())
        elif isinstance(value, list):
            issue_summaries.extend(str(x.get("issue", x)) if isinstance(x, dict) else str(x) for x in value)
    for key in ("source_mismatch", "unmapped_endpoint", "source_note"):
        if validation.get(key):
            issue_summaries.append(f"{key}: {validation[key]}")
    verified_count = validation.get("counts", {}).get("verified_mappings", 0)
    if not validation and data.startswith(b"{"):
        try:
            draft = json.loads(data.decode("utf-8-sig"))
            occ = draft.get("hotspots", [])
            if isinstance(occ, list):
                occurrence_count = mapped_count = len(occ)
                verified_count = sum(1 for row in occ if str(row.get("status", "")).lower() == "verified")
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass
    return {
        "candidate_id": prefix,
        "source_path": source_path,
        "candidate_bytes": len(data),
        "candidate_sha256": sha_bytes(data),
        "source_occurrences": occurrence_count,
        "mapped_occurrences": mapped_count,
        "verified_mappings": verified_count,
        "coverage_state": coverage,
        "geometry_state": geometry,
        "leader_state": leaders,
        "production_approval_claim": approval is True or str(approval).strip().lower() in {"true", "yes", "approved"},
        "validation_status": validation.get("status", validation.get("technical_status", "review_only")),
        "qa_issue_count": len(issue_summaries) + (1 if validation.get("missing") else 0),
        "qa_issue_summary": " | ".join(issue_summaries + ([f"missing: {validation['missing']}" ] if validation.get("missing") else [])),
        "image_approval_claim": manifest_approval.get("user_approved_image", "not_reported"),
        "image_approved_at": manifest_approval.get("approved_at"),
        "image_approval_evidence_state": "unsupported_claim_missing_timestamp" if manifest_approval.get("user_approved_image") is True and not manifest_approval.get("approved_at") else "not_claimed_or_timestamped",
    }


def find_validation_zip(zf: ZipFile, names: list[str]) -> bytes | None:
    for name in names:
        if name.lower().endswith("validation.json"):
            try:
                return zf.read(name)
            except KeyError:
                pass
    return None


def find_manifest_zip(zf: ZipFile, names: list[str]) -> bytes | None:
    for name in names:
        if name.lower().endswith("manifest.json"):
            try:
                return zf.read(name)
            except KeyError:
                pass
    return None


def inspect_zip_identity(path: Path) -> tuple[str, list[str], bytes | None, bytes | None]:
    with ZipFile(path) as zf:
        names = [n for n in zf.namelist() if safe_member(n)]
        manifest_data = None
        for name in names:
            if name.lower().endswith("manifest.json"):
                try:
                    manifest_data = json.loads(zf.read(name).decode("utf-8-sig"))
                    break
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
        declared = (manifest_data or {}).get("drawing", {}).get("model_or_tool", "")
        if not declared:
            for name in names:
                if name.lower().endswith(("readme.txt", "readme.md")):
                    text = zf.read(name).decode("utf-8-sig", errors="replace")
                    m = re.search(r"TapeTech\s+([A-Z0-9-]+)", text, re.I)
                    if m:
                        declared = m.group(1)
                        break
        manifest_bytes = None
        for name in names:
            if name.lower().endswith("manifest.json"):
                manifest_bytes = zf.read(name)
                break
        return model_key(declared) if declared else "", names, find_validation_zip(zf, names), manifest_bytes


def discover_candidates() -> dict[str, list[dict[str, object]]]:
    found: dict[str, list[dict[str, object]]] = {}
    paired_archive_paths: set[Path] = set()
    for old_dir in sorted(PRE_RESET.iterdir()):
        if not old_dir.is_dir():
            continue
        for zpath in sorted(old_dir.glob("*.zip")):
            declared, _, _, _ = inspect_zip_identity(zpath)
            key = declared or model_key(old_dir.name)
            if key != model_key(old_dir.name):
                paired_archive_paths.add(zpath.resolve())
                source_path = zpath.relative_to(BASE).as_posix()
                found.setdefault(key, []).append({"type": "zip", "path": zpath, "source_path": source_path, "candidate_id": zpath.stem})
            else:
                source_path = zpath.relative_to(BASE).as_posix()
                found.setdefault(key, []).append({"type": "zip", "path": zpath, "source_path": source_path, "candidate_id": zpath.stem})
        for child in sorted(old_dir.iterdir()):
            if not child.is_dir() or child.name in {"diagram-pages", "parts-legend-pages", "source"}:
                continue
            files = list(child.rglob("*"))
            if not any(p.is_file() for p in files):
                continue
            key = model_key(old_dir.name)
            # The package content takes precedence over its folder placement when identity disagrees.
            manifest_path = next((p for p in files if p.is_file() and p.name.lower() == "manifest.json"), None)
            if manifest_path:
                try:
                    declared = json.loads(manifest_path.read_text(encoding="utf-8-sig")).get("drawing", {}).get("model_or_tool", "")
                    if declared:
                        key = model_key(declared)
                except (OSError, json.JSONDecodeError):
                    pass
            # If a matching original ZIP is present, keep both copies in the bundle as provenance.
            matching_zip = old_dir / f"{child.name}.zip"
            if matching_zip.is_file():
                paired_archive_paths.add(matching_zip.resolve())
            found.setdefault(key, []).append({"type": "directory", "path": child, "source_path": child.relative_to(BASE).as_posix(), "candidate_id": child.name})
        # Preserve unbundled legacy artwork that cannot be attributed more narrowly.
        if old_dir.name == "07TT":
            for loose in old_dir.glob("*.png"):
                found.setdefault("07TT", []).append({"type": "file", "path": loose, "source_path": loose.relative_to(BASE).as_posix(), "candidate_id": loose.stem})

    for loose in sorted(PRE_RESET.glob("*.png")):
        if "07TT" in loose.name.upper():
            found.setdefault("07TT", []).append({"type": "file", "path": loose, "source_path": loose.relative_to(BASE).as_posix(), "candidate_id": loose.stem})

    # Packages kept separately after the directory cleanup are still associated to their exact model.
    for child in sorted(PRIOR.glob("*/*")):
        model = model_key(child.parent.name)
        if child.is_dir():
            found.setdefault(model, []).append({"type": "directory", "path": child, "source_path": child.relative_to(BASE).as_posix(), "candidate_id": child.name})
        elif child.suffix.lower() == ".zip":
            declared, _, _, _ = inspect_zip_identity(child)
            found.setdefault(declared or model, []).append({"type": "zip", "path": child, "source_path": child.relative_to(BASE).as_posix(), "candidate_id": child.stem})

    # Newly delivered review packages may be placed directly in the active model
    # directory. Include them as candidates, but never ingest this script's own
    # consolidated bundle output on the next run.
    for model_dir in sorted(ACTIVE.iterdir()):
        if not model_dir.is_dir():
            continue
        for package in sorted(model_dir.glob("*.zip")):
            if package.name.endswith("-complete-review-assets.zip"):
                continue
            declared, _, _, _ = inspect_zip_identity(package)
            key = declared or model_key(model_dir.name)
            found.setdefault(key, []).append({
                "type": "zip",
                "path": package,
                "source_path": package.relative_to(BASE).as_posix(),
                "candidate_id": package.stem,
            })
        loose_assets = model_dir / "generated-package-assets"
        if loose_assets.is_dir():
            for asset_group in sorted(path for path in loose_assets.rglob("*") if path.is_file()):
                found.setdefault(model_key(model_dir.name), []).append({
                    "type": "file",
                    "path": asset_group,
                    "source_path": asset_group.relative_to(BASE).as_posix(),
                    "candidate_id": asset_group.name,
                })
    return found


def add_tree(zf: ZipFile, path: Path, prefix: str, file_list: list[str]) -> None:
    for f in sorted(path.rglob("*")):
        if f.is_file():
            rel = f.relative_to(path).as_posix()
            arc = f"{prefix}/{rel}"
            zf.write(f, arc, compress_type=ZIP_DEFLATED, compresslevel=7)
            file_list.append(arc)


def main() -> None:
    pages = load_csv(PAGE_MANIFEST)
    config = {r["great_lakes_model"]: r for r in load_csv(RECORD_CONFIG)}
    audit = {r["great_lakes_model"]: r for r in load_csv(RECORD_AUDIT)}
    candidates = discover_candidates()
    package_register: list[dict[str, object]] = []
    candidate_register: list[dict[str, object]] = []
    total_members = 0

    for model in sorted(config):
        model_dir = ACTIVE / model
        cfg = config[model]
        audit_row = audit[model]
        page_rows = sorted((p for p in pages if p["model"] == model), key=lambda p: int(p["source_pdf_page"]))
        candidate_rows = candidates.get(model, [])
        candidate_details: list[dict[str, object]] = []
        package_path = model_dir / f"{cfg['canonical_record_id']}-complete-review-assets.zip"
        tmp_path = package_path.with_suffix(".zip.tmp")
        bundle_members: list[str] = []
        with ZipFile(tmp_path, "w", compression=ZIP_DEFLATED, compresslevel=7) as out:
            source_pdf = model_dir / "source" / cfg["source_pdf"]
            out.write(source_pdf, f"{model}/source/{cfg['source_pdf']}", compress_type=ZIP_DEFLATED, compresslevel=7)
            bundle_members.append(f"{model}/source/{cfg['source_pdf']}")
            for row in page_rows:
                path = BASE / row["output_webp"]
                dest_folder = "diagram-pages" if row["page_role"] == "diagram" else "parts-legend-pages"
                dest = f"{model}/{dest_folder}/{Path(path).name}"
                out.write(path, dest, compress_type=ZIP_DEFLATED, compresslevel=7)
                bundle_members.append(dest)
            readme = model_dir / "README.md"
            out.write(readme, f"{model}/README.md", compress_type=ZIP_DEFLATED, compresslevel=7)
            bundle_members.append(f"{model}/README.md")
            current_data = ROOT / cfg["record_source_json"]
            existing_data_sha256 = sha_file(current_data) if current_data.is_file() else ""
            if current_data.is_file():
                dest = f"{model}/dtb-existing-data/schematic_data.json"
                out.write(current_data, dest, compress_type=ZIP_DEFLATED, compresslevel=7)
                bundle_members.append(dest)

            # The active enhanced library is the consolidated staging source. Preserve
            # restored package folders and DTB-shaped conversion drafts in every bundle.
            for folder in ("generated-packages", "generated-package-zips", "dtb-config"):
                source_folder = model_dir / folder
                if source_folder.is_dir():
                    add_tree(out, source_folder, f"{model}/{folder}", bundle_members)

            for idx, cand in enumerate(candidate_rows, start=1):
                ctype, source, cid = cand["type"], Path(cand["path"]), str(cand["candidate_id"])
                cpref = f"{model}/review-candidates/{idx:02d}-{cid}"
                validation_data = None
                manifest_data = None
                candidate_zip_hash = ""
                if ctype == "directory":
                    validation_file = next((f for f in source.rglob("*validation.json") if f.is_file()), None)
                    if validation_file:
                        validation_data = validation_file.read_bytes()
                    manifest_file = next((f for f in source.rglob("manifest.json") if f.is_file()), None)
                    if manifest_file:
                        manifest_data = manifest_file.read_bytes()
                    else:
                        draft_json = next((f for f in source.rglob("*.json") if f.is_file()), None)
                        if draft_json:
                            try:
                                draft_obj = json.loads(draft_json.read_text(encoding="utf-8-sig"))
                                occurrences = draft_obj.get("hotspots", [])
                                if isinstance(occurrences, list):
                                    validation_data = json.dumps({
                                        "status": "unverified_artifact_inventory",
                                        "callout_occurrences": len(occurrences),
                                        "mapped_occurrences": len(occurrences),
                                        "verified_mappings": 0,
                                    }).encode()
                            except (OSError, json.JSONDecodeError):
                                pass
                    add_tree(out, source, cpref, bundle_members)
                elif ctype == "zip":
                    candidate_zip_hash = sha_file(source)
                    with ZipFile(source) as zsrc:
                        names = [n for n in zsrc.namelist() if safe_member(n)]
                        validation_data = find_validation_zip(zsrc, names)
                        manifest_data = find_manifest_zip(zsrc, names)
                        for name in names:
                            out.writestr(f"{cpref}/package-files/{name}", zsrc.read(name), compress_type=ZIP_DEFLATED, compresslevel=7)
                            bundle_members.append(f"{cpref}/package-files/{name}")
                    # Keep the original package byte-for-byte in the model bundle as an audit artifact.
                    original_name = f"{cpref}/original-package.zip"
                    out.write(source, original_name, compress_type=ZIP_DEFLATED, compresslevel=7)
                    bundle_members.append(original_name)
                else:
                    out.write(source, f"{cpref}/{source.name}", compress_type=ZIP_DEFLATED, compresslevel=7)
                    bundle_members.append(f"{cpref}/{source.name}")

                if ctype == "directory":
                    members_for_hash = sorted(p for p in source.rglob("*") if p.is_file())
                    data = b"\n".join(p.relative_to(source).as_posix().encode() + b"\0" + sha_file(p).encode() for p in members_for_hash)
                else:
                    data = source.read_bytes()
                detail = candidate_metadata(cid, data, validation_data, str(cand["source_path"]), manifest_data)
                detail["original_package_sha256"] = candidate_zip_hash
                candidate_details.append(detail)
                candidate_register.append({"model": model, **detail})

            bundle_manifest = {
                "manifest_schema": "dtb.tapetech.model-asset-bundle.v1",
                "bundle_status": "source_complete_review_candidates_not_production_approved",
                "source_capture_date": "2026-12-10",
                "canonical_record_id": cfg["canonical_record_id"],
                "api_brand_id": cfg["api_brand_id"],
                "model": model,
                "category_group": cfg["category_group"],
                "columbia_category": cfg["columbia_category"],
                "great_lakes_source_pdf": cfg["source_pdf"],
                "great_lakes_source_pdf_sha256": cfg["source_pdf_sha256"],
                "record_source_json": cfg["record_source_json"],
                "existing_source_json_sha256": existing_data_sha256,
                "existing_record_schema": audit_row["current_schema_version"],
                "existing_record_schema_validation": audit_row["current_v2_schema_validation"],
                "existing_record_schema_errors": int(audit_row["current_v2_schema_error_count"]),
                "source_pages": [
                    {"pdf_page": int(p["source_pdf_page"]), "role": p["page_role"], "asset": Path(p["output_webp"]).name,
                     "sha256": p["output_sha256"], "related_pages": p["related_parts_legend_pages"] if p["page_role"] == "diagram" else p["related_diagram_pages"]}
                    for p in page_rows
                ],
                "prior_review_candidates": candidate_details,
                "consolidated_staging_assets": {
                    "directory": "generated-packages/ and generated-package-zips/",
                    "dtb_conversion": "dtb-config/schematic_data.json when present; staging only",
                    "conversion_report": "dtb-config/conversion-report.json when present",
                },
                "product_links": "not_configured_in_this_bundle; exact authoritative catalog matches required",
                "hotspot_state": "candidate maps are review evidence only; rebuild and remeasure against approved source-faithful art",
                "production_state": "not_published; no production media or WordPress record changed",
            }
            out.writestr(f"{model}/dtb-config/model-asset-bundle-manifest.json", json.dumps(bundle_manifest, indent=2) + "\n")
            bundle_members.append(f"{model}/dtb-config/model-asset-bundle-manifest.json")
            out.writestr(f"{model}/BUNDLE-README.md", (
                f"# {model} TapeTech schematic bundle\n\n"
                f"Canonical DTB record: `{cfg['canonical_record_id']}` (DTB category group `{cfg['category_group']}`; Columbia-style source category `{cfg['columbia_category']}`).\n\n"
                "This bundle includes the exact Great Lakes PDF, every source drawing page, all linked parts-list pages, the current DTB source JSON snapshot when one exists, preserved prior enhanced-artwork/hotspot candidates, restored package folders, and DTB v2 staging conversions where available. The `dtb-config/` conversion is a migration draft inside this asset package, not production source. Source pages are complete and hash-bound. Candidate QA remains attached and may flag geometry, callout, or leader issues. Nothing in this ZIP is a production publication claim.\n"
            ), compress_type=ZIP_DEFLATED, compresslevel=7)
            bundle_members.append(f"{model}/BUNDLE-README.md")

        tmp_path.replace(package_path)
        with ZipFile(package_path) as check:
            bad = check.testzip()
            if bad:
                raise RuntimeError(f"Corrupt bundle {package_path}: {bad}")
            members = check.namelist()
            embedded = json.loads(check.read(f"{model}/dtb-config/model-asset-bundle-manifest.json"))
            if embedded.get("canonical_record_id") != cfg["canonical_record_id"] or embedded.get("model") != model:
                raise RuntimeError(f"Bundle identity mismatch for {model}")
            embedded_pdf = check.read(f"{model}/source/{cfg['source_pdf']}")
            if sha_bytes(embedded_pdf) != cfg["source_pdf_sha256"]:
                raise RuntimeError(f"Bundled source PDF hash mismatch for {model}")
            if len(embedded.get("source_pages", [])) != len(page_rows):
                raise RuntimeError(f"Bundled page count mismatch for {model}")
            for page in embedded["source_pages"]:
                subdir = "diagram-pages" if page["role"] == "diagram" else "parts-legend-pages"
                member_name = f"{model}/{subdir}/{page['asset']}"
                if sha_bytes(check.read(member_name)) != page["sha256"]:
                    raise RuntimeError(f"Bundled render hash mismatch for {model} PDF page {page['pdf_page']}")
            if existing_data_sha256:
                member_name = f"{model}/dtb-existing-data/schematic_data.json"
                if sha_bytes(check.read(member_name)) != existing_data_sha256:
                    raise RuntimeError(f"Existing DTB data snapshot hash mismatch for {model}")
            staged_json = model_dir / "dtb-config" / "schematic_data.json"
            if staged_json.is_file():
                staged_member = f"{model}/dtb-config/schematic_data.json"
                if sha_bytes(check.read(staged_member)) != sha_file(staged_json):
                    raise RuntimeError(f"Bundled DTB staging conversion hash mismatch for {model}")
        total_members += len(members)
        package_register.append({
            "model": model,
            "canonical_record_id": cfg["canonical_record_id"],
            "bundle_path": package_path.relative_to(BASE).as_posix(),
            "bundle_sha256": sha_file(package_path),
            "bundle_bytes": package_path.stat().st_size,
            "bundle_member_count": len(members),
            "zip_integrity_check": "passed",
            "source_pdf_sha256": cfg["source_pdf_sha256"],
            "source_page_count": len(page_rows),
            "diagram_page_count": sum(p["page_role"] == "diagram" for p in page_rows),
            "parts_legend_page_count": sum(p["page_role"] == "parts_legend" for p in page_rows),
            "prior_review_candidate_count": len(candidate_details),
            "existing_record_schema": audit_row["current_schema_version"],
            "existing_record_schema_validation": audit_row["current_v2_schema_validation"],
            "production_approved": False,
        })

    for path, rows in ((BASE / "tapetech-model-bundle-register.csv", package_register),
                       (BASE / "tapetech-review-candidate-register.csv", candidate_register)):
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    summary = {
        "scope": "Great Lakes TapeTech in-scope model bundles",
        "source_capture_date": "2026-12-10",
        "model_bundles": len(package_register),
        "unique_review_candidate_identities": len({(r["model"], r["candidate_id"]) for r in candidate_register}),
        "candidate_package_representations": len(candidate_register),
        "source_pdf_count": len(package_register),
        "source_pdf_pages": sum(int(r["source_page_count"]) for r in package_register),
        "drawing_pages": sum(int(r["diagram_page_count"]) for r in package_register),
        "parts_legend_pages": sum(int(r["parts_legend_page_count"]) for r in package_register),
        "bundles_integrity_checked": len(package_register),
        "total_zip_members": total_members,
        "existing_dtb_records_snapshotted": sum(r["existing_record_schema"] != "missing" for r in package_register),
        "new_dtb_record_candidates": sum(r["existing_record_schema"] == "missing" for r in package_register),
        "invalid_existing_v2_records": sum(r["existing_record_schema_validation"] == "invalid" for r in package_register),
        "production_approved": False,
        "production_mutations": 0,
    }
    (BASE / "tapetech-model-bundle-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()



