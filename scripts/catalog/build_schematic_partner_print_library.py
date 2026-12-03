#!/usr/bin/env python3
"""Build a brand-organized print library from the audited source archives."""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
from pathlib import Path
from urllib.parse import urlparse

import fitz
import requests
from PIL import Image
from pypdf import PdfReader, PdfWriter


ROOT = Path(__file__).resolve().parents[2]
SCHEMATICS = ROOT / "products/launch/media/schematics"
OUT = SCHEMATICS / "partner_review_print_library"
COLUMBIA = SCHEMATICS / "columbia_official"
TAPETECH = SCHEMATICS / "tapetech_official"
PLATINUM_RESOURCES = SCHEMATICS / "platinum_official_viewer_resources.json"
INDEX_FIELDS = [
    "brand", "title", "model_or_size_scope", "document_type", "source_url",
    "local_pdf_path", "page_count", "bytes", "sha256", "source_format", "notes",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy_immutable(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        if target.read_bytes() != source.read_bytes():
            raise FileExistsError(f"Existing print-library file differs; refusing overwrite: {target}")
        return
    shutil.copy2(source, target)


def add_pdf(writer: PdfWriter, path: Path) -> None:
    reader = PdfReader(str(path), strict=False)
    if not reader.pages:
        raise ValueError(f"No readable PDF pages: {path}")
    writer.append(reader)


def selected_pdf(source: Path, target: Path, page_numbers: list[int]) -> None:
    """Write a print-only page selection while leaving the official source intact."""
    reader = PdfReader(str(source), strict=False)
    writer = PdfWriter()
    for number in page_numbers:
        if number < 1 or number > len(reader.pages):
            raise ValueError(f"Selected page {number} is outside {source}")
        writer.add_page(reader.pages[number - 1])
    temp = target.with_suffix(".tmp.pdf")
    with temp.open("wb") as handle:
        writer.write(handle)
    temp.replace(target)


def merge_duplicate(entries: list[dict[str, str]], brand_pdfs: dict[str, list[Path]], entry: dict[str, str]) -> None:
    """Keep one printable copy of byte-identical official sheets, retaining all source labels."""
    duplicate = next((item for item in entries if item["brand"] == entry["brand"] and item["sha256"] == entry["sha256"]), None)
    if duplicate is None:
        entries.append(entry)
        brand_pdfs[entry["brand"]].append(OUT / entry["local_pdf_path"])
        return
    duplicate["title"] += " / " + entry["title"]
    duplicate["model_or_size_scope"] = "; ".join(filter(None, [duplicate["model_or_size_scope"], entry["model_or_size_scope"]]))
    duplicate["source_url"] += " | " + entry["source_url"]
    duplicate["notes"] += " Duplicate official resource with identical PDF bytes: " + entry["title"] + "."


def build_binder(files: list[Path], target: Path, title: str) -> int:
    writer = PdfWriter()
    writer.add_metadata({"/Title": title, "/Author": "Drywall Toolbox print library"})
    page_count = 0
    for path in files:
        reader = PdfReader(str(path), strict=False)
        if not reader.pages:
            raise ValueError(f"No readable PDF pages: {path}")
        writer.append(reader)
        page_count += len(reader.pages)
    temp = target.with_suffix(".tmp.pdf")
    with temp.open("wb") as handle:
        writer.write(handle)
    temp.replace(target)
    return page_count


def print_pdf_from_image(image_path: Path, target: Path, title: str) -> int:
    with Image.open(image_path) as image:
        width_px, height_px = image.size
        if width_px < 1200 or height_px < 900:
            raise ValueError(f"Official diagram image is too small for print review: {image_path} {image.size}")
        ratio = width_px / height_px
    landscape = ratio >= 1
    page_width, page_height = (792, 612) if landscape else (612, 792)
    margin = 24
    available_width = page_width - margin * 2
    available_height = page_height - margin * 2
    scale = min(available_width / width_px, available_height / height_px)
    draw_width = width_px * scale
    draw_height = height_px * scale
    x0 = (page_width - draw_width) / 2
    y0 = (page_height - draw_height) / 2

    doc = fitz.open()
    page = doc.new_page(width=page_width, height=page_height)
    page.insert_image(fitz.Rect(x0, y0, x0 + draw_width, y0 + draw_height), filename=str(image_path))
    doc.set_metadata({"title": title, "author": "Platinum Drywall Tools official schematic viewer"})
    temp = target.with_suffix(".tmp.pdf")
    doc.save(temp, garbage=4, deflate=True)
    doc.close()
    if target.exists() and target.read_bytes() != temp.read_bytes():
        # The upstream image is the authority for generated Platinum print renditions.
        # Updating this package-owned derived PDF is safe when the source has changed.
        target.unlink()
    temp.replace(target)
    return 1


def main() -> int:
    if not COLUMBIA.is_dir() or not TAPETECH.is_dir() or not PLATINUM_RESOURCES.is_file():
        raise FileNotFoundError("One or more audited brand source archives are missing")
    OUT.mkdir(parents=True, exist_ok=True)
    old_index_path = OUT / "print-library-index.csv"
    old_entries = []
    if old_index_path.is_file():
        with old_index_path.open(encoding="utf-8-sig", newline="") as handle:
            old_entries = list(csv.DictReader(handle))
    session = requests.Session()
    session.headers.update({"User-Agent": "DTB partner review print-library builder/1.0"})
    entries: list[dict[str, str]] = []
    brand_pdfs: dict[str, list[Path]] = {"Columbia": [], "TapeTech": [], "Platinum": []}

    # Columbia: schematic sheets only. Manuals and guides stay in the source archive.
    col_manifest = list(csv.DictReader((COLUMBIA / "official-resource-manifest.csv").open(encoding="utf-8-sig", newline="")))
    col_dir = OUT / "Columbia"
    for item in col_manifest:
        if item.get("resource_type", "").strip().lower() != "schematic":
            continue
        src = COLUMBIA / item["local_filename"]
        if sha256(src) != item["sha256"]:
            raise ValueError(f"Columbia source hash differs from its manifest: {src}")
        dest = col_dir / item["local_filename"]
        copy_immutable(src, dest)
        pages = len(PdfReader(str(dest), strict=False).pages)
        if pages != int(item["page_count"]):
            raise ValueError(f"Columbia page count differs from manifest: {dest}")
        merge_duplicate(entries, brand_pdfs, {
            "brand": "Columbia",
            "title": item["title"],
            "model_or_size_scope": item.get("section", ""),
            "document_type": item.get("resource_type", "Schematic"),
            "source_url": item["source_url"],
            "local_pdf_path": dest.relative_to(OUT).as_posix(),
            "page_count": str(pages),
            "bytes": str(dest.stat().st_size),
            "sha256": sha256(dest),
            "source_format": "manufacturer PDF, original bytes",
            "notes": "Source copy integrity checked against Columbia archive manifest.",
        })

    # TapeTech: current-listed tools only; include schematic PDFs.
    tt_manifest = list(csv.DictReader((TAPETECH / "official-resource-manifest.csv").open(encoding="utf-8-sig", newline="")))
    tt_dir = OUT / "TapeTech" / "Schematics"
    for item in tt_manifest:
        if item["official_product_status"] != "CURRENT_LISTED_SAVED":
            continue
        src = TAPETECH / item["local_filename"]
        if sha256(src) != item["sha256"]:
            raise ValueError(f"TapeTech source hash differs from its manifest: {src}")
        dest = tt_dir / item["local_filename"]
        if item["local_filename"] == "CTPMP_SCH.pdf":
            selected_pages = list(range(2, 10))
        elif item["local_filename"] == "MWS-TT-r5.pdf":
            selected_pages = list(range(2, 5))
        else:
            selected_pages = None
        if selected_pages:
            selected_pdf(src, dest, selected_pages)
        else:
            copy_immutable(src, dest)
        pages = len(PdfReader(str(dest), strict=False).pages)
        expected_pages = len(selected_pages) if selected_pages else int(item["page_count"])
        if pages != expected_pages:
            raise ValueError(f"TapeTech schematic page count differs from manifest: {dest}")
        merge_duplicate(entries, brand_pdfs, {
            "brand": "TapeTech",
            "title": item["title"],
            "model_or_size_scope": item["model_tags"],
            "document_type": "Schematic",
            "source_url": item["download_url"],
            "local_pdf_path": dest.relative_to(OUT).as_posix(),
            "page_count": str(pages),
            "bytes": str(dest.stat().st_size),
            "sha256": sha256(dest),
            "source_format": "manufacturer PDF, original bytes" if not selected_pages else "Print-only page selection from official manufacturer PDF",
            "notes": "Official product record is listed and is not marked discontinued or retired." + (" Print copy keeps source PDF pages 2-9 (parts diagrams, part legends, and wiring diagrams); front matter and technical data are omitted. Full official source PDF remains in the TapeTech archive." if item["local_filename"] == "CTPMP_SCH.pdf" else " Print copy keeps source PDF pages 2-4 (assembly/parts diagrams); pack-and-ship and field-installation instruction pages are omitted. Full official source PDF remains in the TapeTech archive." if item["local_filename"] == "MWS-TT-r5.pdf" else ""),
        })

    # Platinum: the manufacturer exposes print-quality diagram images in its
    # current viewer rather than linked PDFs. Preserve each fetched source image
    # and make a letter-size PDF rendition without re-rendering the artwork.
    platinum = json.loads(PLATINUM_RESOURCES.read_text(encoding="utf-8"))
    pl_dir = OUT / "Platinum"
    image_dir = pl_dir / "source_images"
    for item in platinum["resources"]:
        parsed = urlparse(item["official_image_url"])
        cdn_url = f"https://i0.wp.com/{parsed.netloc}{parsed.path}"
        image_response = session.get(cdn_url, params={"ssl": "1"}, timeout=90)
        image_response.raise_for_status()
        raw = image_response.content
        if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Platinum official image retrieval did not return PNG bytes: {cdn_url}")
        source_name = f"{item['slug']}.png"
        image_path = image_dir / source_name
        image_dir.mkdir(parents=True, exist_ok=True)
        if image_path.exists() and image_path.read_bytes() != raw:
            image_path.write_bytes(raw)
        elif not image_path.exists():
            image_path.write_bytes(raw)
        pdf_path = pl_dir / f"{item['slug']}.pdf"
        page_count = print_pdf_from_image(image_path, pdf_path, item["title"])
        merge_duplicate(entries, brand_pdfs, {
            "brand": "Platinum",
            "title": item["title"],
            "model_or_size_scope": item["model_scope"],
            "document_type": "Schematic",
            "source_url": item["official_image_url"],
            "local_pdf_path": pdf_path.relative_to(OUT).as_posix(),
            "page_count": str(page_count),
            "bytes": str(pdf_path.stat().st_size),
            "sha256": sha256(pdf_path),
            "source_format": "Print-ready PDF generated from official current viewer image",
            "notes": f"{item['generation_note']} Source image retained at {image_path.relative_to(OUT).as_posix()}; retrieval CDN: {cdn_url}.",
        })

    index_path = OUT / "print-library-index.csv"
    with index_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=INDEX_FIELDS)
        writer.writeheader()
        writer.writerows(entries)

    # Remove only prior package PDFs that disappeared from the new diagram-only
    # index. This drops previously copied manuals/guides while preserving source
    # archives and any unindexed Platinum source-image files.
    current_paths = {entry["local_pdf_path"] for entry in entries}
    for old in old_entries:
        relative = old.get("local_pdf_path", "")
        if not relative or relative in current_paths:
            continue
        stale = (OUT / Path(relative)).resolve()
        try:
            stale.relative_to(OUT.resolve())
        except ValueError as error:
            raise RuntimeError(f"Refusing to remove path outside print library: {stale}") from error
        if stale.is_file():
            stale.unlink()
    for empty_dir in (OUT / "TapeTech" / "Operation_Guides",):
        if empty_dir.is_dir() and not any(empty_dir.iterdir()):
            empty_dir.rmdir()

    summary: dict[str, dict[str, int]] = {}
    for brand in ("Columbia", "TapeTech", "Platinum"):
        items = [entry for entry in entries if entry["brand"] == brand]
        summary[brand] = {
            "documents": len(items),
            "pages": sum(int(item["page_count"]) for item in items),
        }
        binder_path = OUT / f"{brand}-Complete-Print-Binder.pdf"
        binder_pages = build_binder(brand_pdfs[brand], binder_path, f"{brand} schematic and reference library")
        if binder_pages != summary[brand]["pages"]:
            raise RuntimeError(f"Binder page count mismatch for {brand}: {binder_pages} != {summary[brand]['pages']}")

    total_documents = len(entries)
    total_pages = sum(item["pages"] for item in summary.values())
    notes = [
        "# Partner Schematic and Part Legend Print Library",
        "",
        "This directory contains schematic diagrams and part legends only, organized by brand. Each brand folder keeps individual PDFs; the three `*-Complete-Print-Binder.pdf` files combine only those diagrams for one-step printing.",
        "",
        "## Library counts",
        "",
        "| Brand | Individual documents | PDF pages |",
        "| --- | ---: | ---: |",
    ]
    notes.extend(f"| {brand} | {count['documents']} | {count['pages']} |" for brand, count in summary.items())
    notes += [f"| **Total** | **{total_documents}** | **{total_pages}** |", "", "## Coverage notes", "",
        f"- **Columbia:** {sum(1 for item in col_manifest if item.get('resource_type', '').strip().lower() == 'schematic')} official schematic resource records, consolidated to {summary['Columbia']['documents']} unique printable PDFs where the official bytes are identical. Manuals and guides remain in the separate official source archive and are omitted here.",
        f"- **TapeTech:** {sum(1 for item in tt_manifest if item['official_product_status'] == 'CURRENT_LISTED_SAVED')} current-listed schematic resource records, consolidated to {summary['TapeTech']['documents']} unique printable PDFs where official bytes are identical. The 90T revision variants remain separate. The 48 manufacturer-marked discontinued/retired entries and the unmatched 13TT entry are excluded. Operation and maintenance guides remain in the separate source archive and are omitted here.",
        "- The TapeTech CTPMP sheet is an 8-page print selection from official source pages 2-9: parts diagrams, part legends, and wiring diagrams. Its front matter and technical data page are omitted from the print binder; the complete source remains archived separately.",
        "- **Platinum:** 13 diagrams returned by the current official schematic viewer, preserved as source images and print-ready PDF renditions. The official page advertises Nail Spotters (2 sizes) and Inside 90 Degree Applicator, but neither had an image record in the current viewer response, so no diagram was fabricated. The official viewer does not state generation for the angle-head diagrams; those pages are marked for partner verification before mapping.",
        "- Platinum's viewer supplies diagram images rather than linked PDFs. Its PDF copies are print renditions of the unchanged source image, not manufacturer-supplied PDF files. The image source files are kept in `Platinum/source_images/`.",
        "- `print-library-index.csv` records every included diagram, source URL, model/size scope, page count, file size, SHA-256, and source format.",
        "- This is a source review package only; no WooCommerce, storefront schematic, or hotspot mappings were changed.",
        "",
        "## Official sources",
        "",
        "- Columbia: https://www.columbiatools.com/dealer-resources/schematics/",
        "- TapeTech schematics: https://tapetech.com/parts-and-schematics/",
        "- TapeTech operation guides: https://tapetech.com/operation-guides/",
        "- Platinum schematics: https://platinumdrywalltools.com/schematics/",
        "- Platinum viewer data: https://platinumdrywalltools.com/wp-json/platinum-schematics/v1/viewer",
        "",
    ]
    (OUT / "README.md").write_text("\n".join(notes), encoding="utf-8")
    print(json.dumps({"library": str(OUT), "by_brand": summary, "total_documents": total_documents, "total_pages": total_pages, "index": str(index_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
