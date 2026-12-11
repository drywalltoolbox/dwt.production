from __future__ import annotations

import csv
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TASK = Path(__file__).resolve().parent
REGISTER = TASK / "tapetech-source-faithful-artwork-draft-register.csv"
OUTPUT = TASK / "enhanced-tapetech-library/source-faithful-artwork-review-contact-sheet.jpg"
CELL_W, CELL_H, LABEL_H = 420, 300, 34

with REGISTER.open(newline="", encoding="utf-8-sig") as stream:
    rows = list(csv.DictReader(stream))
columns = 4
rows_count = (len(rows) + columns - 1) // columns
sheet = Image.new("RGB", (columns * CELL_W, rows_count * (CELL_H + LABEL_H)), "white")
draw = ImageDraw.Draw(sheet)
font = ImageFont.load_default()
for index, row in enumerate(rows):
    with Image.open(TASK / row["output"]) as opened:
        image = opened.convert("RGB")
        image.thumbnail((CELL_W - 20, CELL_H - 20), Image.Resampling.LANCZOS)
        x = (index % columns) * CELL_W + (CELL_W - image.width) // 2
        y0 = (index // columns) * (CELL_H + LABEL_H)
        y = y0 + (CELL_H - image.height) // 2
        sheet.paste(image, (x, y))
        draw.text(((index % columns) * CELL_W + 8, y0 + CELL_H + 4),
                  f"{row['model']} · PDF page {row['source_pdf_page']} · {row['output_dimensions_px']}",
                  fill="#17243b", font=font)
sheet.save(OUTPUT, "JPEG", quality=92, subsampling=0)
print(f"{OUTPUT} ({sheet.width}x{sheet.height}; {len(rows)} pages)")
