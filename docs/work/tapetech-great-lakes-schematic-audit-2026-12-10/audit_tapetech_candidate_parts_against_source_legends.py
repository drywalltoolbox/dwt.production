#!/usr/bin/env python3
"""Cross-check preserved candidate callout MPNs against linked GL legend pages.

Exact MPN text in a manufacturer legend is evidence for the printed part
identity only. This audit does not validate leader geometry or fitment.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "enhanced-tapetech-library"
PAGE_MANIFEST = ROOT / "great-lakes-enhanced-page-manifest.csv"
OUTPUT = ROOT / "tapetech-candidate-legend-reconciliation.csv"

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def exact_pattern(value: str) -> re.Pattern:
    escaped = re.escape(value.strip())
    return re.compile(r"(?<![A-Za-z0-9])" + escaped + r"(?![A-Za-z0-9])", re.I)

def load_pages():
    grouped = {}
    with PAGE_MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            grouped.setdefault(row["model"], []).append(row)
    return grouped

def candidate_evidence():
    for model_dir in sorted(p for p in LIB.iterdir() if p.is_dir()):
        for path in sorted((model_dir / "dtb-config").rglob("callout-occurrence-evidence.csv")):
            if "/generated-packages/" in path.as_posix():
                continue
            rel = path.relative_to(LIB).as_posix()
            with path.open(encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    mpn = (row.get("mpn") or "").strip()
                    if mpn:
                        yield model_dir.name, rel, row

def main():
    page_rows = load_pages()
    cache = {}
    out = []
    for model, candidate_file, row in candidate_evidence():
        mpn = (row.get("mpn") or "").strip()
        key = model
        if key not in cache:
            cache[key] = []
            model_rows = page_rows.get(model, [])
            legend_rows = [r for r in model_rows if r["page_role"] == "parts_legend"]
            # When Great Lakes supplies no separate legend page, the source
            # diagram's printed callout labels are the available identity evidence.
            selected_rows = legend_rows or [r for r in model_rows if r["page_role"] == "diagram"]
            for page_row in selected_rows:
                pdf = ROOT / "great-lakes-source-pdfs" / page_row["source_pdf"]
                entry = {"page": int(page_row["source_pdf_page"]), "role": page_row["page_role"], "path": pdf, "sha256": sha(pdf) if pdf.is_file() else "", "text": "", "error": ""}
                if pdf.is_file():
                    try:
                        entry["text"] = PdfReader(str(pdf), strict=False).pages[entry["page"] - 1].extract_text() or ""
                    except Exception as exc:  # malformed/oversized text streams are explicitly reported
                        entry["error"] = f"{type(exc).__name__}: {exc}"
                else:
                    entry["error"] = "source PDF missing"
                cache[key].append(entry)
        pattern = exact_pattern(mpn)
        matches, failures = [], []
        for page in cache[key]:
            if page["error"]:
                failures.append(f"PDF page {page['page']}: {page['error']}")
                continue
            match = pattern.search(page["text"])
            if match:
                start, end = max(0, match.start() - 100), min(len(page["text"]), match.end() + 180)
                snippet = re.sub(r"\s+", " ", page["text"][start:end]).strip()
                matches.append({"page": page["page"], "role": page["role"], "pdf_sha256": page["sha256"], "snippet": snippet})
        if matches and any(m["role"] == "parts_legend" for m in matches):
            status = "exact_mpn_found_in_linked_legend"
        elif matches:
            status = "exact_mpn_found_on_source_diagram_no_legend"
        elif failures:
            status = "legend_extraction_incomplete"
        elif not cache[key]:
            status = "no_linked_legend_page"
        else:
            status = "exact_mpn_not_found_in_linked_legend"
        out.append({"model": model, "candidate_evidence_file": candidate_file, "source_occurrence_id": row.get("source_occurrence_id", ""), "printed_label": row.get("printed_label", ""), "candidate_mpn": mpn, "legend_match_status": status, "matching_source_page_roles": ";".join(m["role"] for m in matches), "matching_source_pdf_pages": ";".join(str(m["page"]) for m in matches), "source_text_evidence": " | ".join(m["snippet"] for m in matches), "source_pdf_sha256": ";".join(m["pdf_sha256"] for m in matches), "extraction_errors": " | ".join(failures), "geometry_verified": False, "catalog_link_verified": False})
    fields = list(out[0]) if out else ["model", "candidate_evidence_file", "source_occurrence_id", "candidate_mpn", "legend_match_status"]
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(out)
    for model in sorted({item["model"] for item in out}):
        model_rows = [item for item in out if item["model"] == model]
        sidecar = LIB / model / "dtb-config" / "source-legend-reconciliation.csv"
        sidecar.parent.mkdir(parents=True, exist_ok=True)
        with sidecar.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(model_rows)
    counts = {}
    for item in out: counts[item["legend_match_status"]] = counts.get(item["legend_match_status"], 0) + 1
    summary = {"candidate_occurrences_checked": len(out), "status_counts": counts, "exact_legend_match_proves": "printed MPN text appears in linked Great Lakes parts legend", "diagram_match_proves": "printed MPN text appears on the manufacturer source schematic where no separate legend was supplied or the legend lookup failed", "does_not_prove": ["leader target or hotspot coordinates", "exact SKU/product link", "fitment", "package artwork approval"], "source_pdf_hashes_included": True, "output": str(OUTPUT.relative_to(ROOT))}
    (ROOT / "tapetech-candidate-legend-reconciliation-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
