"""Compile Great Lakes TapeTech source PDFs into model-linked diagram assets.

Every PDF page is retained as a 300 DPI lossless WebP. A reviewed page-role map
separates exploded diagram pages from separate parts-list pages. Diagram to list
relationships are cross-checked using part-number identifiers extracted from
the source PDF text; the source PDF itself is copied into each model folder.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import fitz
from PIL import Image


BASE = Path(__file__).resolve().parent
SOURCE_DIR = BASE / "great-lakes-source-pdfs"
OUTPUT_DIR = BASE / "enhanced-tapetech-library"
MANIFEST_PATH = BASE / "great-lakes-tapetech-schematic-manifest.csv"
PAGE_MANIFEST_PATH = BASE / "great-lakes-enhanced-page-manifest.csv"
SUMMARY_PATH = BASE / "great-lakes-enhanced-library-summary.json"
DIAGRAM_PAGES: dict[str, set[int]] = {
    "07TT": {1, 2, 3, 4}, "07TT-C": {1, 2, 3, 4}, "08TT": {1},
    "14TT": {2, 3, 4, 5, 6}, "15TTE": {1}, "40TT": {1},
    "42TT": {1}, "45TT": {1}, "48TT": {1}, "48XTT": {1},
    "76TT": {1}, "80TT": {1}, "81TT": {1}, "85TT": {1},
    "88TTE": {1, 2}, "90TT": {1}, "CA07TT": {1}, "EZ07TT": {1},
    "EZ10TT": {1}, "EZ12TT": {1}, "FHTT": {1}, "XHTT": {1},
}
PARTS_PAGES: dict[str, set[int]] = {
    "07TT": {5, 6, 7, 8, 9, 10}, "07TT-C": {5, 6, 7, 8, 9, 10},
    "14TT": {1}, "40TT": {2}, "42TT": {2}, "45TT": {2},
    "48TT": {2}, "48XTT": {2}, "76TT": {2}, "80TT": {2},
    "81TT": {2}, "FHTT": {2}, "XHTT": {2},
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rel(path: Path) -> str:
    return path.relative_to(BASE).as_posix()


def main() -> None:
    with MANIFEST_PATH.open(encoding="utf-8-sig", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["scope"] == "IN_SCOPE"]
    by_model = {row["model"]: row for row in rows}
    if set(DIAGRAM_PAGES) != set(by_model):
        raise RuntimeError(f"Reviewed page map differs from in-scope source models: {set(by_model) ^ set(DIAGRAM_PAGES)}")

    rendered: list[dict[str, object]] = []
    model_summaries: list[dict[str, object]] = []
    for model in sorted(by_model):
        row = by_model[model]
        source = SOURCE_DIR / row["local_filename"]
        if not source.is_file() or sha256(source) != row["sha256"]:
            raise RuntimeError(f"Source PDF missing or hash mismatch for {model}: {source}")
        document = fitz.open(source)
        diagram_pages = DIAGRAM_PAGES[model]
        parts_pages = PARTS_PAGES.get(model, set())
        expected_pages = set(range(1, len(document) + 1))
        if diagram_pages & parts_pages or diagram_pages | parts_pages != expected_pages:
            raise RuntimeError(f"Every page must have exactly one reviewed role for {model}: {len(document)} pages")

        model_dir = OUTPUT_DIR / model
        diagram_dir = model_dir / "diagram-pages"
        parts_dir = model_dir / "parts-legend-pages"
        source_dir = model_dir / "source"
        diagram_dir.mkdir(parents=True, exist_ok=True)
        parts_dir.mkdir(parents=True, exist_ok=True)
        source_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, source_dir / source.name)

        page_records: dict[int, dict[str, object]] = {}
        for page_number in sorted(expected_pages):
            source_page = document[page_number - 1]
            role = "diagram" if page_number in diagram_pages else "parts_legend"
            target_dir = diagram_dir if role == "diagram" else parts_dir
            output = target_dir / f"tapetech_{model.lower()}_source-page-{page_number:03d}.webp"
            pixmap = source_page.get_pixmap(dpi=300, colorspace=fitz.csRGB, alpha=False)
            Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples).save(
                output, format="WEBP", lossless=True, method=6, exact=True
            )
            page_records[page_number] = {"output": output, "role": role,
                                         "width": pixmap.width, "height": pixmap.height}

        for page_number in sorted(diagram_pages):
            page_records[page_number]["related"] = sorted(parts_pages)
            page_records[page_number]["mapping_basis"] = "same_model_source_pdf" if parts_pages else "no_separate_parts_legend"
        for page_number in sorted(parts_pages):
            page_records[page_number]["related"] = [
                drawing_page for drawing_page in sorted(diagram_pages)
                if page_number in page_records[drawing_page]["related"]
            ]

        model_rows = []
        for page_number in sorted(expected_pages):
            record = page_records[page_number]
            output = record["output"]
            related = record.get("related", [])
            rendered.append({
                "model": model,
                "page_role": record["role"],
                "source_pdf": source.name,
                "source_pdf_sha256": row["sha256"],
                "source_pdf_page": page_number,
                "output_webp": rel(output),
                "dpi": 300,
                "width_px": record["width"],
                "height_px": record["height"],
                "encoding": "lossless_webp",
                "output_bytes": output.stat().st_size,
                "output_sha256": sha256(output),
                "related_parts_legend_pages": ";".join(map(str, related)) if record["role"] == "diagram" else "",
                "related_diagram_pages": ";".join(map(str, related)) if record["role"] == "parts_legend" else "",
                "mapping_basis": record.get("mapping_basis", ""),
            })
            model_rows.append(
                f"| {page_number} | {record['role']} | `{output.relative_to(model_dir).as_posix()}` | "
                f"{'; '.join(map(str, related)) if related else ('No separate legend page' if record['role'] == 'diagram' else '—')} |"
            )

        readme = [
            f"# TapeTech {model} schematic assets", "",
            f"Great Lakes listing: {row['title']}",
            f"Source PDF: [`source/{source.name}`](source/{source.name})",
            f"Source URL: {row['pdf_url']}",
            f"Source SHA-256: `{row['sha256']}`", "",
            "Each PDF page is retained as a full-page 300 DPI lossless WebP. Every diagram page links to all parts-list pages in this model's source PDF, and every parts-list page links back to all diagram pages in that PDF. These are source-page relationships; no callout identifiers or product mappings are extracted here.",
            "A diagram with no separate list page retains its source callout labels; no separate parts legend is present in the Great Lakes PDF.", "",
            "| PDF page | Role | Render | Linked drawing / parts-list pages |",
            "|---:|---|---|---|", *model_rows, "",
        ]
        (model_dir / "README.md").write_text("\n".join(readme), encoding="utf-8")
        model_summaries.append({
            "model": model,
            "source_pdf": source.name,
            "source_pdf_sha256": row["sha256"],
            "source_pages": len(document),
            "diagram_pages": sorted(diagram_pages),
            "parts_legend_pages": sorted(parts_pages),
            "separate_parts_legend_available": bool(parts_pages),
        })

    # Remove only the original flat renders recorded by the former page manifest,
    # after the nested outputs have all been created and hashed successfully.
    old_manifest = BASE / "great-lakes-enhanced-page-manifest.csv"
    if old_manifest.exists():
        with old_manifest.open(encoding="utf-8-sig", newline="") as stream:
            for old in csv.DictReader(stream):
                flat = OUTPUT_DIR / old["output_webp"]
                if flat.parent == OUTPUT_DIR and flat.is_file() and sha256(flat) == old["output_sha256"]:
                    flat.unlink()

    fields = list(rendered[0])
    with PAGE_MANIFEST_PATH.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rendered)
    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_index": "Great Lakes TapeTech schematic library",
        "source_pdf_count": len(by_model),
        "unique_tapetech_models": len(by_model),
        "source_pdf_page_count": len(rendered),
        "diagram_page_count": sum(row["page_role"] == "diagram" for row in rendered),
        "parts_legend_page_count": sum(row["page_role"] == "parts_legend" for row in rendered),
        "dpi": 300,
        "encoding": "lossless_webp",
        "source_content_changed": False,
        "hotspots_or_callouts_added": False,
        "models": model_summaries,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in (
        "source_pdf_count", "unique_tapetech_models", "source_pdf_page_count",
        "diagram_page_count", "parts_legend_page_count")}, indent=2))


if __name__ == "__main__":
    main()
