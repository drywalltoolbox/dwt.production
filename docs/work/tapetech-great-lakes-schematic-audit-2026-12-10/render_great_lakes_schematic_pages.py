#!/usr/bin/env python3
"""Render Great Lakes' in-scope TapeTech illustration pages to lossless WebP.

These are high-resolution, full-page, source-faithful renders from Great Lakes'
PDFs. The renderer does not redraw, crop, recolor, retouch, annotate, or add
hotspots. Original PDF page numbers are preserved in output names and manifest.

Requires PyMuPDF and Pillow.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import fitz
from PIL import Image


PACKAGE_DIR = Path(__file__).resolve().parent
SOURCE_DIR = PACKAGE_DIR / "great-lakes-source-pdfs"
OUTPUT_DIR = PACKAGE_DIR / "enhanced-tapetech-library"
MANIFEST_PATH = PACKAGE_DIR / "great-lakes-enhanced-page-manifest.csv"
SUMMARY_PATH = PACKAGE_DIR / "great-lakes-enhanced-library-summary.json"
DPI = 300

# PDF page numbers are one-based. Parts-list-only pages are kept in the source
# PDFs and omitted from this diagram-only presentation library.
MODEL_PAGES: dict[str, tuple[int, ...]] = {
    "07TT": (1, 2, 3, 4),
    "07TT-C": (1, 2, 3, 4),
    "08TT": (1,),
    "14TT": (2, 3, 4, 5, 6),
    "15TTE": (1,),
    "40TT": (1,),
    "42TT": (1,),
    "45TT": (1,),
    "48TT": (1,),
    "48XTT": (1,),
    "76TT": (1,),
    "80TT": (1,),
    "81TT": (1,),
    "85TT": (1,),
    "88TTE": (1, 2),
    "90TT": (1,),
    "CA07TT": (1,),
    "EZ07TT": (1,),
    "EZ10TT": (1,),
    "EZ12TT": (1,),
    "FHTT": (1,),
    "XHTT": (1,),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_pdf_for(model: str) -> Path:
    matches = list(SOURCE_DIR.glob(f"{model}__*.pdf"))
    if len(matches) != 1:
        raise RuntimeError(f"Expected one source PDF for {model}; found {len(matches)}")
    return matches[0]


def main() -> int:
    if not fitz or not Image:
        raise SystemExit("PyMuPDF and Pillow are required")
    source_pdfs = list(SOURCE_DIR.glob("*.pdf"))
    if len(source_pdfs) != len(MODEL_PAGES):
        raise RuntimeError(
            f"Expected {len(MODEL_PAGES)} scoped source PDFs; found {len(source_pdfs)}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    for model, pages in MODEL_PAGES.items():
        source_path = source_pdf_for(model)
        source_bytes = source_path.read_bytes()
        source_hash = sha256(source_bytes)
        document = fitz.open(stream=source_bytes, filetype="pdf")
        for page_number in pages:
            if page_number < 1 or page_number > document.page_count:
                raise RuntimeError(
                    f"{model} page {page_number} is outside its {document.page_count}-page PDF"
                )
            page = document[page_number - 1]
            pixmap = page.get_pixmap(
                dpi=DPI,
                colorspace=fitz.csRGB,
                alpha=False,
                annots=True,
            )
            image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
            output_name = f"tapetech_{model.lower()}_source-page-{page_number:03}.webp"
            output_path = OUTPUT_DIR / output_name
            image.save(output_path, format="WEBP", lossless=True, method=6, exact=True)
            output_bytes = output_path.read_bytes()
            rows.append(
                {
                    "model": model,
                    "source_pdf": source_path.name,
                    "source_pdf_sha256": source_hash,
                    "source_pdf_page": page_number,
                    "output_webp": output_name,
                    "dpi": DPI,
                    "width_px": pixmap.width,
                    "height_px": pixmap.height,
                    "encoding": "lossless_webp",
                    "output_bytes": len(output_bytes),
                    "output_sha256": sha256(output_bytes),
                }
            )
        document.close()

    fields = [
        "model",
        "source_pdf",
        "source_pdf_sha256",
        "source_pdf_page",
        "output_webp",
        "dpi",
        "width_px",
        "height_px",
        "encoding",
        "output_bytes",
        "output_sha256",
    ]
    with MANIFEST_PATH.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "great_lakes_source_pdf_count": len(source_pdfs),
        "unique_tapetech_models": len(MODEL_PAGES),
        "diagram_page_count": len(rows),
        "dpi": DPI,
        "encoding": "lossless_webp",
        "source_content_changed": False,
        "hotspots_or_callouts_added": False,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
