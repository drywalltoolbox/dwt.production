#!/usr/bin/env python3
"""Create deterministic, lossless, whitespace-trimmed artwork drafts from source renders.

No generated mechanical geometry is used. Every output is a pixel-exact crop of its
manifest-bound Great Lakes PDF render. The outputs are drafts until a visual reviewer
confirms no non-drawing page matter should be removed and that the whole drawing is kept.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops


TASK = Path(__file__).resolve().parent
LIBRARY = TASK / "enhanced-tapetech-library"
MANIFEST = TASK / "great-lakes-enhanced-page-manifest.csv"
OUT_REGISTER = TASK / "tapetech-source-faithful-artwork-draft-register.csv"
PADDING = 96


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    with MANIFEST.open(newline="", encoding="utf-8-sig") as stream:
        rows = [row for row in csv.DictReader(stream) if row["page_role"] == "diagram"]

    results: list[dict[str, object]] = []
    for row in rows:
        source = TASK / row["output_webp"]
        if not source.is_file():
            raise FileNotFoundError(f"Missing manifest-bound source render: {source}")
        model = row["model"]
        page = int(row["source_pdf_page"])
        out_dir = LIBRARY / model / "source-faithful-artwork" / "drafts"
        out_dir.mkdir(parents=True, exist_ok=True)
        output = out_dir / f"tapetech-{model.lower()}-diagram-page-{page:02d}-source-crop.webp"

        with Image.open(source) as opened:
            image = opened.convert("RGB")
            # Crop only the outer near-white page margin. This does not remove page
            # frame/title block or alter a single pixel within the resulting crop.
            white = Image.new("RGB", image.size, (255, 255, 255))
            difference = ImageChops.difference(image, white).convert("L")
            # Ignore only tiny antialias/scan variations under 4 levels per channel.
            mask = difference.point(lambda value: 255 if value > 4 else 0)
            bbox = mask.getbbox()
            if bbox is None:
                raise ValueError(f"Source render appears blank: {source}")
            left, top, right, bottom = bbox
            bounds = (
                max(0, left - PADDING),
                max(0, top - PADDING),
                min(image.width, right + PADDING),
                min(image.height, bottom + PADDING),
            )
            crop = image.crop(bounds)
            crop.save(output, "WEBP", lossless=True, method=6)
            # Prove the decoded output is exactly the selected source pixel region.
            with Image.open(output) as saved:
                pixel_exact = ImageChops.difference(crop, saved.convert("RGB")).getbbox() is None
            if not pixel_exact:
                raise AssertionError(f"Lossless crop pixel comparison failed: {output}")

        results.append({
            "model": model,
            "source_pdf": row["source_pdf"],
            "source_pdf_sha256": row["source_pdf_sha256"],
            "source_pdf_page": page,
            "source_render": row["output_webp"],
            "source_render_sha256": sha256(source),
            "source_render_dimensions_px": f"{row['width_px']}x{row['height_px']}",
            "output": output.relative_to(TASK).as_posix(),
            "output_sha256": sha256(output),
            "output_dimensions_px": f"{crop.width}x{crop.height}",
            "source_crop_bounds_px_left_top_right_bottom": ",".join(map(str, bounds)),
            "pixel_exact_crop": pixel_exact,
            "method": "manifest-bound lossless PDF render; outer near-white margin crop only",
            "qa_state": "draft_unreviewed",
            "review_note": "Full page frame/title block retained; verify crop contains complete diagram and decide whether page matter needs a separately reviewed removal pass.",
        })

    if len(results) != 33:
        raise AssertionError(f"Expected 33 source diagram pages; found {len(results)}")
    fields = list(results[0])
    with OUT_REGISTER.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    summary = {
        "models": len({str(row["model"]) for row in results}),
        "diagram_pages": len(results),
        "pixel_exact_crops": sum(bool(row["pixel_exact_crop"]) for row in results),
        "qa_state": "draft_unreviewed",
        "register": OUT_REGISTER.name,
        "method": "Deterministic crop of manifest-bound lossless Great Lakes PDF page renders; no image generation or geometry edits.",
    }
    (TASK / "tapetech-source-faithful-artwork-draft-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
