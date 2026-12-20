#!/usr/bin/env python3
"""Archive every schematic and displayed part row from LEVEL5 Parts & Components.

The live store is BigCommerce. Prefer its public storefront data embedded in the
server-rendered source and use category/sitemap pages only to discover coverage.
No API credentials or private endpoints are required.

Install: python -m pip install cloudscraper beautifulsoup4
Run:     python scripts/schematics/scrape_level5_schematics.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote

try:
    import cloudscraper
    from bs4 import BeautifulSoup, Tag
except ImportError as exc:
    raise SystemExit("Install dependencies: python -m pip install cloudscraper beautifulsoup4") from exc

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "schematics" / "Level5"
BASE = "https://www.level5tools.com"
INDEX = BASE + "/parts-components/#"
FETCH_URL = INDEX.split("#", 1)[0]
HOST = "www.level5tools.com"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
FIELDS = ["source_page", "tool_schematic", "compatible_skus", "schematic_number", "part_number", "description", "price", "pdf_url", "pdf_file", "row_source"]

def txt(node: object) -> str:
    return re.sub(r"\s+", " ", node.get_text(" ", strip=True) if isinstance(node, Tag) else str(node or "")).strip()

def safe(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._-")
    return value[:140] or "unnamed"

def get(scraper: object, url: str, timeout: int = 45):
    response = scraper.get(url, timeout=timeout)  # type: ignore[attr-defined]
    response.raise_for_status()
    return response

def discover_pages(scraper: object) -> tuple[list[str], dict[str, object]]:
    """Keep the parts landing page authoritative; record sitemap-derived discovery."""
    pages = {FETCH_URL}
    evidence: dict[str, object] = {"sitemap_urls_tried": [], "sitemap_pages": 0}
    for sitemap in (BASE + "/sitemap.php", BASE + "/xmlsitemap.php", BASE + "/sitemap.xml"):
        try:
            response = get(scraper, sitemap)
            evidence["sitemap_urls_tried"].append({"url": sitemap, "status": response.status_code})
            soup = BeautifulSoup(response.content, "html.parser")
            links = [urljoin(sitemap, a.get("href", "")) for a in soup.select("a[href]")]
            links += re.findall(r"https?://[^\s<>\"']+", response.text)
            found = {u.split("#", 1)[0] for u in links if urlparse(u).hostname == HOST and urlparse(u).path.rstrip("/") == "/parts-components"}
            pages.update(found)
            evidence["sitemap_pages"] = len(found)
            break
        except Exception as exc:
            evidence["sitemap_urls_tried"].append({"url": sitemap, "error": str(exc)[:300]})
    return sorted(pages), evidence

def records_from_page(url: str, html: bytes) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    soup = BeautifulSoup(html, "html.parser")
    rows: list[dict[str, str]] = []
    pdfs: list[dict[str, str]] = []
    root = soup.select_one("#parts--page") or soup
    for family in root.select("[data-parts-dropdown]"):
        family_key = str(family.get("data-parts-dropdown", ""))
        for section in family.select("section.sch--cont[schematic-sec]"):
            title = txt(section.select_one("h4"))
            pdf_link = next((a for a in section.select("a[href]") if urlparse(urljoin(url, a.get("href", ""))).path.lower().endswith(".pdf")), None)
            if not title or not pdf_link:
                continue
            pdf_url = urljoin(url, pdf_link.get("href", ""))
            compat = re.sub(r"^Compatible with SKU\(s\):?\s*", "", txt(section.select_one(".div-block-201 p")), flags=re.I)
            pdfs.append({"tool_schematic": title, "compatible_skus": compat, "family_key": family_key, "pdf_url": pdf_url})
            grid = section.select_one(".layout-grid")
            if not grid:
                continue
            nums = [txt(x) for x in grid.select(".index-wrapper .index-round")]
            skus = [txt(x) for x in grid.select(".sch-item-sku")]
            descs = [txt(x) for x in grid.select(".sch-item-name-wrapper .item--name")]
            price_cells = [x for x in grid.select(".grid-item") if not x.select_one("*") and (txt(x).startswith("$") or txt(x) == "Not Available")]
            prices = [txt(x) for x in price_cells]
            for i in range(max(len(nums), len(skus), len(descs), len(prices))):
                rows.append({"source_page": FETCH_URL, "tool_schematic": title, "compatible_skus": compat,
                    "schematic_number": nums[i] if i < len(nums) else "", "part_number": skus[i] if i < len(skus) else "",
                    "description": descs[i] if i < len(descs) else "", "price": prices[i] if i < len(prices) else "",
                    "pdf_url": pdf_url, "pdf_file": "", "row_source": "parts-page-grid:" + family_key})
    if pdfs:
        unique = {}
        for item in pdfs: unique.setdefault((item["tool_schematic"], item["pdf_url"]), item)
        return rows, list(unique.values())
    # BigCommerce product cards / structured records, filtered to products actually
    # rendered in the Parts & Components page. Nearby section headings name tools.
    cards = soup.select(".productView, .product, [data-product-id]")
    for card in cards:
        title_node = card.select_one("[data-product-title], .card-title, .productView-title, h2, h3")
        title = txt(title_node)
        if not title:
            continue
        blob = str(card)
        for a in BeautifulSoup(blob, "html.parser").select('a[href]'):
            href = urljoin(url, a.get("href", ""))
            if urlparse(href).hostname == HOST and urlparse(href).path.lower().endswith(".pdf"):
                pdfs.append({"tool_schematic": title, "pdf_url": href})
    # Each schematic is an h4 section. Its extent runs until the next schematic
    # h4 (the product-family headings above are h3), so every visible part stays
    # attached to the correct tool even when BigCommerce wraps cards unusually.
    headings = [h for h in soup.find_all("h4") if re.search(r"schematic", str(h.parent).lower()) or re.search(r"\[#?\d+\]", txt(h))]
    # Avoid unrelated h4s: only headings with a schematic PDF before the next h4.
    all_h4 = soup.find_all("h4")
    for heading in all_h4:
        title = txt(heading)
        if not title or title.casefold() in {"parts & components"}: continue
        section_nodes: list[Tag] = []
        for node in heading.next_elements:
            if isinstance(node, Tag) and node.name == "h4": break
            if isinstance(node, Tag) and node.name in ("a", "tr", "li", "div"): section_nodes.append(node)
        section_html = " ".join(str(n) for n in section_nodes)
        pdf_links = []
        for a in heading.find_all_next("a", href=True):
            # Stop at next schematic heading.
            previous_h4 = a.find_previous("h4")
            if previous_h4 is not heading: break
            href = urljoin(url, a["href"])
            if urlparse(href).path.lower().endswith(".pdf") and "schematic" in txt(a).casefold(): pdf_links.append(href)
        if not pdf_links: continue
        href = pdf_links[0]
        compat_match = re.search(r"Compatible with SKU(?:\(s\))?\s*:?[\s\S]{0,160}?([0-9][0-9, /-]+)", section_html, re.I)
        compat = txt(compat_match.group(1)) if compat_match else ""
        pdfs.append({"tool_schematic": title, "compatible_skus": compat, "pdf_url": href})
        # Semantic table rows first; fallback parses visible text in repeated
        # product cards by part-number links and neighboring description/price.
        section_root = heading.parent
        for tr in section_root.find_all_next("tr"):
            if tr.find_previous("h4") is not heading: break
            cells = [txt(x) for x in tr.find_all(["td", "th"], recursive=False)]
            if len(cells) >= 3:
                vals = cells + [""] * (4-len(cells))
                rows.append({"source_page":url,"tool_schematic":title,"compatible_skus":compat,"schematic_number":vals[0],"part_number":vals[1],"description":vals[2],"price":vals[3],"pdf_url":href,"pdf_file":"","row_source":"rendered_table"})
    return rows, pdfs

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--delay", type=float, default=0.4, help="polite delay between requests")
    ap.add_argument("--no-download", action="store_true", help="inventory only; do not save PDFs")
    args = ap.parse_args()
    if args.delay < 0: ap.error("--delay must be nonnegative")
    OUT.mkdir(parents=True, exist_ok=True)
    pdf_dir = OUT / "pdfs"
    if not args.no_download: pdf_dir.mkdir(parents=True, exist_ok=True)
    scraper = cloudscraper.create_scraper(browser={"browser": "chrome", "platform": "windows", "desktop": True})
    scraper.headers.update({"User-Agent": UA})
    pages, evidence = discover_pages(scraper)
    rows: list[dict[str, str]] = []; pdfs: list[dict[str, str]] = []; failures = []
    for i, url in enumerate(pages, 1):
        try:
            response = get(scraper, url)
            page_rows, page_pdfs = records_from_page(url, response.content)
            rows.extend(page_rows); pdfs.extend(page_pdfs)
            print(f"Page {i}/{len(pages)}: {url} | {len(page_rows)} rows, {len(page_pdfs)} PDFs")
        except Exception as exc:
            failures.append({"url": url, "error": str(exc)[:500]})
        if i < len(pages): time.sleep(args.delay)
    unique = {}
    for p in pdfs: unique.setdefault(p["pdf_url"], p)
    for i, p in enumerate(unique.values(), 1):
        name = safe(p.get("tool_schematic", "schematic")) + "__" + safe(Path(unquote(urlparse(p["pdf_url"]).path)).name)
        p["pdf_file"] = name
        if not args.no_download:
            try:
                resp = get(scraper, p["pdf_url"])
                body = resp.content
                if not body.startswith(b"%PDF-"): raise RuntimeError("response is not a PDF")
                dest = pdf_dir / name
                temp = dest.with_suffix(dest.suffix + ".part"); temp.write_bytes(body); temp.replace(dest)
                p.update({"bytes": str(len(body)), "sha256": hashlib.sha256(body).hexdigest(), "status": "downloaded"})
            except Exception as exc: p.update({"status": "failed", "error": str(exc)[:400]})
        else: p["status"] = "not_downloaded"
        for row in rows:
            if row["pdf_url"] == p["pdf_url"]: row["pdf_file"] = name
        print(f"PDF {i}/{len(unique)}: {p['status']} {name}")
        if i < len(unique): time.sleep(args.delay)
    for filename, data, fields in (("parts.csv", rows, FIELDS), ("schematics.csv", list(unique.values()), ["tool_schematic", "compatible_skus", "pdf_url", "pdf_file", "status", "bytes", "sha256", "error"])):
        with (OUT / filename).open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(data)
    summary = {"captured_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "index_url": INDEX,
        "pages_attempted": pages, "page_count": len(pages), "schematic_pdf_links": len(pdfs), "unique_pdfs": len(unique),
        "part_rows": len(rows), "pdfs_downloaded": sum(p.get("status") == "downloaded" for p in unique.values()),
        "failures": failures, "discovery": evidence, "coverage_note": "Review failures and sitemap count before treating the export as complete."}
    (OUT / "capture-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k != "pages_attempted"}, indent=2))
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
