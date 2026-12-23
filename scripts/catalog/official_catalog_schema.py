#!/usr/bin/env python3
"""Canonical catalog column contract, validation, and safe file operations."""

from __future__ import annotations

import csv
import html
import json
import os
import re
import shutil
import tempfile
from collections import Counter
from pathlib import Path

from catalog_taxonomy_policy import CATEGORY_FIELD, DISPLAY_FIELD, split_category_paths


EXPECTED_COLUMNS = (
    'Type',
    'SKU',
    'GTIN, UPC, EAN, or ISBN',
    'Name',
    'Published',
    'Is featured?',
    'Visibility in catalog',
    'Short description',
    'Description',
    'Date sale price starts',
    'Date sale price ends',
    'Tax status',
    'Tax class',
    'In stock?',
    'Stock',
    'Low stock amount',
    'Backorders allowed?',
    'Sold individually?',
    'Weight (lbs)',
    'Length (in)',
    'Width (in)',
    'Height (in)',
    'Allow customer reviews?',
    'Purchase note',
    'Sale price',
    'Regular price',
    'Categories',
    'Tags',
    'Shipping class',
    'Images',
    'Download limit',
    'Download expiry days',
    'Parent',
    'Grouped products',
    'Cross-sells',
    'External URL',
    'Button text',
    'Position',
    'Commodity code (HS code)',
    'Country of origin',
    'Customs description',
    'Cost of goods',
    'Brands',
    'Meta: schema_brand',
    'Meta: schema_mpn',
    'Meta: _dtb_manufacturer_sku',
    'Meta: _dtb_mpn',
    'Meta: schema_condition',
    'Meta: _dtb_brand_key',
    'Meta: _dtb_brand_label',
    'Meta: _dtb_product_kind',
    'Meta: _dtb_commerce_mode',
    'Meta: _dtb_category_key',
    'Meta: _dtb_display_category_key',
    'Meta: _dtb_is_parts',
    'Meta: _dtb_parent_product_sku',
    'Meta: _dtb_variation_axis',
    'Meta: _dtb_variation_value',
    'Meta: _dtb_variation_label',
    'Meta: _dtb_default_variation_sku',
    'Meta: _dtb_variation_sort',
    'Meta: _dtb_inherit_parent_image',
    'Meta: _dtb_schematic_brand',
    'Meta: _dtb_schematic_group',
    'Meta: _dtb_schematic_position',
    'Meta: _dtb_replacement_part_for',
    'Meta: _dtb_compatible_tool_skus',
    'Meta: _dtb_brand',
    'Meta: _dtb_specs_json',
    'Meta: _dtb_features_json',
    'Meta: _dtb_content_schema_version',
    'Meta: _includes_0_name',
    'Meta: _includes_0_sku',
    'Meta: _includes_1_name',
    'Meta: _includes_1_sku',
    'Meta: _includes_2_name',
    'Meta: _includes_2_sku',
    'Meta: _includes_3_name',
    'Meta: _includes_3_sku',
    'Meta: _includes_4_name',
    'Meta: _includes_4_sku',
    'Meta: _includes_5_name',
    'Meta: _includes_5_sku',
    'Meta: _includes_6_name',
    'Meta: _includes_6_sku',
    'Meta: _includes_7_name',
    'Meta: _includes_7_sku',
    'Meta: _includes_8_name',
    'Meta: _includes_8_sku',
    'Meta: _includes_9_name',
    'Meta: _includes_9_sku',
    'Meta: _includes_10_name',
    'Meta: _includes_10_sku',
    'Meta: _includes_11_name',
    'Meta: _includes_11_sku',
    'Meta: _includes_12_name',
    'Meta: _includes_12_sku',
    'Meta: _includes_13_name',
    'Meta: _includes_13_sku',
    'Meta: _includes_14_name',
    'Meta: _includes_14_sku',
    'Meta: _includes_15_name',
    'Meta: _includes_15_sku',
    'Meta: _includes_16_name',
    'Meta: _includes_16_sku',
    'Meta: _includes_17_name',
    'Meta: _includes_17_sku',
    'Meta: _includes_18_name',
    'Meta: _includes_18_sku',
    'Meta: _includes_19_name',
    'Meta: _includes_19_sku',
    'Meta: _dtb_schematic_id',
    'Meta: _dtb_schematic_category',
    'Meta: _dtb_schematic_page',
    'Meta: _dtb_schematic_variant',
    'Meta: _dtb_schematic_url',
    'Meta: _dtb_seo_title',
    'Meta: _dtb_seo_description',
    'Meta: _dtb_seo_focus_kw',
    'Meta: _dtb_seo_canonical',
    'Meta: _dtb_seo_noindex',
    'Meta: product_family',
    'Meta: series',
    'Meta: model',
    'Meta: _dtb_map_price',
    'Meta: _brikpanel_cogs',
    'Meta: _yoast_wpseo_title',
    'Meta: _yoast_wpseo_metadesc',
    'Meta: _yoast_wpseo_focuskw',
    'Meta: _yoast_wpseo_canonical',
    'Meta: _yoast_wpseo_meta-robots-noindex',
    'Meta: rank_math_title',
    'Meta: rank_math_description',
    'Meta: rank_math_focus_keyword',
    'Meta: rank_math_canonical_url',
    'Meta: _seopress_titles_title',
    'Meta: _seopress_titles_desc',
    'Meta: _seopress_analysis_target_kw',
    'Meta: _seopress_robots_canonical',
    'Meta: _seopress_robots_index',
    'Meta: surerank_settings_post_no_index',
    'Meta: _wds_title',
    'Meta: _wds_metadesc',
    'Meta: _wds_canonical',
    'Meta: _wds_focus-keywords',
    'Meta: _veeqo_sellable_id',
    'Meta: _veeqo_mapped_sku',
    'Meta: _veeqo_product_id',
    'Meta: _wc_gla_sync_status',
    'Meta: _wc_gla_visibility',
    'Meta: _wc_gla_synced_at',
    'Meta: _wc_gla_mc_status',
    'Attribute 1 name',
    'Attribute 1 value(s)',
    'Attribute 1 visible',
    'Attribute 1 global',
    'Attribute 1 default',
    'Meta: _wc_gla_gtin',
    'Meta: _wc_gla_mpn',
    'Meta: _wc_gla_brand',
    'Meta: _wc_gla_condition',
    'Meta: _wc_gla_gender',
    'Meta: _wc_gla_size',
    'Meta: _wc_gla_sizeSystem',
    'Meta: _wc_gla_sizeType',
    'Meta: _wc_gla_color',
    'Meta: _wc_gla_material',
    'Meta: _wc_gla_pattern',
    'Meta: _wc_gla_ageGroup',
    'Meta: _wc_gla_multipack',
    'Meta: _wc_gla_isBundle',
    'Meta: _wc_gla_availabilityDate',
    'Meta: _wc_gla_adult',
)

# WooCommerce exports the canonical fields above alongside these current
# integration/plugin columns. They are accepted as known export fields, while
# unknown columns remain blocking so an importer/exporter change is reviewed.
# Header order is intentionally not constrained: WooCommerce CSV import maps by
# header name, and plugin exports may insert or move columns between releases.
ALLOWED_EXPORT_COLUMNS = {
    'MPN',
    'Upsells',
    'Meta: _wc_agent_readiness_failed',
    'Meta: _last_change_time',
    'Meta: _wc_facebook_sync_enabled_v2',
    'Meta: fb_visibility',
    'Meta: fb_size',
    'Meta: _wc_agent_readiness_written_at',
}

ALLOWED_TYPES = {"simple", "variable", "variation"}
ALLOWED_SCHEMA_CONDITIONS = {"NewCondition"}
EXCLUDED_PDP_SPEC_LABELS = {
    "manufacturer sku",
    "official product name",
    "display category",
    "display category key",
}


def normalize_spec_label(value: object) -> str:
    decoded = html.unescape(re.sub(r"<[^>]*>", " ", str(value or "")))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", decoded.lower()).split())


class CatalogValidationError(RuntimeError):
    """The canonical catalog contract was violated."""


def validate_catalog_header(fields: tuple[str, ...] | list[str]) -> list[str]:
    """Validate name-based required and recognized export columns."""
    errors: list[str] = []
    if len(fields) != len(set(fields)):
        errors.append("header contains duplicate columns")
    missing_columns = [column for column in EXPECTED_COLUMNS if column not in fields]
    if missing_columns:
        errors.append("missing required columns: " + ", ".join(missing_columns))
    unexpected_columns = [
        column for column in fields
        if column not in EXPECTED_COLUMNS and column not in ALLOWED_EXPORT_COLUMNS
    ]
    if unexpected_columns:
        errors.append("unrecognized export columns: " + ", ".join(unexpected_columns))
    return errors


def normalize_catalog_row(row: dict[str | None, str | None]) -> dict[str, str]:
    """Treat omitted trailing CSV cells as blank values, not missing identity."""
    return {key: value or "" for key, value in row.items() if key is not None}


def validate_taxonomy_rows(rows: list[dict[str, str]]) -> dict[str, int]:
    """Validate assigned runtime paths and inheritance without reclassifying products."""
    registry_path = Path(__file__).resolve().parents[2] / "drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Resources/catalog-taxonomy.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    taxa = {item["key"]: item for item in registry["taxa"]}

    def registry_path_for(key: str) -> tuple[str, ...]:
        labels: list[str] = []
        seen: set[str] = set()
        while key is not None:
            if key in seen or key not in taxa:
                raise CatalogValidationError(f"invalid taxonomy registry ancestry: {key}")
            seen.add(key)
            taxon = taxa[key]
            labels.append(taxon["label"])
            key = taxon.get("parent_key")
        return tuple(reversed(labels))

    valid_paths = {registry_path_for(key) for key in taxa}
    errors: list[str] = []
    by_sku = {(row.get("SKU") or "").strip(): row for row in rows}
    for row in rows:
        sku = (row.get("SKU") or "").strip()
        is_variation = (row.get("Type") or "").strip().casefold() == "variation"
        parent_sku = (row.get("Parent") or row.get("Meta: _dtb_parent_product_sku") or "").strip()
        parent = by_sku.get(parent_sku) if is_variation else None
        paths = [tuple(path) for path in split_category_paths(row.get("Categories"))]
        if not paths and not is_variation:
            errors.append(f"{sku}: Categories is empty")
        for path in paths:
            if path not in valid_paths:
                errors.append(f"{sku}: unknown category path {' > '.join(path)!r}")
        if len(paths) != len(set(paths)):
            errors.append(f"{sku}: duplicate category path")
        if is_variation:
            if not parent:
                errors.append(f"{sku}: missing parent {parent_sku!r}")
            else:
                for field in ("Categories", CATEGORY_FIELD, DISPLAY_FIELD):
                    actual = (row.get(field) or "").strip()
                    expected = (parent.get(field) or "").strip()
                    # WooCommerce product categories belong to the variable
                    # parent, and native CSV export leaves child category
                    # cells empty. Accept that shape but reject explicit drift.
                    if field == "Categories" and not actual:
                        continue
                    if actual != expected:
                        errors.append(f"{sku}: {field} expected {expected!r}, found {actual!r}")
    if errors:
        preview = "\n - ".join(errors[:50])
        remainder = f"\n - ... {len(errors) - 50} additional error(s)" if len(errors) > 50 else ""
        raise CatalogValidationError(
            f"catalog taxonomy has {len(errors)} validation error(s):\n - {preview}{remainder}"
        )
    return {
        "rows": len(rows),
        "owners": sum(1 for row in rows if (row.get("Type") or "").strip().casefold() != "variation"),
        "variations": sum(1 for row in rows if (row.get("Type") or "").strip().casefold() == "variation"),
    }


def validate_catalog_taxonomy(catalog_path: Path) -> dict[str, int]:
    with catalog_path.open("r", encoding="utf-8-sig", newline="") as handle:
        return validate_taxonomy_rows(list(csv.DictReader(handle)))


def create_catalog_backup(catalog_path: Path, backup_path: Path | None = None) -> Path:
    """Create an atomic rollback snapshot without partially written backup files.

    The default sibling ``.bak`` keeps standalone maintenance commands backward
    compatible. Orchestrators should pass a run-scoped ``backup_path`` so one
    baseline snapshot is retained for the entire workflow.
    """
    destination = backup_path or catalog_path.with_name(catalog_path.name + ".bak")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_backup = destination.with_name(destination.name + ".tmp")
    try:
        shutil.copy2(catalog_path, temporary_backup)
        os.replace(temporary_backup, destination)
    except OSError as exc:
        temporary_backup.unlink(missing_ok=True)
        raise CatalogValidationError(f"Cannot create rollback snapshot {destination}: {exc}") from exc
    return destination


def write_catalog_atomic(
    catalog_path: Path,
    fieldnames: list[str] | tuple[str, ...],
    rows: list[dict[str, str]],
) -> None:
    """Atomically replace a canonical CSV while preserving encoding and CRLF rows."""
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{catalog_path.name}.", suffix=".tmp", dir=catalog_path.parent
    )
    os.close(fd)
    temporary_path = Path(temporary_name)
    try:
        with temporary_path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=fieldnames,
                extrasaction="raise",
                lineterminator="\r\n",
            )
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temporary_path, catalog_path)
    except (OSError, csv.Error) as exc:
        raise CatalogValidationError(f"Cannot atomically write {catalog_path}: {exc}") from exc
    finally:
        temporary_path.unlink(missing_ok=True)


def _load_gap_audit(path: Path) -> dict[tuple[str, int], str]:
    # The gap file is an optional reviewed exception list. A fresh checkout with
    # no exception file means strict mode: no include-name-without-SKU gaps are
    # approved. This keeps validation clone-friendly without weakening policy.
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CatalogValidationError(f"Cannot load include-gap audit {path}: {exc}") from exc
    if payload.get("schema_version") != 1 or not isinstance(payload.get("entries"), list):
        raise CatalogValidationError(f"{path}: expected schema_version 1 and an entries array")
    result: dict[tuple[str, int], str] = {}
    for entry in payload["entries"]:
        try:
            key = (str(entry["product_sku"]).strip(), int(entry["slot"]))
            name = str(entry["include_name"]).strip()
            reason = str(entry["reason"]).strip()
        except (KeyError, TypeError, ValueError) as exc:
            raise CatalogValidationError(f"{path}: malformed include-gap entry") from exc
        if not key[0] or key[1] not in range(20) or not name or not reason or key in result:
            raise CatalogValidationError(f"{path}: invalid or duplicate include-gap entry {key}")
        result[key] = name
    return result


def validate_catalog(catalog_path: Path, gap_audit_path: Path) -> dict[str, object]:
    """Validate the complete catalog and return deterministic summary counts."""
    try:
        with catalog_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            fields = tuple(reader.fieldnames or ())
            raw_rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        raise CatalogValidationError(f"Cannot parse {catalog_path}: {exc}") from exc

    errors = validate_catalog_header(fields)
    if any(None in row for row in raw_rows):
        errors.append("one or more rows contain more values than the header")
    rows = [normalize_catalog_row(row) for row in raw_rows]

    sku_counts = Counter((row.get("SKU") or "").strip() for row in rows)
    if sku_counts.get(""):
        errors.append(f"{sku_counts['']} row(s) have a blank SKU")
    duplicates = sorted(sku for sku, count in sku_counts.items() if sku and count > 1)
    if duplicates:
        errors.append("duplicate SKUs: " + ", ".join(duplicates))
    by_sku = {(row.get("SKU") or "").strip(): row for row in rows}

    approved_gaps = _load_gap_audit(gap_audit_path)
    observed_gaps: dict[tuple[str, int], str] = {}
    for line, row in enumerate(rows, start=2):
        sku = (row.get("SKU") or "").strip()
        kind = (row.get("Type") or "").strip()
        if kind not in ALLOWED_TYPES:
            errors.append(f"{sku or f'line {line}'}: unsupported Type {kind!r}")

        stock_status = (row.get("In stock?") or "").strip()
        stock_quantity = (row.get("Stock") or "").strip()
        backorders = (row.get("Backorders allowed?") or "").strip()
        if stock_status not in {"0", "1"}:
            errors.append(f"{sku}: In stock? must be 0 or 1, found {stock_status!r}")
        if backorders not in {"0", "1", "notify"}:
            errors.append(f"{sku}: invalid Backorders allowed? value {backorders!r}")
        if kind in {"simple", "variation"}:
            if not stock_quantity.isdigit():
                errors.append(f"{sku}: sellable product requires a non-negative integer Stock quantity")
            elif stock_status != ("1" if int(stock_quantity) > 0 else "0"):
                errors.append(f"{sku}: In stock? does not match its Stock quantity")
        elif kind == "variable" and stock_quantity:
            errors.append(f"{sku}: variable parent stock must be managed by its variations")

        brand = (row.get("Brands") or "").strip()
        brand_values = {
            "Brands": brand,
            "schema_brand": (row.get("Meta: schema_brand") or "").strip(),
            "_dtb_brand": (row.get("Meta: _dtb_brand") or "").strip(),
            "_dtb_brand_label": (row.get("Meta: _dtb_brand_label") or "").strip(),
        }
        if not brand or len(set(brand_values.values())) != 1:
            errors.append(f"{sku}: brand fields disagree: {brand_values}")

        condition = (row.get("Meta: schema_condition") or "").strip()
        if condition not in ALLOWED_SCHEMA_CONDITIONS:
            errors.append(f"{sku}: invalid schema_condition {condition!r}")

        schema_mpn = (row.get("Meta: schema_mpn") or "").strip()
        dtb_mpn = (row.get("Meta: _dtb_mpn") or "").strip()
        gla_mpn = (row.get("Meta: _wc_gla_mpn") or "").strip()
        if schema_mpn != dtb_mpn:
            errors.append(f"{sku}: schema and DTB MPN fields disagree")
        if kind == "variable":
            parent_identifier_fields = (
                "Meta: schema_mpn", "Meta: _dtb_mpn",
                "Meta: _dtb_manufacturer_sku", "Meta: _wc_gla_mpn",
            )
            populated = [field for field in parent_identifier_fields if (row.get(field) or "").strip()]
            if populated:
                errors.append(f"{sku}: variable parent custom SKU must not be exported as an MPN: {populated}")
        elif kind in {"simple", "variation"}:
            if schema_mpn != sku or dtb_mpn != sku or gla_mpn != sku:
                errors.append(f"{sku}: schema, DTB, and Google MPN fields must equal the sellable SKU")

        gla_brand = (row.get("Meta: _wc_gla_brand") or "").strip()
        if kind in {"simple", "variable"}:
            if gla_brand != brand:
                errors.append(f"{sku}: Google brand must match the WooCommerce Brands value")
        elif gla_brand:
            errors.append(f"{sku}: Google brand is inherited from the variable parent, not set on variation")

        gla_condition = (row.get("Meta: _wc_gla_condition") or "").strip()
        if kind in {"simple", "variation"}:
            if gla_condition != "new":
                errors.append(f"{sku}: Google condition must be new for a sellable product")
        elif gla_condition:
            errors.append(f"{sku}: Google condition is not supported on a variable parent")

        gla_bundle = (row.get("Meta: _wc_gla_isBundle") or "").strip()
        is_toolset = (row.get("Meta: _dtb_product_kind") or "").strip() == "toolset"
        if kind in {"simple", "variation"}:
            expected_bundle = "yes" if is_toolset else "no"
            if gla_bundle != expected_bundle:
                errors.append(f"{sku}: Google Is Bundle must be {expected_bundle!r} for this product line")
        elif gla_bundle:
            errors.append(f"{sku}: Google Is Bundle is not supported on a variable parent")

        gla_gtin = (row.get("Meta: _wc_gla_gtin") or "").strip()
        gtin = (row.get("GTIN, UPC, EAN, or ISBN") or "").strip()
        expected_gtin = gtin if kind in {"simple", "variation"} else ""
        if gla_gtin != expected_gtin:
            errors.append(f"{sku}: Google GTIN must match the verified WooCommerce GTIN")

        attr_name = (row.get("Attribute 1 name") or "").strip().casefold()
        attr_value = (row.get("Attribute 1 value(s)") or "").strip()
        gla_size = (row.get("Meta: _wc_gla_size") or "").strip()
        expected_size = attr_value if kind in {"simple", "variation"} and attr_name == "size" else ""
        if gla_size != expected_size:
            errors.append(f"{sku}: Google size must use only the exact existing Size product attribute")

        raw_features = (row.get("Meta: _dtb_features_json") or "").strip()
        content_version = (row.get("Meta: _dtb_content_schema_version") or "").strip()
        if raw_features or content_version:
            if content_version != "2" or not raw_features:
                errors.append(f"{sku}: structured Features requires schema version 2 and JSON payload")
            else:
                try:
                    features_doc = json.loads(raw_features)
                    if (not isinstance(features_doc, dict)
                            or list(features_doc) != ["schema_version", "features"]
                            or features_doc["schema_version"] != 1
                            or not isinstance(features_doc["features"], list)
                            or len(features_doc["features"]) > 50):
                        raise ValueError("unexpected feature document shape")
                    for feature in features_doc["features"]:
                        if (not isinstance(feature, dict)
                                or list(feature) != ["label", "description"]
                                or not all(isinstance(feature.get(k), str)
                                           and feature[k].strip()
                                           and len(feature[k]) <= limit
                                           for k, limit in (("label", 160), ("description", 2000)))):
                            raise ValueError("invalid feature entry")
                except (ValueError, TypeError, KeyError) as exc:
                    errors.append(f"{sku}: invalid structured Features: {exc}")

        raw_specs = (row.get("Meta: _dtb_specs_json") or "").strip()
        try:
            specs = json.loads(raw_specs)
            if not isinstance(specs, list):
                raise ValueError("must be a JSON array")
            gla_material = (row.get("Meta: _wc_gla_material") or "").strip()
            material_values = list(dict.fromkeys(
                spec["value"].strip()
                for spec in specs
                if isinstance(spec, dict)
                and normalize_spec_label(spec.get("label", "")) == "material"
                and isinstance(spec.get("value"), str)
                and spec["value"].strip()
            ))
            expected_material = "; ".join(material_values) if kind in {"simple", "variation"} else ""
            if gla_material != expected_material:
                errors.append(f"{sku}: Google material must match explicit structured Material specifications")
            for spec_index, spec in enumerate(specs):
                if not isinstance(spec, dict):
                    errors.append(f"{sku}: specification {spec_index} must be an object")
                    continue
                label = spec.get("label")
                if not isinstance(label, str) or not label.strip() or len(label) > 160:
                    errors.append(f"{sku}: specification {spec_index} has an invalid label")
                    continue
                if normalize_spec_label(label) in EXCLUDED_PDP_SPEC_LABELS:
                    errors.append(f"{sku}: prohibited PDP specification label {label!r}")

                if set(spec) == {"label", "value"}:
                    if not isinstance(spec["value"], str) or not spec["value"].strip() or len(spec["value"]) > 2000:
                        errors.append(f"{sku}: specification {spec_index} has an invalid value")
                elif set(spec) == {"label", "items"}:
                    items = spec["items"]
                    if not isinstance(items, list) or not items or len(items) > 50:
                        errors.append(f"{sku}: specification {spec_index} has invalid items")
                        continue
                    for item_index, item in enumerate(items):
                        if (not isinstance(item, dict) or set(item) not in ({"name"}, {"name", "sku"})
                                or not isinstance(item.get("name"), str) or not item["name"].strip()
                                or len(item["name"]) > 160
                                or ("sku" in item and (not isinstance(item["sku"], str) or len(item["sku"]) > 100))):
                            errors.append(f"{sku}: specification {spec_index} item {item_index} is invalid")
                else:
                    errors.append(f"{sku}: specification {spec_index} must use label/value or label/items shape")
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"{sku}: invalid _dtb_specs_json: {exc}")

        parent = (row.get("Parent") or "").strip()
        dtb_parent = (row.get("Meta: _dtb_parent_product_sku") or "").strip()
        if kind == "variation":
            required = {
                "Parent": parent,
                "_dtb_parent_product_sku": dtb_parent,
                "_dtb_variation_axis": (row.get("Meta: _dtb_variation_axis") or "").strip(),
                "_dtb_variation_value": (row.get("Meta: _dtb_variation_value") or "").strip(),
                "_dtb_variation_sort": (row.get("Meta: _dtb_variation_sort") or "").strip(),
            }
            missing = [name for name, field_value in required.items() if not field_value]
            if missing:
                errors.append(f"{sku}: variation missing required fields: {', '.join(missing)}")
            if parent != dtb_parent:
                errors.append(f"{sku}: Parent and _dtb_parent_product_sku disagree")
            if parent and (by_sku.get(parent) or {}).get("Type") != "variable":
                errors.append(f"{sku}: variation parent {parent!r} is not a variable product")
            elif parent:
                parent_row = by_sku[parent]
                parent_axis = (parent_row.get("Attribute 1 name") or "").strip()
                variation_axis = (row.get("Attribute 1 name") or "").strip()
                variation_value = (row.get("Attribute 1 value(s)") or "").strip()
                parent_values = [
                    option.strip()
                    for option in (parent_row.get("Attribute 1 value(s)") or "").split(",")
                    if option.strip()
                ]
                if variation_axis != parent_axis:
                    errors.append(
                        f"{sku}: variation attribute {variation_axis!r} does not match parent {parent_axis!r}"
                    )
                if variation_value not in parent_values:
                    errors.append(
                        f"{sku}: variation value {variation_value!r} is not an exact parent option"
                    )
        elif parent or dtb_parent:
            errors.append(f"{sku}: non-variation contains a parent SKU")

        default_variation = (row.get("Meta: _dtb_default_variation_sku") or "").strip()
        if kind == "variable":
            if not default_variation:
                errors.append(f"{sku}: variable product lacks _dtb_default_variation_sku")
            elif (by_sku.get(default_variation) or {}).get("Parent") != sku:
                errors.append(f"{sku}: default variation {default_variation!r} is not its child")
        elif default_variation:
            errors.append(f"{sku}: _dtb_default_variation_sku only applies to variable products")

        for slot in range(20):
            name = (row.get(f"Meta: _includes_{slot}_name") or "").strip()
            component_sku = (row.get(f"Meta: _includes_{slot}_sku") or "").strip()
            if component_sku and not name:
                errors.append(f"{sku}: include slot {slot} has a SKU without a name")
            if is_toolset and component_sku and component_sku not in by_sku:
                errors.append(f"{sku}: included component SKU {component_sku!r} does not resolve in the catalog")
            if name and not component_sku:
                observed_gaps[(sku, slot)] = name

        if is_toolset:
            included_skus = [
                (row.get(f"Meta: _includes_{slot}_sku") or "").strip()
                for slot in range(20)
            ]
            if not any(included_skus):
                errors.append(f"{sku}: toolset is missing included component SKU mappings")

    for key, name in sorted(observed_gaps.items()):
        if approved_gaps.get(key) != name:
            errors.append(f"{key[0]}: unreviewed include-name gap at slot {key[1]}: {name!r}")
    for key, name in sorted(approved_gaps.items()):
        if observed_gaps.get(key) != name:
            errors.append(f"include-gap audit is stale for {key[0]} slot {key[1]}")

    if errors:
        preview = "\n - ".join(errors[:50])
        remainder = f"\n - ... {len(errors) - 50} additional error(s)" if len(errors) > 50 else ""
        raise CatalogValidationError(f"{catalog_path}: {len(errors)} validation error(s):\n - {preview}{remainder}")
    return {
        "columns": len(fields),
        "rows": len(rows),
        "include_name_without_sku_reviewed": len(observed_gaps),
    }
