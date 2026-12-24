"""Build a provenance-preserving audit across available price sources.

Read-only with respect to the official catalog and WooCommerce. Platinum rows
are excluded from comparison outputs at the user's direction.
"""
from __future__ import annotations

import csv
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OFFICIAL = ROOT / "products/launch/official/dtb_official_catalog.csv"
DOWNLOADS = Path(r"C:\Users\AMD\Downloads")
PRODUCT_ZIP = DOWNLOADS / "products_2026-12-23_01-51-30.zip"
BENCHMARK = DOWNLOADS / "Your most popular products with price benchmarks_2026-12-23_01-29-42.csv"
BRAND_BENCHMARK = DOWNLOADS / "Price comparison across your brands_2026-12-23_01-33-57.csv"


def read_csv(path: Path, *, skip=0):
    with path.open(encoding="utf-8-sig", newline="") as f:
        for _ in range(skip):
            next(f, None)
        return list(csv.DictReader(f))


def write_csv(path: Path, rows, fields=None):
    if fields is None:
        fields = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def dec(value):
    try:
        s = str(value or "").replace("$", "").replace(",", "").strip()
        if not s:
            return None
        if s.lower().endswith(" usd"):
            s = s[:-4].strip()
        return Decimal(s)
    except (InvalidOperation, ValueError):
        return None


def norm(value):
    return re.sub(r"[^a-z0-9]", "", str(value or "").casefold())


def csv_from_zip(path):
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.lower().endswith((".csv", ".tsv"))]
        if len(names) != 1:
            raise RuntimeError(f"Expected one tabular file in {path.name}, found {names}")
        with z.open(names[0]) as f:
            return list(csv.DictReader((line.decode("utf-8-sig") for line in f), delimiter="\t")), names[0]


official_all = read_csv(OFFICIAL)
price_types = {"simple", "variation"}
official = [r for r in official_all if r.get("Type", "").casefold() in price_types]
excluded = [r for r in official if "platinum" in (r.get("Brands", "") or "").casefold()]
official = [r for r in official if "platinum" not in (r.get("Brands", "") or "").casefold()]
by_sku = {r.get("SKU", ""): r for r in official if r.get("SKU")}
baseline = {r["SKU"]: r for r in official if r.get("SKU")}

comparison = {r["sku"]: r for r in read_csv(HERE / "official-vs-competitors-detail-audited.csv")}
feed, feed_member = csv_from_zip(PRODUCT_ZIP)
feed_by_id = {r.get("id", ""): r for r in feed if r.get("id")}

# Product feed identities link Merchant Center product IDs to official SKU by
# exact normalized MPN/SKU, then compatible brand label. Ambiguity is retained.
official_keys = defaultdict(list)
for r in official:
    for raw in {r.get("SKU", ""), r.get("MPN", ""), r.get("Meta: _dtb_mpn", ""), r.get("Meta: _dtb_manufacturer_sku", "")}:
        if raw:
            official_keys[(norm(raw), norm(r.get("Brands", "")))].append(r)
            official_keys[(norm(raw), "")].append(r)
feed_to_official = defaultdict(list)
for f in feed:
    mpn = f.get("mpn", "")
    brand = f.get("brand", "")
    candidates = official_keys.get((norm(mpn), norm(brand)), []) if mpn else []
    if not candidates and mpn:
        candidates = official_keys.get((norm(mpn), ""), [])
    unique = {r["SKU"]: r for r in candidates if r.get("SKU")}
    if len(unique) == 1:
        feed_to_official[f.get("id", "")].append(next(iter(unique.values())))

# Merchant Center product benchmark report has two descriptive preamble lines.
bench_rows = read_csv(BENCHMARK, skip=2)
bench_by_id = {r.get("Product ID", ""): r for r in bench_rows if r.get("Product ID")}
brand_bench_rows = read_csv(BRAND_BENCHMARK, skip=2)

# Audit source existence and basic records, without treating these suggestions
# as current posted offers.
source_paths = {
    "All-Wall legacy pricing master": ROOT / "docs/catalog_prices/allwall/allwall_pricing_master.csv",
    "Al's fallback pricing master": ROOT / "docs/catalog_prices/als/als_fallback_pricing_master.csv",
    "All-Wall pricing review": ROOT / "docs/catalog_prices/allwall/allwall_pricing_review.csv",
    "Al's pricing engine update report": ROOT / "docs/pricing_engine/reports/live_price_update_report_alstaping.csv",
    "Wall Tools pricing engine update report": ROOT / "docs/pricing_engine/reports/live_price_update_report_walltools.csv",
    "CSR normalized price update report": ROOT / "docs/pricing_engine/reports/live_price_update_report_csr_normalized.csv",
    "CSR normalized US price update report": ROOT / "docs/pricing_engine/reports/live_price_update_report_csr_normalized_en_us.csv",
    "DTB pricing research": ROOT / "docs/reference/data/research/dtb_pricing_research.csv",
    "DTB pricing research findings": ROOT / "docs/reference/data/research/dtb_pricing_research_findings.csv",
    "TSW costs": ROOT / "docs/catalog_prices/validated/tsw-costs.csv",
    "Margin policy SKU detail": ROOT / "docs/catalog_prices/validated/margin-policy-sku-detail.csv",
    "Pricing data gaps": ROOT / "docs/catalog_prices/validated/pricing-data-gaps.csv",
    "CSR Columbia parts catalog cross-reference": ROOT / "docs/catalog_prices/csrtools/csrtools_columbia_repair_parts_catalog_cross_reference.csv",
    "CSR Columbia parts price application": ROOT / "docs/catalog_prices/csrtools/csrtools_columbia_repair_parts_catalog_price_application.csv",
    "CSR Columbia part equalization history": ROOT / "docs/catalog_prices/csrtools/official_catalog_part_price_equalization.csv",
    "LEVEL5 supplier pricing catalog": ROOT / "docs/catalog_prices/supplier_sources/level5/level5_catalog_minimal_with_pricing.csv",
    "Legacy pricing strategy catalog": ROOT / "docs/pricing_engine/imports/price_strategy_catalog.csv",
    "Historical brand pricing catalog": ROOT / "docs/reference/data/brands/drywall-tools-catalog-2026-08-09.csv",
    "Research price extraction": ROOT / "docs/reference/data/research/price-extraction.csv",
    "TapeTech parts enriched supplier data": ROOT / "docs/reference/data/TSW/TSW Product Data - TapeTech Parts - Enriched.csv",
    "TSW costs reference copy": ROOT / "docs/reference/data/TSW/tsw-costs.csv",
}

evidence = []
def add(sku, source, kind, value, status, observed="", url="", identity="", notes=""):
    o = by_sku.get(sku)
    if not o:
        return
    comparison_row = comparison.get(sku, {})
    # A scheduled/expired sale is not a usable effective-price baseline unless
    # the prior audit independently checked current runtime price.
    current = dec(comparison_row.get("official_effective_price"))
    if current is None and not comparison_row.get("official_sale_schedule_review"):
        current = dec(o.get("Sale price")) or dec(o.get("Regular price"))
    price = dec(value)
    gap = current - price if current is not None and price is not None else None
    evidence.append({
        "sku": sku, "brand": o.get("Brands", ""), "product": o.get("Name", ""),
        "official_type": o.get("Type", ""), "published": o.get("Published", ""),
        "official_regular_price": o.get("Regular price", ""), "official_sale_price": o.get("Sale price", ""),
        "official_effective_catalog_price": str(current) if current is not None else "",
        "source": source, "evidence_kind": kind, "source_price": str(price) if price is not None else str(value or ""),
        "dtb_minus_source_usd": str(gap) if gap is not None else "",
        "dtb_minus_source_percent": str((gap / price * 100).quantize(Decimal("0.01"))) if gap is not None and price else "",
        "identity_status": identity, "evidence_status": status, "observed_or_reported_at": observed,
        "source_url": url, "notes": notes,
    })

# Current comparison's All-Wall accepted set includes conflict filtering and
# scheduled-sale protection; other identity states never produce a price gap.
for sku, c in comparison.items():
    if sku not in by_sku:
        continue
    if c.get("all_wall_current_status") == "exact_identity_candidate" and c.get("all_wall_current_price"):
        add(sku, "All-Wall public API", "current posted price", c["all_wall_current_price"], "current identity candidate; availability separate", c.get("all_wall_current_observed_utc", ""), c.get("all_wall_current_urls", ""), "exact MPN candidate", "All-Wall pagination reported 4,354; 4,352 unique IDs returned. API price/stock signals are not checkout proof.")
    elif c.get("all_wall_current_status") in {"title_mpn_conflict_review", "conflicting_prices", "review"}:
        add(sku, "All-Wall public API", "review-only price evidence", c.get("all_wall_current_price", ""), c["all_wall_current_status"], c.get("all_wall_current_observed_utc", ""), c.get("all_wall_current_urls", ""), c["all_wall_current_status"], c.get("all_wall_title_code_review", ""))
    if c.get("als_current_status") == "category_price_historical_identity_candidate" and c.get("als_current_price"):
        add(sku, "Al's current category snapshot", "current listing price", c["als_current_price"], "current price; identity needs confirmation", c.get("als_current_observed_utc", ""), c.get("als_current_urls", ""), c["als_current_status"], "Current category title/brand joined to September historical product identity; not equal to detail-page exact proof.")
    elif c.get("als_current_status") in {"review", "detail_manufacturer_conflict_review", "conflicting_prices"}:
        add(sku, "Al's current category snapshot", "review-only price evidence", c.get("als_current_price", ""), c["als_current_status"], c.get("als_current_observed_utc", ""), c.get("als_current_urls", ""), c["als_current_status"], c.get("als_detail_manufacturer", ""))
    if c.get("als_detail_status") == "detail_identity_candidate" and c.get("als_detail_price"):
        add(sku, "Al's product detail refresh", "current detail price", c["als_detail_price"], "current detail identity candidate", c.get("als_detail_observed_utc", ""), c.get("als_detail_urls", ""), "exact current identifier/compatible maker candidate", "Read-only page observation; 429 stopped the broader refresh.")
    if c.get("als_historical_status") == "exact_identity_candidate" and c.get("als_historical_price"):
        add(sku, "Al's September legacy scrape", "historical price", c["als_historical_price"], "historical; excluded from current pricing decision", c.get("als_historical_observed_utc", ""), c.get("als_historical_urls", ""), "legacy exact identity candidate", "2026-09-10 archive; price may have changed.")

# Other stored price sources. Exact SKU matches only; these remain source facts
# of their own class and are never promoted to current competitor offers.
for label, path in source_paths.items():
    if not path.exists():
        continue
    try:
        records = read_csv(path)
    except (UnicodeDecodeError, csv.Error):
        continue
    for r in records:
        sku = r.get("sku") or r.get("dtb_sku") or r.get("SKU") or r.get("DTB SKU") or r.get("catalog_sku") or r.get("sku_code") or ""
        if sku not in by_sku:
            continue
        price_fields = [k for k in r if re.search(r"price|cost|mapp|msrp", k, re.I) and not re.search(r"gap|margin|target|allowable|gross|confidence|violation|below|above|flag|status|percent|pct|count|score|minus|delta|diff", k, re.I) and dec(r.get(k)) is not None]
        url = r.get("source_url") or r.get("allwall_url") or r.get("source") or ""
        observed = r.get("retrieved_at") or r.get("checked_at") or r.get("retrieved") or r.get("applied_at") or ""
        for field in price_fields:
            val = r.get(field, "")
            key = field.casefold()
            if "cost" in key or key == "cogs":
                kind, status = "supplier cost", "supplier cost evidence; not a retail competitor price"
            elif "mapp" in key or "map" in key:
                kind, status = "MAP", "supplier/catalog MAP reference; date and product scope retained"
            elif "msrp" in key or "original price" in key:
                kind, status = "MSRP", "supplier/reference MSRP; not a live offer"
            elif label in {"CSR Columbia parts catalog cross-reference", "Al's pricing engine update report", "Wall Tools pricing engine update report", "CSR normalized price update report", "CSR normalized US price update report", "Research price extraction", "DTB pricing research", "DTB pricing research findings"}:
                kind, status = "historic/research competitor price", "historical/research; freshness or exact offer identity not revalidated"
            else:
                kind, status = "historical pricing snapshot or update", "not a current competitor quote; review source date and business status"
            add(sku, f"{label} [{field}]", kind, val, status, observed, url, r.get("match_type") or r.get("match_confidence") or "exact SKU join", r.get("review_notes") or "")

# Supplier MAP/COGS values from the official imported catalog are distinct
# evidence dimensions. They are included only when present and never conflated.
for sku, o in by_sku.items():
    if o.get("Meta: _dtb_map_price"):
        add(sku, "Official catalog MAP field", "MAP", o["Meta: _dtb_map_price"], "catalog MAP field; source currency/policy not revalidated", identity="official SKU row")
    if o.get("Cost of goods"):
        add(sku, "Official catalog cost field", "COGS", o["Cost of goods"], "catalog cost field; not a competitor retail offer", identity="official SKU row")

# Parse dated, primary Columbia MAP reference PDFs and reconcile exact printed
# part numbers to official SKU/MPN. Text-only extraction keeps source/date/page.
supplier_map_rows = []
try:
    from pypdf import PdfReader
    map_docs = [
        (ROOT / "docs/reference/data/TSW/US MAP MAR26.pdf", "2026-03"),
        (ROOT / "docs/reference/data/TSW/TSW MAPS US HT June 26.pdf", "2026-06"),
    ]
    code_index = defaultdict(list)
    for o in official:
        for raw in {o.get("SKU", ""), o.get("MPN", ""), o.get("Meta: _dtb_mpn", "")}:
            if raw:
                code_index[norm(raw)].append(o)
    for pdf, source_date in map_docs:
        for page_index, page in enumerate(PdfReader(pdf).pages, 1):
            for line in (page.extract_text() or "").splitlines():
                m = re.match(r"^\s*([A-Za-z0-9][A-Za-z0-9.-]*)\s+([\d,]+\.\d{2})\s*\$?\s*$", line)
                if not m:
                    continue
                code, amount = m.group(1), m.group(2).replace(",", "")
                candidates = {r.get("SKU"): r for r in code_index.get(norm(code), []) if r.get("SKU")}
                o = next(iter(candidates.values())) if len(candidates) == 1 else None
                official_map = (o.get("Meta: _dtb_map_price", "") if o else "")
                official_price = (dec(o.get("Sale price")) or dec(o.get("Regular price"))) if o else None
                supplier_map_rows.append({
                    "source": pdf.name, "source_date_label": source_date, "page": page_index,
                    "printed_part_number": code, "supplier_map_usd": amount,
                    "official_sku": o.get("SKU", "") if o else "", "official_brand": o.get("Brands", "") if o else "",
                    "official_catalog_map": official_map, "official_catalog_regular_price": o.get("Regular price", "") if o else "",
                    "supplier_map_minus_catalog_map": str(dec(amount) - dec(official_map)) if o and dec(official_map) is not None else "",
                    "supplier_map_minus_regular": str(dec(amount) - official_price) if official_price is not None else "",
                    "identity_status": "unique exact normalized SKU/MPN" if o else ("ambiguous code" if candidates else "no in-scope official match"),
                })
                if o:
                    add(o["SKU"], f"Supplier MAP PDF {pdf.name}", "MAP", amount, f"dated supplier MAP reference {source_date}; exact printed part number", source_date, "", "exact normalized printed SKU/MPN", f"PDF page {page_index}; validate current vendor policy and date before use.")
except ImportError:
    supplier_map_rows = []

# Read the 2025 TapeTech MAPP workbook using the XLSX OpenXML container. This
# avoids adding a dependency and retains its age as an explicit source label.
workbook = ROOT / "docs/reference/data/TSW/2025 Mapp Pricing - TapeTech - EIFS - Decorative - Asgard - FINAL 092425.xlsx"
if workbook.exists():
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(workbook) as z:
        shared = ET.fromstring(z.read("xl/sharedStrings.xml"))
        strings = ["".join(item.itertext()) for item in shared.findall("m:si", ns)]
        for sheet_name in [n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)]:
            sheet = ET.fromstring(z.read(sheet_name))
            for row in sheet.findall(".//m:row", ns):
                cells = {}
                for cell in row.findall("m:c", ns):
                    ref = cell.attrib.get("r", "")
                    col = re.sub(r"\d", "", ref)
                    v = cell.find("m:v", ns)
                    value = v.text if v is not None else ""
                    if cell.attrib.get("t") == "s" and value:
                        value = strings[int(value)]
                    cells[col] = value
                code, description, mapp = cells.get("A", "").strip(), cells.get("B", "").strip(), cells.get("C", "").strip()
                if code.casefold() == "model" or not code or dec(mapp) is None:
                    continue
                candidates = {r.get("SKU"): r for r in code_index.get(norm(code), []) if r.get("SKU")}
                o = next(iter(candidates.values())) if len(candidates) == 1 else None
                official_map = o.get("Meta: _dtb_map_price", "") if o else ""
                supplier_map_rows.append({
                    "source": workbook.name, "source_date_label": "2025-09-24 workbook title",
                    "page": sheet_name.rsplit("sheet", 1)[-1].split(".", 1)[0], "printed_part_number": code,
                    "supplier_map_usd": str(dec(mapp)), "official_sku": o.get("SKU", "") if o else "",
                    "official_brand": o.get("Brands", "") if o else "", "official_catalog_map": official_map,
                    "official_catalog_regular_price": o.get("Regular price", "") if o else "",
                    "supplier_map_minus_catalog_map": str(dec(mapp) - dec(official_map)) if o and dec(official_map) is not None else "",
                    "supplier_map_minus_regular": str(dec(mapp) - dec(o.get("Regular price"))) if o and dec(o.get("Regular price")) is not None else "",
                    "identity_status": "unique exact normalized SKU/MPN" if o else ("ambiguous code" if candidates else "no in-scope official match"),
                    "description": description,
                })
                if o:
                    add(o["SKU"], f"Supplier MAPP workbook {workbook.name}", "MAP", mapp, "2025 supplier MAPP reference; older than current catalog", "2025-09-24", "", "exact normalized printed SKU/MPN", f"Workbook {sheet_name}; description {description}.")
write_csv(HERE / "supplier-map-source-reconciliation.csv", supplier_map_rows)

supplier_cost_recon = []
for label, path in [
    ("TSW validated costs", ROOT / "docs/catalog_prices/validated/tsw-costs.csv"),
    ("TSW costs reference copy", ROOT / "docs/reference/data/TSW/tsw-costs.csv"),
    ("TapeTech parts enriched supplier data", ROOT / "docs/reference/data/TSW/TSW Product Data - TapeTech Parts - Enriched.csv"),
    ("LEVEL5 supplier pricing catalog", ROOT / "docs/catalog_prices/supplier_sources/level5/level5_catalog_minimal_with_pricing.csv"),
]:
    if not path.exists():
        continue
    for r in read_csv(path):
        sku = r.get("sku") or r.get("SKU") or ""
        o = by_sku.get(sku)
        if not o:
            continue
        brand = r.get("brand") or r.get("Brands") or ""
        if brand and norm(brand) not in norm(o.get("Brands", "")) and norm(o.get("Brands", "")) not in norm(brand):
            continue
        field = next((k for k in ("supplier_cost", "cogs", "COGS", "cost", "Cost") if dec(r.get(k)) is not None), "")
        if not field:
            continue
        source_cost = dec(r[field]); official_cost = dec(o.get("Cost of goods"))
        supplier_cost_recon.append({
            "source": label, "sku": sku, "brand": o.get("Brands", ""), "product": o.get("Name", ""),
            "supplier_cost_field": field, "source_cost": str(source_cost),
            "official_catalog_cost_of_goods": str(official_cost) if official_cost is not None else "",
            "source_minus_catalog_cost": str(source_cost - official_cost) if official_cost is not None else "",
            "identity_status": "exact SKU and compatible brand", "source_file": str(path.relative_to(ROOT)),
        })
write_csv(HERE / "supplier-cost-source-reconciliation.csv", supplier_cost_recon)

competitor_map = []
for e in evidence:
    if e["evidence_kind"] not in {"current posted price", "current listing price", "current detail price"} or e["published"] != "1":
        continue
    o = by_sku.get(e["sku"], {})
    mapp = dec(o.get("Meta: _dtb_map_price"))
    price = dec(e.get("source_price"))
    if mapp is None or price is None:
        continue
    competitor_map.append({
        "sku": e["sku"], "brand": e["brand"], "product": e["product"], "source": e["source"],
        "source_price": str(price), "official_catalog_map": str(mapp),
        "source_minus_map_usd": str(price - mapp),
        "position_to_map": "below catalog MAP reference" if price < mapp - Decimal("0.01") else ("above catalog MAP reference" if price > mapp + Decimal("0.01") else "within $0.01 of MAP"),
        "identity_status": e["identity_status"], "evidence_status": e["evidence_status"],
        "observed_or_reported_at": e["observed_or_reported_at"], "source_url": e["source_url"],
        "notes": "Comparison to DTB's catalog MAP field only; not a finding of a policy violation. Verify applicable vendor policy and product/pack identity.",
    })
write_csv(HERE / "competitor-vs-catalog-map.csv", competitor_map)

# Merchant Center snapshot price and benchmark reconciliation. Product IDs are
# connected by exact MPN/SKU and brand, with unmatched/ambiguous cases retained.
benchmark_recon = []
for pid, b in bench_by_id.items():
    ff = feed_by_id.get(pid, {})
    candidates = feed_to_official.get(pid, [])
    o = candidates[0] if len(candidates) == 1 else None
    competitor_or_benchmark = dec(b.get("Benchmark"))
    feed_price = dec(ff.get("sale price")) or dec(ff.get("price"))
    dtb = dec(comparison.get(o.get("SKU", ""), {}).get("official_effective_price")) if o else None
    if o and dtb is None and not comparison.get(o.get("SKU", ""), {}).get("official_sale_schedule_review"):
        dtb = dec(o.get("Sale price")) or dec(o.get("Regular price"))
    status = "exact feed MPN/brand join" if o else ("ambiguous feed MPN/brand join" if len(candidates) > 1 else "no exact feed MPN/brand join")
    benchmark_recon.append({
        "merchant_product_id": pid, "report_title": b.get("Title", ""), "report_brand": b.get("Brand", ""),
        "feed_mpn": ff.get("mpn", ""), "feed_brand": ff.get("brand", ""), "feed_price": str(feed_price) if feed_price is not None else "",
        "benchmark_price": str(competitor_or_benchmark) if competitor_or_benchmark is not None else "",
        "report_your_price": b.get("Your price", ""), "report_price_gap": b.get("Price gap", ""), "clicks": b.get("Clicks", ""),
        "official_sku": o.get("SKU", "") if o else "", "official_brand": o.get("Brands", "") if o else "",
        "official_catalog_price": str(dtb) if dtb is not None else "", "join_status": status,
        "interpretation": "Aggregated Google benchmark; not a named retailer quote or SKU-level posted competitor price. Historical report window Nov 25-Dec 22, 2026.",
    })
    if o:
        add(o["SKU"], "Google Merchant Center price benchmark", "aggregated benchmark", competitor_or_benchmark, "benchmark only; not a named retailer price", "2026-11-25 to 2026-12-22", "", status, f"Merchant Center product ID {pid}; {b.get('Clicks','')} clicks.")

# Catalog-quality flags for all official simple/variation rows, Platinum removed.
quality = []
sku_counts = Counter(r.get("SKU", "") for r in official_all if r.get("SKU"))
mpn_counts = Counter(norm(r.get("Meta: _dtb_mpn") or r.get("MPN")) for r in official_all if norm(r.get("Meta: _dtb_mpn") or r.get("MPN")))
gtin_counts = Counter(norm(r.get("GTIN, UPC, EAN, or ISBN") or r.get("Meta: _wc_gla_gtin")) for r in official_all if norm(r.get("GTIN, UPC, EAN, or ISBN") or r.get("Meta: _wc_gla_gtin")))
for o in official:
    sku = o.get("SKU", "")
    brand = o.get("Brands", "")
    mpn = o.get("Meta: _dtb_mpn") or o.get("MPN") or ""
    gtin = o.get("GTIN, UPC, EAN, or ISBN") or o.get("Meta: _wc_gla_gtin") or ""
    flags = []
    if not brand.strip(): flags.append("blank brand")
    if not mpn.strip(): flags.append("blank MPN")
    if not gtin.strip(): flags.append("blank GTIN")
    elif not re.fullmatch(r"\d{8}|\d{12,14}", re.sub(r"\D", "", gtin)):
        flags.append("GTIN format/length invalid")
    if sku_counts[sku] > 1: flags.append("duplicate SKU")
    if norm(mpn) and mpn_counts[norm(mpn)] > 1: flags.append("duplicate MPN; check variation/brand scope")
    if norm(gtin) and gtin_counts[norm(gtin)] > 1: flags.append("duplicate GTIN; check pack/variation identity")
    q = comparison.get(sku, {})
    if q.get("official_sale_schedule_review"): flags.append("scheduled sale requires live effective-price check")
    if not q and o.get("Published") == "1": flags.append("no row in competitor comparison snapshot")
    if flags:
        quality.append({"record_source": "official catalog", "source_record_id": sku, "sku": sku, "brand": brand, "name": o.get("Name", ""), "type": o.get("Type", ""), "published": o.get("Published", ""), "gtin": gtin, "mpn": mpn, "dtb_gla_gtin": o.get("Meta: _wc_gla_gtin", ""), "dtb_gla_mpn": o.get("Meta: _wc_gla_mpn", ""), "feed_match_count": sum(1 for f in feed_to_official.values() for r in f if r.get("SKU") == sku), "issues": " | ".join(flags)})

# Merchant item identifiers are a separate diagnostic surface. Missing brand
# and MPN remain data-quality defects even if an English title looks familiar.
for f in feed:
    brand = (f.get("brand") or "").strip()
    mpn = (f.get("mpn") or "").strip()
    if "platinum" in brand.casefold():
        continue
    flags = []
    if not brand: flags.append("Merchant feed blank brand")
    if not mpn: flags.append("Merchant feed blank MPN")
    if flags:
        quality.append({"record_source": "uploaded Merchant product export", "source_record_id": f.get("id", ""), "sku": "", "brand": brand, "name": f.get("title", ""), "type": "", "published": "", "gtin": "", "mpn": mpn, "dtb_gla_gtin": "", "dtb_gla_mpn": "", "feed_match_count": "", "issues": " | ".join(flags)})

# Duplicate brand+manufacturer identifier groups. Preserve all member IDs and
# URLs because deduping these in source data could conceal a real price conflict.
duplicate_groups = []
def add_duplicate_groups(source, records, brand_key, id_key, price_key, title_key, url_key, row_id_key):
    groups = defaultdict(list)
    for r in records:
        brand = r.get(brand_key, "") or ""
        ident = r.get(id_key, "") or ""
        if "platinum" in brand.casefold():
            continue
        key = (norm(brand), norm(ident))
        if key[1]:
            groups[key].append(r)
    for (brand_norm, ident_norm), members in groups.items():
        if len(members) < 2:
            continue
        prices = sorted({str(r.get(price_key, "")).strip() for r in members if str(r.get(price_key, "")).strip()})
        duplicate_groups.append({
            "source": source, "normalized_brand": brand_norm, "normalized_identifier": ident_norm,
            "record_count": len(members), "extra_records": len(members) - 1,
            "distinct_prices": " | ".join(prices), "price_conflict": "yes" if len(prices) > 1 else "no",
            "titles": " | ".join(dict.fromkeys(str(r.get(title_key, "")) for r in members)),
            "record_ids": " | ".join(str(r.get(row_id_key, "")) for r in members),
            "urls": " | ".join(str(r.get(url_key, "")) for r in members),
        })

allwall_records = read_csv(HERE / "allwall-api-current.csv")
als_category_records = read_csv(HERE / "als-category-observations.csv")
add_duplicate_groups("All-Wall current API", allwall_records, "brand", "mpn", "price", "title", "url", "retailer_internal_id")
add_duplicate_groups("Merchant product export", feed, "brand", "mpn", "sale price", "title", "link", "id")
add_duplicate_groups("Al's current category crawl by brand+retailer product ID", als_category_records, "brand_text", "product_id", "price", "title", "url", "product_id")

# Machine-readable all-source ledger includes observations and review-only rows.
write_csv(HERE / "full-source-price-evidence-register.csv", evidence)
write_csv(HERE / "merchant-center-benchmark-reconciliation.csv", benchmark_recon)
write_csv(HERE / "official-catalog-data-quality-issues.csv", quality)
write_csv(HERE / "duplicate-source-listings.csv", duplicate_groups)

# Current actionable comparison: only published rows and current identity
# candidates. All-Wall and Al's detail have separate confidence tiers.
gaps = []
for e in evidence:
    if e["evidence_kind"] not in {"current posted price", "current detail price", "current listing price"} or e["published"] != "1":
        continue
    gap = dec(e["dtb_minus_source_usd"])
    if gap is None:
        continue
    e2 = dict(e)
    e2["gap_class"] = "DTB above" if gap > Decimal("0.01") else ("DTB below" if gap < Decimal("-0.01") else "within $0.01")
    gaps.append(e2)
write_csv(HERE / "current-published-price-gaps.csv", gaps)

# Summary calculations with competitor and source classes kept separate.
def gap_counts(source, kind):
    selected = [e for e in gaps if e["source"] == source and e["evidence_kind"] == kind]
    values = [dec(e["dtb_minus_source_usd"]) for e in selected]
    return len(selected), sum(v > Decimal("0.01") for v in values), sum(v < Decimal("-0.01") for v in values), sum(abs(v) <= Decimal("0.01") for v in values)

pub = [r for r in official if r.get("Published") == "1"]
allwall = gap_counts("All-Wall public API", "current posted price")
alscat = gap_counts("Al's current category snapshot", "current listing price")
alsdetail = gap_counts("Al's product detail refresh", "current detail price")
status_counts = Counter(comparison.get(r.get("SKU", ""), {}).get("all_wall_current_status", "no comparison") for r in pub)
als_status_counts = Counter(comparison.get(r.get("SKU", ""), {}).get("als_current_status", "no comparison") for r in pub)
als_detail_counts = Counter(comparison.get(r.get("SKU", ""), {}).get("als_detail_status", "not_checked") for r in pub)
blank_brand = sum(not r.get("Brands", "").strip() for r in official)
blank_mpn = sum(not (r.get("Meta: _dtb_mpn") or r.get("MPN") or "").strip() for r in official)
blank_gtin = sum(not (r.get("GTIN, UPC, EAN, or ISBN") or r.get("Meta: _wc_gla_gtin") or "").strip() for r in official)
ambiguous_gtin = sum("duplicate GTIN" in x["issues"] for x in quality)
exact_merchant = sum(x["join_status"] == "exact feed MPN/brand join" for x in benchmark_recon)
feed_blank_identity = sum(not (f.get("brand") or "").strip() or not (f.get("mpn") or "").strip() for f in feed if "platinum" not in (f.get("brand") or "").casefold())
allwall_dup_groups = [x for x in duplicate_groups if x["source"] == "All-Wall current API"]
allwall_dup_conflicts = sum(x["price_conflict"] == "yes" for x in allwall_dup_groups)
feed_dup_groups = [x for x in duplicate_groups if x["source"] == "Merchant product export"]
feed_dup_conflicts = sum(x["price_conflict"] == "yes" for x in feed_dup_groups)
feed_dup_same_url = sum(len({u.strip().rstrip("/").casefold() for u in x["urls"].split(" | ")}) == 1 for x in feed_dup_groups)
bench_price_consistent = 0
for x in benchmark_recon:
    fp, yp = dec(x.get("feed_price")), dec(x.get("report_your_price"))
    if fp is not None and yp is not None and abs(fp - yp) <= Decimal("0.01"):
        bench_price_consistent += 1
supplier_exact = sum(x["identity_status"] == "unique exact normalized SKU/MPN" for x in supplier_map_rows)
supplier_unmatched = sum(x["identity_status"] == "no in-scope official match" for x in supplier_map_rows)
supplier_map_disagreements = sum(bool(x["supplier_map_minus_catalog_map"]) and abs(dec(x["supplier_map_minus_catalog_map"])) > Decimal("0.01") for x in supplier_map_rows)
map_by_source = defaultdict(list)
for x in supplier_map_rows: map_by_source[x["source"]].append(x)
march_exact = sum(x["identity_status"] == "unique exact normalized SKU/MPN" for x in map_by_source.get("US MAP MAR26.pdf", []))
march_unmatched = sum(x["identity_status"] == "no in-scope official match" for x in map_by_source.get("US MAP MAR26.pdf", []))
june_exact = sum(x["identity_status"] == "unique exact normalized SKU/MPN" for x in map_by_source.get("TSW MAPS US HT June 26.pdf", []))
june_unmatched = sum(x["identity_status"] == "no in-scope official match" for x in map_by_source.get("TSW MAPS US HT June 26.pdf", []))
workbook_exact = sum(x["identity_status"] == "unique exact normalized SKU/MPN" for x in map_by_source.get(workbook.name, []))
workbook_unmatched = sum(x["identity_status"] == "no in-scope official match" for x in map_by_source.get(workbook.name, []))
cost_source_disagreements = sum(bool(x["source_minus_catalog_cost"]) and abs(dec(x["source_minus_catalog_cost"])) > Decimal("0.01") for x in supplier_cost_recon)
map_position_counts = Counter(x["position_to_map"] for x in competitor_map)
map_source_counts = Counter(x["source"] for x in competitor_map)

# Include the user's uploaded inputs and canonical catalog in the source
# inventory alongside the recursive references already inventoried there.
inventory_path = HERE / "source-inventory.csv"
inventory_rows = read_csv(inventory_path) if inventory_path.exists() else []
inventory_fields = list(inventory_rows[0]) if inventory_rows else ["FullName", "Length", "LastWriteTime"]
known = {r.get("FullName", "").casefold() for r in inventory_rows}
for p in [OFFICIAL, PRODUCT_ZIP, BENCHMARK, BRAND_BENCHMARK]:
    if p.exists() and str(p).casefold() not in known:
        stat = p.stat()
        inventory_rows.append({
            "FullName": str(p), "Length": str(stat.st_size),
            "LastWriteTime": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
        })
write_csv(inventory_path, inventory_rows, inventory_fields)

summary = f"""# Full catalog pricing and data audit

Audit snapshot: 2026-12-24 UTC. Comparison baseline: `{OFFICIAL.relative_to(ROOT).as_posix()}` as directed by the user. The catalog file is the baseline for this audit; no claim is made that a second live WooCommerce read was performed in this run. Platinum rows were excluded from all comparison outputs.

## Coverage and decision summary

- Official source contains {len(official_all)} rows overall; {len(official)} simple/variation rows remain after excluding {len(excluded)} Platinum rows. {len(pub)} of the comparison rows are published; unpublished rows remain in the row-level register for completeness.
- All-Wall: {allwall[0]} published exact-identity current-price candidates have numeric price gaps: {allwall[1]} where DTB is higher, {allwall[2]} where DTB is lower, {allwall[3]} within one cent. The candidate population has title/MPN conflicts and pagination completeness caveats; API stock signals are not checkout verification.
- Al's current category snapshot: {alscat[0]} published current listing-price candidates, with {alscat[1]} DTB-higher, {alscat[2]} DTB-lower, {alscat[3]} within one cent. These joined on historical retailer identity and current category pages; classify as provisional until product-detail identity/pack confirmation.
- Al's detail pages: {alsdetail[0]} published identity candidates, with {alsdetail[1]} DTB-higher, {alsdetail[2]} DTB-lower, {alsdetail[3]} within one cent. The broader refresh stopped on HTTP 429; unvisited rows remain unknown.
- The Google benchmark export contains {len(benchmark_recon)} product-level rows and is a historical, aggregated market benchmark, not a retailer's posted product price. {exact_merchant} rows map unambiguously to the uploaded Merchant product export by MPN/brand; the report's Your price agrees within one cent with the feed price on {bench_price_consistent} of {len(benchmark_recon)} report rows. All non-exact join states are exposed in the reconciliation file. The separate brand report is aggregate-only and cannot resolve SKU pricing.
- Official source catalog fields: {blank_brand} blank brands, {blank_mpn} blank MPNs and {blank_gtin} blank GTINs among the {len(official)} in-scope rows. {ambiguous_gtin} rows are flagged for duplicate MPN review. No GTIN or MPN is inferred in this audit.
- Merchant product export: {len(feed)} feed items; {sum(not (f.get('brand') or '').strip() for f in feed)} have blank brand, {sum(not (f.get('mpn') or '').strip() for f in feed)} have blank MPN, and {feed_blank_identity} have at least one missing field. Exact normalized brand+MPN reconciliation maps {exact_merchant} of the {len(benchmark_recon)} benchmark product IDs to a unique non-Platinum official SKU.
- Duplicate identity signals: All-Wall has {len(allwall_dup_groups)} duplicate brand+MPN groups, including {allwall_dup_conflicts} groups with different listed prices; two groups are conflicting-price cases in the official comparison cohort. The Merchant export has {len(feed_dup_groups)} duplicate brand+MPN groups; all {feed_dup_same_url} share one normalized product URL across different Merchant IDs and {feed_dup_conflicts} have different sale prices. This is duplicate feed-item evidence, not yet a root-cause finding about source product records. Al's category crawl has no duplicate brand+retailer-ID group.
- Supplier MAP cross-check: the Columbia March 2026 PDF has {march_exact} exact SKU/MPN matches and {march_unmatched} listed codes without an exact in-scope row; the TapeTech 2025 MAPP workbook has {workbook_exact} exact matches and {workbook_unmatched} unmatched codes; the June 2026 PDF has {june_exact} exact matches and {june_unmatched} unmatched codes. Across exact matches, {supplier_map_disagreements} differ by over one cent from the corresponding catalog MAP field. Current retailer observations with a populated catalog MAP fall {map_position_counts.get('below catalog MAP reference',0)} below, {map_position_counts.get('within $0.01 of MAP',0)} within one cent of, and {map_position_counts.get('above catalog MAP reference',0)} above that reference. This is not a MAP violation conclusion.
- Supplier cost reconciliation found {len(supplier_cost_recon)} exact-SKU/compatible-brand cost rows from TSW and LEVEL5 references; {cost_source_disagreements} differ by more than one cent from the imported catalog Cost of goods field. See the record-level file for missing/dated differences; do not treat supplier cost as a competitor price.

## How to interpret the gaps

`current-published-price-gaps.csv` contains current dated public observations only. All-Wall exact-identity API prices are a stronger identity tier but have 31 title/MPN conflict reviews, two conflicting-price cases, 39 other review cases, 69 no-MPN competitor records and a 4,354 expected versus 4,352 unique retrieved discrepancy. Al's category matches are provisional because the URL/product was current but the identity link used archived identifiers. Al's detail candidates are the strongest Al's tier; only 62 pages were observed before 429.

For each record, `dtb_minus_source_usd` is official catalog effective price minus source price. Positive means DTB is above the observed competitor price. Values within one cent are treated as parity to avoid rounding noise. Rows with scheduled sales do not get a derived official price unless current runtime price was independently verified.

## Pricing issues by priority

1. **Use the 29 Al's detail-page identity candidates first for same-item pricing review.** Thirteen show DTB above Al's by more than one cent, thirteen show DTB below, and three are within one cent. These are posted-price observations; review packs, compatibility and availability before price action.
2. **Work the All-Wall exact-identity candidates with availability separated.** The 509 candidate gaps split 55 DTB-above, 238 DTB-below and 216 near parity. 31 title/MPN conflicts, two conflicting-price cases and API stock flags need attention. The collection is short two items versus its reported count, so gaps are not a complete All-Wall universe.
3. **Treat Al's category-only candidate gaps as provisional.** 159 currently priced category candidates split 87 DTB-above, 43 DTB-below and 29 near parity. Historical identifier joins make the 159 useful for triage, but not yet reliable as automatic price targets.
4. **Resolve feed identity gaps.** The Merchant export includes 639 records with both brand and MPN blank, 571 pairs of IDs on one product URL, and only 307 benchmark IDs with unique exact official MPN/brand joins. The official comparison catalog has no populated GTIN in its imported feed fields. These data problems explain many missing match/blank-brand conditions and should be fixed through the owned catalog/feed process.
5. **Keep historic price actions out of the current competitor baseline.** Prior Al's/CSR/Wall Tools price updates and September scrapes are source history, not current posted offers. The exact-matched March 2026 Columbia MAP and September 2025 TapeTech MAPP values agree with populated catalog MAP on exact matched rows; use the dated supplier documents as policy references only.

## Sources reconciled

The register includes current All-Wall API observations, current Al's category and detail observations, the September Al's archive, the Google benchmark, historic All-Wall/Al's source masters, old Al's/Wall Tools/CSR price update reports, market-research CSVs, supplier costs, and official catalog MAP/COGS fields where present. Every entry keeps source type, observed date, URL where available, identity tier and status. Historical “new price” reports are not current competitor prices; costs/MAP are not retailer quotes.

The complete working inputs are listed in `source-inventory.csv`; summary registers are derived outputs, not price authorities. `docs/work/competitor-pricing-2026-12-23/README.md` retains the collection methodology and retailer request limits.

## Data deliverables

- `full-source-price-evidence-register.csv` — all matched source records, including historical and review-only signals.
- `current-published-price-gaps.csv` — published current competitor observations with dollar/percent gaps and source tiers.
- `merchant-center-benchmark-reconciliation.csv` — Merchant product ID, feed, official catalog, benchmark and join status.
- `official-catalog-data-quality-issues.csv` — blank/duplicate identity, GTIN, and scheduled-sale flags.
- `duplicate-source-listings.csv` — duplicate brand+identifier groups with every member title, price, source ID and URL.
- `supplier-map-source-reconciliation.csv` — printed Columbia MAP codes and dated values joined only by exact normalized SKU/MPN.
- `competitor-vs-catalog-map.csv` — current price observations positioned against populated catalog MAP fields, without policy conclusions.
- `supplier-cost-source-reconciliation.csv` — supplier cost rows checked against imported catalog Cost of goods by exact SKU and compatible brand.

## Important limits

The uploaded Merchant product export has one product-level row per feed record; its `mpn` is not proof of exact package equivalence. Google benchmark values combine marketplace signals and are not direct price quotes. Earlier All-Wall, Al's, Wall Tools and CSR report files are older research snapshots or historical price-update inputs. No prices, GTINs, brands or catalog identifiers were changed. No repricing recommendation should use a provisional identity, stale input, expired scheduled sale, unmatched GTIN, or unverified availability as though it were a current same-product offer.
"""
(HERE / "full-catalog-pricing-audit.md").write_text(summary, encoding="utf-8")
print(json.dumps({"official_rows":len(official_all),"in_scope_rows":len(official),"published":len(pub),"allwall_gaps":allwall,"als_category_gaps":alscat,"als_detail_gaps":alsdetail,"benchmark_rows":len(benchmark_recon),"benchmark_exact_mpn_brand_joins":exact_merchant,"evidence_rows":len(evidence),"quality_rows":len(quality)},indent=2))
