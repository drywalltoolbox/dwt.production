#!/usr/bin/env python3
"""Create a review-only 07TT unified image with source-confirmed label fixes.

Only printed text is redacted and retyped. The original package image is
preserved byte-for-byte. Leader paths and drawing geometry are not edited.
This output is not a verified or production-approved schematic.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
REVIEW = ROOT / "enhanced-tapetech-library/07TT/dtb-config/manual-source-visual-review"
SOURCE = REVIEW / "assets/07TT-page1-3-unified.png"
OUTPUT = REVIEW / "assets/07TT-page1-3-unified-corrected-label-review.png"
EXPECTED_SOURCE_SHA256 = "3272d52f259813ee76356b0c2c55cc550e2b921b96f5a6f3b85a0de06b4d8b6c"
FONT_CANDIDATES = [Path("C:/Windows/Fonts/arialbd.ttf"), Path("C:/Windows/Fonts/Arialbd.ttf")]

# Each glyph box was reviewed against the unified image. Redaction is restricted
# to the printed characters; the adjacent leader segments remain from the source.
CORRECTIONS = [
    {"printed": "05100L", "correct": "051001", "erase": (28, 121, 91, 149), "text": (28, 121)},
    {"printed": "059017", "correct": "050017", "erase": (1097, 65, 1161, 94), "text": (1097, 65)},
    {"printed": "059034F", "correct": "050034F", "erase": (1350, 188, 1422, 218), "text": (1350, 188)},
    {"printed": "059266", "correct": "059264", "erase": (1090, 366, 1158, 397), "text": (1090, 366)},
    {"printed": "059073", "correct": "050073", "erase": (378, 1036, 445, 1064), "text": (378, 1036)},
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(SOURCE)
    actual_hash = sha256(SOURCE)
    if actual_hash != EXPECTED_SOURCE_SHA256:
        raise ValueError(f"Unexpected source image hash: {actual_hash}")

    font_path = next((path for path in FONT_CANDIDATES if path.is_file()), None)
    if font_path is None:
        raise FileNotFoundError("Arial bold font required for consistent label lettering")

    image = Image.open(SOURCE).convert("RGB")
    if image.size != (1448, 1086):
        raise ValueError(f"Unexpected source dimensions: {image.size}")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(font_path), 20)

    for correction in CORRECTIONS:
        draw.rectangle(correction["erase"], fill=(239, 239, 239))
        draw.text(correction["text"], correction["correct"], font=font, fill=(5, 5, 5))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, format="PNG", optimize=True)
    print({
        "output": str(OUTPUT),
        "dimensions": image.size,
        "source_sha256": actual_hash,
        "output_sha256": sha256(OUTPUT),
        "corrected_labels": [f"{row['printed']} -> {row['correct']}" for row in CORRECTIONS],
        "leader_or_geometry_edits": 0,
        "production_approved": False,
    })


if __name__ == "__main__":
    main()
