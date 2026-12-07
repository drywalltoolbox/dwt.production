#!/usr/bin/env python3
"""Build a brand-organized print library from the audited source archives."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from pathlib import Path

import fitz
import pypdf.filters as pypdf_filters
from pypdf import PdfReader, PdfWriter


ROOT = Path(__file__).resolve().parents[2]
SCHEMATICS = ROOT / "products/launch/media/schematics"
OUT = SCHEMATICS / "partner_review_print_library"
COLUMBIA = SCHEMATICS / "columbia_official"
TAPETECH = SCHEMATICS / "tapetech_official"
PLATINUM_SOURCE = SCHEMATICS / "Platinum_Schematic_Diagrams"
INDEX_FIELDS = [
    "brand", "title", "model_or_size_scope", "document_type", "source_url",
    "local_pdf_path", "page_count", "bytes", "sha256", "source_format", "notes",
    "source_pdf_path", "source_page_count", "source_bytes", "source_sha256",
    "catalog_product_id", "catalog_product_sku", "catalog_product_name",
    "manufacturer_mpn", "catalog_match_status", "catalog_review_note",
]
VERSION_AUDIT_FIELDS = [
    "brand", "official_title", "model_or_size_scope", "official_status", "selection_status",
    "selection_reason", "retained_replacement", "source_filename", "source_url", "source_sha256",
]

# Columbia's official resource page includes historic documents for owners of
# older tools. These exact-title decisions keep the newest matching resource in
# the print set while leaving every original source file untouched in archive.
COLUMBIA_SUPERSEDED_BY = {
    "Classic Angle Head": "3\" Angle Head 2022",
    "Classic Angle Head Quick Release": "Angle Head Quick Release",
    "Classic Automatic Taper Body": "Automatic Taper Body 2022",
    "Classic Automatic Taper Head": "Automatic Taper Head 2022",
    "Automatic Taper Body 2018": "Automatic Taper Body 2022",
    "Predator Automatic Taper Body": "Automatic Taper Body 2022",
    "Predator Automatic Taper Body 2017": "Automatic Taper Body 2022",
    "Automatic Taper Head Cam Lock": "Automatic Taper Head 2022",
    "Corner Flusher Box 2014": "Corner Flusher Box 2022",
    "Classic Corner Flusher Box": "Corner Flusher Box 2022",
    "Dropdown Extendable Handles": "Reachline Extendable Handles",
    "Classic 180 Grip Box Handle": "180 Grip Box Handle",
    "Classic Flat Box Handle": "180 Grip Box Handle",
    "Classic Closet Monster Handle": "Closet Monster Handle",
    "Classic Extendable Box Handle": "180 Grip Extendable Box Handle",
    "Classic Extendable Box Handle Reservoir": "180 Grip Extendable Box Handle Reservoir",
    "Classic Extendable Box Handle Extension": "180 Grip Extendable Box Handle Extension",
    "Classic Extendable Box Handle Head": "180 Grip Extendable Box Handle Head",
    "Flat Finisher Box Hinged Door": "Flat Finisher Box Hinged Door 2022",
    "Classic Flat Finisher Box": "Flat Finisher Box Hinged Door 2022",
    "Fat Boy Box Hinged Door 2015": "Fat Boy Box Hinged Door 2019",
    "Classic Fat Boy Box": "Fat Boy Box Hinged Door 2019",
    "Regular Mud Pump 2019": "Mud Pump 2022",
    "Tall Boy Mud Pump 2018": "Tall Boy Mud Pump 2022",
    "Tall Boy Mud Pump 2016": "Tall Boy Mud Pump 2022",
    "Box Filler 2014": "Box Filler 2019",
    "Nail Spotter Hinged Door": "Nail Spotter 2022",
    "Classic Nail Spotter": "Nail Spotter 2022",
    "Compound Tube 2016": "Compound Tube 2022",
    "Compound Tube 2014": "Compound Tube 2022",
    "Compound Tube 2009": "Compound Tube 2022",
    "Cam Lock Tube": "Cam Lock Tube 2019",
    "Classic Combo Flusher": "Combo Flusher",
    "Semi Automatic Taper Classic": "Semi Automatic Taper 2022",
}
COLUMBIA_SUPERSEDED_FILES = {
    # The duplicate-title files were both uploaded by Columbia, but the 2024
    # official file is the latest-hosted copy; both drawings identify 2015.
    "2_Wheel_Internal_Corner_Applicator.pdf": "ICA1-2-2015.pdf",
    "4_Wheel_Internal_Corner_Applicator.pdf": "ICA1-4-2015.pdf",
}
COLUMBIA_DIRECT_CATALOG_SKUS = {
    "Extension_Housing_Schematic.pdf": ["HH5"],
    "422_Flat_Applicator.pdf": ["CFLT"],
    "OutsideCornerRollers-2016.pdf": ["COBCR"],
}
TAPETECH_SUPERSEDED_FILES = {
    "90T_SCH.pdf": "90T-rD.pdf",
    "90T_SCH_pre2014.pdf": "90T-rD.pdf",
}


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


def fitted_font_size(text: str, fontname: str, max_size: float, min_size: float, width: float) -> float:
    size = max_size
    while size > min_size and fitz.get_text_length(text, fontname=fontname, fontsize=size) > width:
        size -= 0.25
    return size


def compact_product_identity(products: list[dict[str, str]]) -> str:
    pairs = list(dict.fromkeys(
        (product.get("SKU", "").strip(), product.get("Name", "").strip())
        for product in products if product.get("SKU")
    ))
    if not pairs:
        return ""
    names = [name for _, name in pairs]
    if len(pairs) > 1:
        prefix_parts = [name.rsplit(" - ", 1) for name in names]
        if all(len(item) == 2 for item in prefix_parts) and len({item[0] for item in prefix_parts}) == 1:
            return prefix_parts[0][0] + " (" + ", ".join(
                f"{suffix} [{sku}]" for (sku, _), (_, suffix) in zip(pairs, prefix_parts)
            ) + ")"
        words = [name.split() for name in names]
        common_suffix: list[str] = []
        for tokens in zip(*(reversed(item) for item in words)):
            if len({token.casefold() for token in tokens}) != 1:
                break
            common_suffix.insert(0, tokens[0])
        if len(common_suffix) >= 2:
            suffix = " ".join(common_suffix)
            variants = []
            for sku, name in pairs:
                prefix = name[: -len(suffix)].strip().rstrip(" -")
                variants.append(f"{prefix} [{sku}]")
            return suffix + " (" + ", ".join(variants) + ")"
    return "; ".join(f"{sku} - {name}" if name else sku for sku, name in pairs)


def one_line_header_identity(
    brand: str,
    title: str,
    products: list[dict[str, str]],
    *,
    unmatched_skus: list[str] | None = None,
    qualification: str = "",
) -> str:
    identity = compact_product_identity(products)
    if not identity and unmatched_skus:
        title_codes = {match.group(0).casefold() for match in re.finditer(r"(?<![A-Z0-9])[A-Z0-9][A-Z0-9.-]*(?![A-Z0-9])", title, re.IGNORECASE)}
        identity = ", ".join(sku for sku in dict.fromkeys(unmatched_skus) if sku.casefold() not in title_codes)
    if identity and qualification:
        identity += f" ({qualification})"
    parts = [brand.upper(), title]
    if identity:
        parts.append(identity)
    return "  |  ".join(parts)


def write_platinum_page_header(
    target: Path,
    *,
    source: Path,
    drawing: str,
    products: list[dict[str, str]],
    status: str,
) -> None:
    """Add one aligned identity line without duplicating product identifiers."""
    source_doc = fitz.open(source)
    if len(source_doc) != 1:
        source_doc.close()
        raise ValueError(f"Expected one supplier drawing page: {source}")
    source_page = source_doc[0]
    width, height = source_page.rect.width, source_page.rect.height
    header_height = min(26.0, max(22.0, height * 0.04))
    doc = fitz.open()
    page = doc.new_page(width=width, height=height)
    ink = (0.11, 0.17, 0.22)
    page.draw_rect(fitz.Rect(0, 0, width, header_height), color=ink, fill=ink)
    pad = min(22.0, width * 0.035)
    qualification = "fitment unverified" if "HOLD" in status.upper() or "UNVERIFIED" in status.upper() else ""
    title = one_line_header_identity("Platinum", drawing, products, qualification=qualification)
    title_width = width - (2 * pad)
    title_size = fitted_font_size(title, "hebo", 8.5, 4.6, title_width)
    page.insert_text((pad, 15), title, fontname="hebo", fontsize=title_size, color=(1, 1, 1))

    # Preserve the supplier artwork as vector content and place it below the
    # new header; the separate source PDF remains byte-identical.
    page.show_pdf_page(fitz.Rect(0, header_height, width, height), source_doc, 0, keep_proportion=True)

    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(".tmp.pdf")
    doc.save(temp, garbage=4, deflate=True)
    doc.close()
    source_doc.close()
    temp.replace(target)


def write_identified_pdf(
    target: Path,
    *,
    source: Path,
    brand: str,
    title: str,
    products: list[dict[str, str]],
    status: str,
    selected_pages: list[int] | None = None,
    header_title: str | None = None,
    unmatched_skus: list[str] | None = None,
) -> int:
    """Normalize source-page rotations, then add one slim product identity line."""
    source_reader = PdfReader(str(source), strict=False)
    source_count = len(source_reader.pages)
    page_numbers = selected_pages or list(range(1, source_count + 1))
    if not page_numbers or any(number < 1 or number > source_count for number in page_numbers):
        raise ValueError(f"Invalid page selection for identified PDF: {source}")

    target.parent.mkdir(parents=True, exist_ok=True)
    normalized = target.with_name(target.stem + ".normalized.tmp.pdf")
    normalized_writer = PdfWriter()
    for number in page_numbers:
        source_page = source_reader.pages[number - 1]
        # A few manufacturer pages contain highly compressed vector arrays
        # whose decoded stream is just over pypdf's 75 MB default. Permit up
        # to 150 MB for this single-page rotation normalization operation;
        # restore the library default immediately afterward.
        stream_limit = pypdf_filters.MAX_ARRAY_BASED_STREAM_OUTPUT_LENGTH
        zlib_limit = pypdf_filters.ZLIB_MAX_OUTPUT_LENGTH
        try:
            pypdf_filters.MAX_ARRAY_BASED_STREAM_OUTPUT_LENGTH = 150_000_000
            pypdf_filters.ZLIB_MAX_OUTPUT_LENGTH = 150_000_000
            source_page.transfer_rotation_to_content()
        finally:
            pypdf_filters.MAX_ARRAY_BASED_STREAM_OUTPUT_LENGTH = stream_limit
            pypdf_filters.ZLIB_MAX_OUTPUT_LENGTH = zlib_limit
        normalized_writer.add_page(source_page)
    with normalized.open("wb") as handle:
        normalized_writer.write(handle)
    source_doc = fitz.open(normalized)

    qualification = ""

    brand_colors = {
        "Columbia": ((0.10, 0.17, 0.25), (0.0, 0.39, 0.57)),
        "TapeTech": ((0.10, 0.17, 0.25), (0.85, 0.36, 0.10)),
    }
    ink, _accent = brand_colors.get(brand, ((0.11, 0.17, 0.22), (0.0, 0.34, 0.48)))
    output = fitz.open()
    pad_ratio = 0.028
    for output_index in range(1, len(page_numbers) + 1):
        source_page = source_doc[output_index - 1]
        width, height = source_page.rect.width, source_page.rect.height
        header_height = min(26.0, max(22.0, height * 0.04))
        pad = min(18.0, width * pad_ratio)
        page = output.new_page(width=width, height=height)
        page.draw_rect(fitz.Rect(0, 0, width, header_height), color=ink, fill=ink)
        available = width - 2 * pad
        line = one_line_header_identity(
            brand, header_title or title, products,
            unmatched_skus=unmatched_skus, qualification=qualification,
        )
        line_size = fitted_font_size(line, "hebo", 8.5, 4.6, available)
        page.insert_text((pad, 15), line, fontname="hebo", fontsize=line_size, color=(1, 1, 1))
        page.show_pdf_page(fitz.Rect(0, header_height, width, height), source_doc, output_index - 1, keep_proportion=True)

    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(".tmp.pdf")
    output.save(temp, garbage=4, deflate=True)
    output.close()
    source_doc.close()
    temp.replace(target)
    normalized.unlink(missing_ok=True)
    return len(page_numbers)


def catalog_rows_by_sku(catalog_rows: list[dict[str, str]], wc_ids: dict[str, str]) -> dict[str, dict[str, str]]:
    """Index published catalog identities without fuzzy or display-name matching."""
    output = {}
    for item in catalog_rows:
        sku = (item.get("SKU") or "").strip()
        if not sku or item.get("Published") != "1":
            continue
        output[sku.casefold()] = {
            "ID": wc_ids.get(sku.casefold(), ""),
            "SKU": sku,
            "Name": (item.get("Name") or "").strip().replace("\ufffd", "®"),
            "MPN": (item.get("Meta: _dtb_mpn") or "").strip() or (item.get("Meta: schema_mpn") or "").strip(),
        }
    return output


def columbia_schematic_id(item: dict[str, str]) -> tuple[str, str]:
    """Conservative title/category bridge to the existing Columbia catalog links."""
    title = (item.get("title") or "").casefold()
    section = (item.get("section") or "").casefold()
    pairs = (
        (("angle head",), "columbia-angle-head"),
        (("corner flusher box",), "columbia-throttle-box"),
        (("180 grip", "bent box handle"), "columbia-flat-box-handle"),
        (("reachline", "long extendable handle", "extendable box handle"), "columbia-long-extendable-handle"),
        (("predator", "automatic taper"), "columbia-predator-taper"),
        (("automatic taper",), "columbia-predator-taper"),
        (("semi automatic taper", "semi-automatic taper"), "columbia-semi-automatic-taper"),
        (("corner cobra",), "columbia-corner-cobra"),
        (("inside corner roller",), "columbia-inside-corner-roller"),
        (("outside corner roller", "standard outside corner roller"), "columbia-standard-outside-corner-roller"),
        (("matrix",), "columbia-matrix"),
        (("extension housing",), "columbia-matrix"),
        (("closet monster",), "columbia-closet-monster-flat-box-handle"),
        (("reachline", "long extendable handle"), "columbia-long-extendable-handle"),
        (("fat boy",), "columbia-fat-boy-box"),
        (("automatic flat", "automatic box"), "columbia-automatic-flat-box"),
        (("flat finisher", "flat box"), "columbia-flat-box"),
        (("tall boy mud pump",), "columbia-tall-boy-mud-pump"),
        (("mud pump", "regular mud pump"), "columbia-mud-pump"),
        (("box filler",), "columbia-box-filler"),
        (("gooseneck",), "columbia-gooseneck-adapter"),
        (("nail spotter",), "columbia-nailspotter"),
        (("two-way internal corner", "2 way internal corner"), "columbia-2-way-internal-corner"),
        (("internal corner applicator", "inside corner applicator"), "columbia-inside-corner-applicator"),
        (("external corner applicator", "external corner"), "columbia-external-corner-applicator"),
        (("cam lock tube",), "columbia-cam-lock-tube"),
        (("compound tube",), "columbia-compound-tube"),
        (("direct flusher", "direct corner flusher"), "columbia-direct-corner-flusher"),
        (("combo flusher",), "columbia-combo-flusher"),
        (("standard corner flusher",), "columbia-standard-corner-flusher"),
        (("tomahawk", "smoothing blade"), "columbia-tomahawk-smoothing-blades"),
    )
    for terms, schematic_id in pairs:
        if any(term in title for term in terms):
            if "classic" in title or re.search(r"\b(2007|2009|2014|2015|2016|2017|2018)\b", title):
                return schematic_id, "CATALOG FAMILY REFERENCE ONLY - LEGACY DRAWING; revision/fitment not asserted"
            return schematic_id, "CATALOG FAMILY LINK - DRAWING REVISION/FITMENT NOT ASSERTED"
    if "angle head" in section:
        return "columbia-angle-head", "CATALOG FAMILY LINK - DRAWING REVISION/FITMENT NOT ASSERTED"
    return "", "NO EXACT CATALOG FAMILY LINK ESTABLISHED"


def merge_duplicate(entries: list[dict[str, str]], brand_pdfs: dict[str, list[Path]], entry: dict[str, str]) -> None:
    """Keep one printable copy of byte-identical official sheets, retaining all source labels."""
    duplicate = next((item for item in entries if item["brand"] == entry["brand"] and item["sha256"] == entry["sha256"]), None)
    if duplicate is None:
        entries.append(entry)
        brand_pdfs[entry["brand"]].append(OUT / entry["local_pdf_path"])
        return
    duplicate_path = (OUT / entry["local_pdf_path"]).resolve()
    canonical_path = (OUT / duplicate["local_pdf_path"]).resolve()
    try:
        duplicate_path.relative_to(OUT.resolve())
    except ValueError as error:
        raise RuntimeError(f"Refusing to remove duplicate outside print library: {duplicate_path}") from error
    if duplicate_path != canonical_path and duplicate_path.is_file() and sha256(duplicate_path) == entry["sha256"]:
        duplicate_path.unlink()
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


def main() -> int:
    if not COLUMBIA.is_dir() or not TAPETECH.is_dir() or not PLATINUM_SOURCE.is_dir():
        raise FileNotFoundError("One or more audited brand source archives are missing")
    OUT.mkdir(parents=True, exist_ok=True)
    old_index_path = OUT / "print-library-index.csv"
    old_entries = []
    if old_index_path.is_file():
        with old_index_path.open(encoding="utf-8-sig", newline="") as handle:
            old_entries = list(csv.DictReader(handle))
    entries: list[dict[str, str]] = []
    version_audit: list[dict[str, str]] = []
    brand_pdfs: dict[str, list[Path]] = {"Columbia": [], "TapeTech": [], "Platinum": []}

    catalog = list(csv.DictReader((ROOT / "products/launch/official/dtb_official_catalog.csv").open(encoding="utf-8-sig", newline="")))
    wc_export = list(csv.DictReader((ROOT / "products/launch/official/wc-product-export-19-11-2026.csv").open(encoding="utf-8-sig", newline="")))
    wc_ids = {item.get("SKU", "").casefold(): item.get("ID", "") for item in wc_export if item.get("SKU") and item.get("ID")}
    products_by_sku = catalog_rows_by_sku(catalog, wc_ids)

    # Current product-to-schematic relationships are the authoritative bridge for
    # Columbia family links. Header labels still distinguish family linkage from
    # exact revision/fitment confirmation.
    links_path = ROOT / "frontend/src/data/productSchematicLinks.generated.js"
    links_text = links_path.read_text(encoding="utf-8")
    links_start, links_end = links_text.index("{"), links_text.rindex("};") + 1
    product_schematic_links = json.loads(links_text[links_start:links_end])
    products_by_schematic: dict[str, list[dict[str, str]]] = {}
    for sku, relationship in product_schematic_links.items():
        if relationship.get("brand") not in ("Columbia Tools", "Columbia Taping Tools"):
            continue
        product = products_by_sku.get(sku.casefold())
        if product:
            products_by_schematic.setdefault(relationship["schematicId"], []).append(product)

    # Columbia: schematic sheets only. Group identical original PDFs before
    # adding page headers so byte-identical duplicate resources remain one print.
    col_manifest = list(csv.DictReader((COLUMBIA / "official-resource-manifest.csv").open(encoding="utf-8-sig", newline="")))
    col_groups: dict[str, list[dict[str, str]]] = {}
    for item in col_manifest:
        if item.get("resource_type", "").strip().lower() != "schematic":
            continue
        replacement = COLUMBIA_SUPERSEDED_BY.get(item["title"])
        replacement = COLUMBIA_SUPERSEDED_FILES.get(item["local_filename"], replacement)
        if replacement:
            reason = "Superseded/legacy diagram; latest matching official schematic retained. Original remains in Columbia source archive."
            if item["local_filename"] in COLUMBIA_SUPERSEDED_FILES:
                reason = "Duplicate tool/title resource; newer-hosted official source retained. Both sources identify the same 2015 drawing."
            version_audit.append({
                "brand": "Columbia", "official_title": item["title"], "model_or_size_scope": item.get("section", ""),
                "official_status": "OFFICIAL_RESOURCE", "selection_status": "EXCLUDED_SUPERSEDED",
                "selection_reason": reason, "retained_replacement": replacement,
                "source_filename": item["local_filename"], "source_url": item["source_url"], "source_sha256": item["sha256"],
            })
            continue
        col_groups.setdefault(item["sha256"], []).append(item)
        version_audit.append({
            "brand": "Columbia", "official_title": item["title"], "model_or_size_scope": item.get("section", ""),
            "official_status": "OFFICIAL_RESOURCE", "selection_status": "SELECTED_CURRENT_PRINT",
            "selection_reason": "Newest retained distinct tool/model or component schematic after version and duplicate review.",
            "retained_replacement": item["local_filename"], "source_filename": item["local_filename"],
            "source_url": item["source_url"], "source_sha256": item["sha256"],
        })
    for source_hash, group in col_groups.items():
        first = group[0]
        for duplicate in group[1:]:
            for audit in version_audit:
                if audit["brand"] == "Columbia" and audit["source_filename"] == duplicate["local_filename"]:
                    audit["selection_status"] = "CONSOLIDATED_IDENTICAL_SOURCE"
                    audit["selection_reason"] = "Byte-identical source consolidated onto the retained print page; original source remains archived."
                    audit["retained_replacement"] = first["local_filename"]
                    break
        src = COLUMBIA / first["local_filename"]
        if sha256(src) != source_hash or any(item["sha256"] != source_hash for item in group):
            raise ValueError(f"Columbia source hash differs from its manifest: {src}")
        source_copy = OUT / "Columbia" / "Source" / first["local_filename"]
        copy_immutable(src, source_copy)
        page_count = len(PdfReader(str(source_copy), strict=False).pages)
        if any(page_count != int(item["page_count"]) for item in group):
            raise ValueError(f"Columbia source page count differs from manifest: {source_copy}")
        titles = list(dict.fromkeys(item["title"] for item in group))
        mappings = [columbia_schematic_id(item) for item in group]
        schematic_ids = list(dict.fromkeys(sid for sid, _ in mappings if sid))
        matched_by_sku = {p["SKU"].casefold(): p for sid in schematic_ids for p in products_by_schematic.get(sid, [])}
        for item in group:
            for sku in COLUMBIA_DIRECT_CATALOG_SKUS.get(item["local_filename"], []):
                product = products_by_sku.get(sku.casefold())
                if product:
                    matched_by_sku[product["SKU"].casefold()] = product
        matched_products = list(matched_by_sku.values())
        match_status = "; ".join(dict.fromkeys(status for _, status in mappings))
        if not matched_products:
            match_status = "NO DTB CATALOG SKU LINK ESTABLISHED"
        elif not schematic_ids:
            match_status = "EXACT CATALOG SKU IDENTIFIED IN OFFICIAL DRAWING"
        title = " / ".join(titles)
        output_name = f"{Path(first['local_filename']).stem}-identified.pdf"
        print_path = OUT / "Columbia" / "Printable" / output_name
        write_identified_pdf(
            print_path, source=source_copy, brand="Columbia", title=title,
            products=matched_products, status=match_status,
            header_title=titles[0],
        )
        product_skus = "; ".join(product["SKU"] for product in matched_products)
        product_names = "; ".join(product["Name"] for product in matched_products)
        product_ids = "; ".join(product["ID"] for product in matched_products if product.get("ID"))
        product_mpns = "; ".join(product["MPN"] for product in matched_products if product.get("MPN"))
        brand_pdfs["Columbia"].append(print_path)
        entries.append({
            "brand": "Columbia", "title": title,
            "model_or_size_scope": "; ".join(dict.fromkeys(item.get("section", "") for item in group)),
            "document_type": "Schematic", "source_url": " | ".join(item["source_url"] for item in group),
            "local_pdf_path": print_path.relative_to(OUT).as_posix(), "page_count": str(page_count),
            "bytes": str(print_path.stat().st_size), "sha256": sha256(print_path),
            "source_format": "Official Columbia PDF with in-page DTB header; source PDF preserved separately",
            "notes": f"Original source hash verified against Columbia archive manifest. {match_status}.",
            "source_pdf_path": source_copy.relative_to(OUT).as_posix(), "source_page_count": str(page_count),
            "source_bytes": str(source_copy.stat().st_size), "source_sha256": source_hash,
            "catalog_product_id": product_ids, "catalog_product_sku": product_skus,
            "catalog_product_name": product_names, "manufacturer_mpn": product_mpns,
            "catalog_match_status": match_status, "catalog_review_note": "; ".join(schematic_ids) or "No family link resolved.",
        })

    # TapeTech: only current-listed products; group byte-identical variant sheets
    # so one in-page header lists every exact related current catalog SKU.
    tt_manifest = list(csv.DictReader((TAPETECH / "official-resource-manifest.csv").open(encoding="utf-8-sig", newline="")))
    tt_groups: dict[str, list[dict[str, str]]] = {}
    for item in tt_manifest:
        filename = item.get("local_filename", "")
        if item["official_product_status"] != "CURRENT_LISTED_SAVED":
            is_retired = item["official_product_status"] == "DISCONTINUED_OR_RETIRED_NOT_SAVED"
            version_audit.append({
                "brand": "TapeTech", "official_title": item["title"], "model_or_size_scope": item.get("model_tags", ""),
                "official_status": item["official_product_status"], "selection_status": "EXCLUDED_DISCONTINUED_OR_RETIRED" if is_retired else "EXCLUDED_UNVERIFIED_PRODUCT",
                "selection_reason": item.get("status_evidence", "No exact official current product status was verified."),
                "retained_replacement": "", "source_filename": filename,
                "source_url": item.get("download_url") or item.get("source_document_url", ""), "source_sha256": item.get("sha256", ""),
            })
            continue
        if filename in TAPETECH_SUPERSEDED_FILES:
            version_audit.append({
                "brand": "TapeTech", "official_title": item["title"], "model_or_size_scope": item.get("model_tags", ""),
                "official_status": item["official_product_status"], "selection_status": "EXCLUDED_SUPERSEDED_VERSION",
                "selection_reason": "A newer official schematic revision for the same current product is retained. Original remains in TapeTech source archive.",
                "retained_replacement": TAPETECH_SUPERSEDED_FILES[filename], "source_filename": filename,
                "source_url": item.get("download_url", ""), "source_sha256": item["sha256"],
            })
            continue
        tt_groups.setdefault(item["sha256"], []).append(item)
        version_audit.append({
            "brand": "TapeTech", "official_title": item["title"], "model_or_size_scope": item.get("model_tags", ""),
            "official_status": item["official_product_status"], "selection_status": "SELECTED_CURRENT_PRINT",
            "selection_reason": "Latest available official schematic for this current-listed product; byte-identical shared variant sheets are consolidated.",
            "retained_replacement": filename, "source_filename": filename,
            "source_url": item.get("download_url", ""), "source_sha256": item["sha256"],
        })
    for source_hash, group in tt_groups.items():
        first = group[0]
        for duplicate in group[1:]:
            for audit in version_audit:
                if audit["brand"] == "TapeTech" and audit["source_filename"] == duplicate["local_filename"]:
                    audit["selection_status"] = "CONSOLIDATED_SHARED_VARIANT_DIAGRAM"
                    audit["selection_reason"] = "Byte-identical official drawing shared by multiple current product variants; one print page lists every linked SKU."
                    audit["retained_replacement"] = first["local_filename"]
                    break
        src = TAPETECH / first["local_filename"]
        if sha256(src) != source_hash or any(item["sha256"] != source_hash for item in group):
            raise ValueError(f"TapeTech source hash differs from its manifest: {src}")
        source_copy = OUT / "TapeTech" / "Source" / first["local_filename"]
        copy_immutable(src, source_copy)
        source_page_count = len(PdfReader(str(source_copy), strict=False).pages)
        selected_pages = list(range(2, 10)) if first["local_filename"] == "CTPMP_SCH.pdf" else list(range(2, 5)) if first["local_filename"] == "MWS-TT-r5.pdf" else None
        print_page_count = len(selected_pages) if selected_pages else source_page_count
        if any(int(item["page_count"]) != source_page_count for item in group):
            raise ValueError(f"TapeTech source page count differs from manifest: {source_copy}")

        matched_products: list[dict[str, str]] = []
        unmatched_skus: list[str] = []
        for item in group:
            for evidence in item.get("status_evidence", "").split(" | "):
                match = re.search(r"->\s*SKU\s+([^\s(]+)", evidence, flags=re.IGNORECASE)
                if not match:
                    continue
                sku = match.group(1).strip()
                product = products_by_sku.get(sku.casefold())
                if product is None:
                    unmatched_skus.append(sku)
                elif product["SKU"].casefold() not in {p["SKU"].casefold() for p in matched_products}:
                    matched_products.append(product)
        titles = list(dict.fromkeys(item["title"] for item in group))
        title = " / ".join(titles)
        scopes = list(dict.fromkeys(item.get("model_tags", "") for item in group if item.get("model_tags")))
        if unmatched_skus:
            match_status = "CURRENT OFFICIAL PRODUCT; CATALOG SKU NOT FOUND: " + ", ".join(dict.fromkeys(unmatched_skus))
        else:
            match_status = "CURRENT OFFICIAL PRODUCT STATUS; SKU/MPN LINKS FROM MANIFEST EVIDENCE"
        print_path = OUT / "TapeTech" / "Printable" / f"{Path(first['local_filename']).stem}-identified.pdf"
        page_count = write_identified_pdf(
            print_path, source=source_copy, brand="TapeTech", title=title,
            products=matched_products, status=match_status,
            selected_pages=selected_pages,
            header_title=titles[0] if len(titles) == 1 else titles[0] + " (shared diagram)",
            unmatched_skus=list(dict.fromkeys(unmatched_skus)),
        )
        if page_count != print_page_count:
            raise ValueError(f"TapeTech print page count differs from selected source pages: {print_path}")
        product_skus = "; ".join(product["SKU"] for product in matched_products)
        product_names = "; ".join(product["Name"] for product in matched_products)
        product_ids = "; ".join(product["ID"] for product in matched_products if product.get("ID"))
        product_mpns = "; ".join(product["MPN"] for product in matched_products if product.get("MPN"))
        selection_note = ""
        if first["local_filename"] == "CTPMP_SCH.pdf":
            selection_note = " Print copy keeps source pages 2-9 (parts diagrams, part legends, and wiring diagrams); front matter/technical data omitted."
        elif first["local_filename"] == "MWS-TT-r5.pdf":
            selection_note = " Print copy keeps source pages 2-4 (assembly/parts diagrams); instruction pages omitted."
        entries.append({
            "brand": "TapeTech", "title": title, "model_or_size_scope": ", ".join(scopes),
            "document_type": "Schematic", "source_url": " | ".join(item["download_url"] for item in group),
            "local_pdf_path": print_path.relative_to(OUT).as_posix(), "page_count": str(page_count),
            "bytes": str(print_path.stat().st_size), "sha256": sha256(print_path),
            "source_format": "Official TapeTech page(s) with in-page DTB header; source PDF preserved separately",
            "notes": f"All linked products have CURRENT_LISTED_SAVED source status.{selection_note}",
            "source_pdf_path": source_copy.relative_to(OUT).as_posix(), "source_page_count": str(source_page_count),
            "source_bytes": str(source_copy.stat().st_size), "source_sha256": source_hash,
            "catalog_product_id": product_ids, "catalog_product_sku": product_skus,
            "catalog_product_name": product_names, "manufacturer_mpn": product_mpns,
            "catalog_match_status": match_status,
            "catalog_review_note": "; ".join(unmatched_skus),
        })
        brand_pdfs["TapeTech"].append(print_path)

    # Platinum: source PDFs remain byte-identical copies; standalone print PDFs
    # add a catalog ID sheet before each untouched supplier drawing.
    platinum_manifest = list(csv.DictReader((PLATINUM_SOURCE / "File manifest.csv").open(encoding="utf-8-sig", newline="")))
    platinum_crosswalk = list(csv.DictReader((PLATINUM_SOURCE / "Product cross-reference.csv").open(encoding="utf-8-sig", newline="")))
    crosswalk_by_drawing = {item["Drawing"]: item for item in platinum_crosswalk}
    platinum_products = {
        item["SKU"]: item
        for item in catalog
        if item.get("Meta: _dtb_brand_key") == "platinum" and item.get("Published") == "1" and item.get("SKU")
    }
    for item in platinum_manifest:
        src = PLATINUM_SOURCE / item["ZIP path"]
        expected_hash = item["SHA-256"]
        if not src.is_file() or sha256(src) != expected_hash or src.stat().st_size != int(item["Bytes"]):
            raise ValueError(f"Platinum source differs from its source-of-truth manifest: {src}")
        relative_source = Path(item["ZIP path"])
        source_copy = OUT / "Platinum" / "Source" / relative_source
        copy_immutable(src, source_copy)
        page_count = len(PdfReader(str(source_copy), strict=False).pages)
        if page_count != 1:
            raise ValueError(f"Expected one supplier schematic page: {source_copy} has {page_count}")
        drawing = item.get("Drawing", "")
        version_audit.append({
            "brand": "Platinum", "official_title": drawing, "model_or_size_scope": item.get("Category", ""),
            "official_status": "SOURCE_OF_TRUTH_PACKAGE", "selection_status": "SELECTED_CURRENT_PRINT",
            "selection_reason": "Included in the current Platinum source-of-truth package; no superseding duplicate identified within this 20-drawing source set.",
            "retained_replacement": item.get("Original filename", relative_source.name),
            "source_filename": item.get("Original filename", relative_source.name),
            "source_url": item.get("Source email", ""), "source_sha256": expected_hash,
        })
        crosswalk = crosswalk_by_drawing.get(drawing)
        if crosswalk is None:
            raise ValueError(f"No Platinum catalog cross-reference was supplied for {drawing}")
        matched_products = []
        for sku in [part.strip() for part in crosswalk["Catalog product SKU(s)"].split(";") if part.strip()]:
            product = platinum_products.get(sku)
            if product is None:
                raise ValueError(f"Platinum cross-reference SKU is not a published catalog product: {sku} ({drawing})")
            matched_products.append({
                "ID": wc_ids.get(sku.casefold(), ""),
                "ID source": "2026-11-19 local product export",
                "SKU": sku,
                "Name": product.get("Name", ""),
                "MPN": product.get("Meta: _dtb_mpn", "").strip() or product.get("Meta: schema_mpn", "").strip(),
            })
        review_note = item.get("Verification and scope", "").strip()
        if drawing in ("2.5-inch corner flusher", "3.5-inch corner flusher"):
            review_note += " This is a corner flusher drawing (25CF/35CF), not a corner finisher drawing (CF25/CF35)."
        if drawing == "10-inch flat box - second generation":
            review_note += " Verified second-generation flat-box source; do not extend its parts mapping to other widths without size-specific confirmation."
        if drawing in ("2.5-inch corner flusher", "3.5-inch corner flusher"):
            review_note += " Do not treat this as an angle-head schematic."
        catalog_skus = "; ".join(product["SKU"] for product in matched_products)
        catalog_names = "; ".join(product["Name"] for product in matched_products)
        catalog_ids = "; ".join(product["ID"] for product in matched_products if product["ID"])
        mpns = "; ".join(product["MPN"] for product in matched_products if product["MPN"])
        source_hash = sha256(source_copy)
        output_name = f"{Path(item.get('Original filename', relative_source.name)).stem}-identified.pdf"
        print_path = OUT / "Platinum" / "Printable" / relative_source.parent / output_name
        write_platinum_page_header(
            print_path,
            source=source_copy,
            drawing=drawing,
            products=matched_products,
            status=crosswalk["Match status"],
        )
        output_pages = len(PdfReader(str(print_path), strict=False).pages)
        if output_pages != page_count:
            raise ValueError(f"Platinum printable page count differs from source: {print_path}")
        brand_pdfs["Platinum"].append(print_path)
        entries.append({
            "brand": "Platinum",
            "title": drawing,
            "model_or_size_scope": item.get("Category", ""),
            "document_type": "Schematic",
            "source_url": item.get("Source email", ""),
            "local_pdf_path": print_path.relative_to(OUT).as_posix(),
            "page_count": str(output_pages),
            "bytes": str(print_path.stat().st_size),
            "sha256": sha256(print_path),
            "source_format": "Supplier-original page with DTB catalog header in reserved margin",
            "notes": f"{review_note} Original supplier PDF remains byte-identical at {source_copy.relative_to(OUT).as_posix()}; printable version adds a non-overlapping header and scales the drawing to fit the reserved band.",
            "source_pdf_path": source_copy.relative_to(OUT).as_posix(),
            "source_page_count": str(page_count),
            "source_bytes": str(source_copy.stat().st_size),
            "source_sha256": source_hash,
            "catalog_product_id": catalog_ids,
            "catalog_product_sku": catalog_skus,
            "catalog_product_name": catalog_names,
            "manufacturer_mpn": mpns,
            "catalog_match_status": crosswalk["Match status"],
            "catalog_review_note": crosswalk.get("Review note", ""),
        })

    index_path = OUT / "print-library-index.csv"
    with index_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=INDEX_FIELDS)
        writer.writeheader()
        writer.writerows(entries)

    version_audit_path = OUT / "schematic-version-audit.csv"
    with version_audit_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=VERSION_AUDIT_FIELDS)
        writer.writeheader()
        writer.writerows(version_audit)

    # Remove only prior package PDFs that disappeared from the index. Canonical
    # Platinum source copies are kept separately from their identified print PDFs.
    current_paths = {entry["local_pdf_path"] for entry in entries}
    current_paths.update(entry.get("source_pdf_path", "") for entry in entries if entry.get("source_pdf_path"))
    for old in old_entries:
        for relative in (old.get("local_pdf_path", ""), old.get("source_pdf_path", "")):
            if not relative or relative in current_paths:
                continue
            stale = (OUT / Path(relative)).resolve()
            try:
                stale.relative_to(OUT.resolve())
            except ValueError as error:
                raise RuntimeError(f"Refusing to remove path outside print library: {stale}") from error
            if stale.is_file():
                stale.unlink()
    # A prior interrupted build may have produced files that were never
    # committed into the old index. Prune only generated PDF folders and keep
    # exactly the files referenced by the newly written index.
    for brand in ("Columbia", "TapeTech", "Platinum"):
        allowed = {
            (OUT / relative).resolve()
            for relative in current_paths
            if relative.startswith(brand + "/")
        }
        for generated_dir in (OUT / brand / "Printable", OUT / brand / "Source"):
            if not generated_dir.is_dir():
                continue
            generated_root = generated_dir.resolve()
            for artifact in generated_dir.rglob("*.pdf"):
                resolved = artifact.resolve()
                try:
                    resolved.relative_to(generated_root)
                except ValueError as error:
                    raise RuntimeError(f"Refusing to prune a generated artifact outside its folder: {resolved}") from error
                if resolved not in allowed:
                    artifact.unlink()
    old_platinum_images = (OUT / "Platinum" / "source_images").resolve()
    try:
        old_platinum_images.relative_to(OUT.resolve())
    except ValueError as error:
        raise RuntimeError(f"Refusing to remove paths outside print library: {old_platinum_images}") from error
    if old_platinum_images.is_dir():
        for old_image in old_platinum_images.glob("*.png"):
            old_image.unlink()
        if not any(old_platinum_images.iterdir()):
            old_platinum_images.rmdir()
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
        "This directory contains selected, nonredundant schematic diagrams and part legends only, organized by brand. Superseded and legacy versions remain in their official source archives and are documented in `schematic-version-audit.csv`; they are not in the print binders. Exact catalog matches are identified on-page; uncertain correlations are marked unresolved. Each brand folder keeps the individual printable PDFs; the three `*-Complete-Print-Binder.pdf` files combine them for one-step printing.",
        "",
        "## Library counts",
        "",
        "| Brand | Individual documents | PDF pages |",
        "| --- | ---: | ---: |",
    ]
    notes.extend(f"| {brand} | {count['documents']} | {count['pages']} |" for brand, count in summary.items())
    notes += [f"| **Total** | **{total_documents}** | **{total_pages}** |", "", "## Coverage notes", "",
        f"- **Columbia:** {sum(1 for item in col_manifest if item.get('resource_type', '').strip().lower() == 'schematic')} official schematic resource records were version-reviewed and consolidated to {summary['Columbia']['documents']} selected printable PDFs. Newer dated schematics replace older versions of the same named tool; distinct model/size and component sheets remain when they are not superseded. Classic/legacy versions listed in `schematic-version-audit.csv` remain preserved in the official source archive. Manuals and guides are omitted.",
        f"- **TapeTech:** {sum(1 for item in tt_manifest if item['official_product_status'] == 'CURRENT_LISTED_SAVED')} current-listed schematic resource records were version-reviewed and consolidated to {summary['TapeTech']['documents']} selected printable PDFs. 90T uses the official Rev D 2026 schematic; older 90T files are excluded from print but preserved in the source archive. The 48 manufacturer-marked discontinued/retired entries and unmatched 13TT entry remain excluded. Operation and maintenance guides are omitted.",
        "- The TapeTech CTPMP sheet is an 8-page print selection from official source pages 2-9: parts diagrams, part legends, and wiring diagrams. Its front matter and technical data page are omitted from the print binder; the complete source remains archived separately.",
        f"- **Platinum:** {len(platinum_manifest)} supplier-original, one-page diagrams copied byte-for-byte from `Platinum_Schematic_Diagrams/`. Each printable page has a compact, single-line header with the brand, official drawing title, and supported product name/SKU. Product IDs, MPNs, match details, and source hashes remain in the index; the official artwork is not covered and its source PDF is kept separately.",
        "- Platinum verification limits are recorded in `Platinum_Schematic_Diagrams/Missing and unverified.csv`. The included flat-box sheet is specifically the verified 10-inch second-generation drawing; other widths need separate size-specific confirmation. The source package contains no angle-head schematic. The 2.5- and 3.5-inch corner-flusher PDFs are not angle-head/corner-finisher PDFs. Do not map unverified generation, width, or parts fitment from a shared family drawing.",
        "- Read `Platinum_Schematic_Diagrams/Read first.txt` and the source package's `Missing and unverified.csv` before assigning a Platinum drawing or hotspot to a product.",
        "- Each printable page has one slim, aligned title line with the brand and official schematic title, plus supported product name/SKU details when useful. Separate MPN, WooCommerce ID, source/hash, and record fields are omitted from the page; the index and version audit retain detailed source traceability.",
        "- `print-library-index.csv` records the print PDF and untouched source PDF paths, source and print hashes, model/size scope, linked catalog product names/IDs/SKUs/MPNs where applicable, and match status. Columbia family links do not independently assert exact drawing revision or fitment.",
        "- `schematic-version-audit.csv` records every manufacturer schematic candidate, including excluded superseded/legacy and discontinued/retired resources, the selection rationale, and the retained replacement where applicable.",
        "- This is a source review package only; no WooCommerce, storefront schematic, or hotspot mappings were changed.",
        "",
        "## Official sources",
        "",
        "- Columbia: https://www.columbiatools.com/dealer-resources/schematics/",
        "- TapeTech schematics: https://tapetech.com/parts-and-schematics/",
        "- TapeTech operation guides: https://tapetech.com/operation-guides/",
        "- Platinum schematics: https://platinumdrywalltools.com/schematics/",
        "- Platinum supplier source package: `products/launch/media/schematics/Platinum_Schematic_Diagrams/` (original PDFs, source email references, manifest, and unresolved-scope audit).",
        "",
    ]
    (OUT / "README.md").write_text("\n".join(notes), encoding="utf-8")
    print(json.dumps({"library": str(OUT), "by_brand": summary, "total_documents": total_documents, "total_pages": total_pages, "index": str(index_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
