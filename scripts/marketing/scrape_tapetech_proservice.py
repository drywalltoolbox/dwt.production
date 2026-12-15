#!/usr/bin/env python3
"""Archive TapeTech ProService landing-page content and linked repair PDFs."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import cloudscraper
from bs4 import BeautifulSoup, NavigableString, Tag
from pypdf import PdfReader


SOURCE_PAGE = "https://tapetech.com/support/proservice/"
EXPECTED_HOSTS = {"tapetech.com", "tapetech.pairsite.com", "tapetech.zendesk.com"}
CONTENT_SELECTOR = "main, #primary, .site-main, article, .entry-content"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def clean_name(value: str, fallback: str = "asset") -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._")
    return value[:150] or fallback


def get_content_root(soup: BeautifulSoup) -> Tag:
    for selector in CONTENT_SELECTOR.split(", "):
        node = soup.select_one(selector)
        if node and len(node.get_text(" ", strip=True)) > 500:
            return node
    return soup.body or soup


def page_markdown(root: Tag, base_url: str) -> str:
    """Convert meaningful content nodes to readable Markdown, retaining links."""
    for node in root.select("script, style, noscript, svg, nav, footer, header, iframe, form"):
        node.decompose()
    lines: list[str] = []
    seen_lines: set[str] = set()

    def inline(node: Tag | NavigableString) -> str:
        if isinstance(node, NavigableString):
            return re.sub(r"\s+", " ", str(node))
        if not isinstance(node, Tag):
            return ""
        if node.name == "br":
            return " "
        content = "".join(inline(child) for child in node.children)
        content = re.sub(r"\s+", " ", content).strip()
        if node.name in {"strong", "b"} and content:
            return f"**{content}**"
        if node.name in {"em", "i"} and content:
            return f"*{content}*"
        if node.name == "a" and content:
            href = urljoin(base_url, node.get("href", "").strip())
            return f"[{content}]({href})" if href else content
        return content

    for node in root.find_all(["h1", "h2", "h3", "h4", "p", "li", "blockquote"]):
        value = inline(node).strip()
        if not value:
            continue
        if node.name.startswith("h"):
            line = f"{'#' * int(node.name[1])} {value}"
        elif node.name == "li":
            line = f"- {value}"
        elif node.name == "blockquote":
            line = f"> {value}"
        else:
            line = value
        if line not in seen_lines:
            lines.append(line)
            seen_lines.add(line)
    return "\n\n".join(lines).strip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("docs/marketing/knowledge-base/repairs/tapetech-proservice"),
    )
    parser.add_argument("--source-page", default=SOURCE_PAGE)
    args = parser.parse_args()
    if (urlparse(args.source_page).hostname or "").lower() != "tapetech.com":
        raise SystemExit("Refusing non-TapeTech source page")

    scraper = cloudscraper.create_scraper()
    response = scraper.get(args.source_page, timeout=45)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")
    root = get_content_root(soup)
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)

    title_node = root.find(["h1"])
    page_title = title_node.get_text(" ", strip=True) if title_node else "TapeTech ProService"
    markdown = "# TapeTech ProService\n\n"
    markdown += f"**Source:** [{page_title}]({args.source_page})  \n"
    markdown += f"**Captured:** {datetime.now(timezone.utc).isoformat(timespec='seconds')}  \n"
    markdown += "**Content note:** Source page content transcribed to Markdown; wording is retained, while layout and decorative media are not reproduced.\n\n"
    markdown += page_markdown(root, args.source_page)
    landing_path = output / "proservice-landing-page.md"
    landing_path.write_text(markdown, encoding="utf-8", newline="\n")

    pdf_links: list[dict[str, str]] = []
    workflow_links: list[dict[str, str]] = []
    seen_pdfs: set[str] = set()
    seen_workflows: set[str] = set()
    for anchor in root.find_all("a", href=True):
        label = anchor.get_text(" ", strip=True)
        url = urljoin(args.source_page, anchor["href"].strip())
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        if parsed.scheme not in {"https", "http"} or host not in EXPECTED_HOSTS:
            continue
        if parsed.path.lower().endswith(".pdf"):
            if url not in seen_pdfs:
                pdf_links.append({"label": label, "url": url})
                seen_pdfs.add(url)
        elif url not in seen_workflows:
            workflow_links.append({"label": label, "url": url})
            seen_workflows.add(url)

    assets: list[dict[str, object]] = []
    for link in pdf_links:
        pdf_response = scraper.get(link["url"], timeout=45)
        pdf_response.raise_for_status()
        data = pdf_response.content
        if not data.startswith(b"%PDF-"):
            raise RuntimeError(f"Linked PDF did not return PDF bytes: {link['url']}")
        stem = clean_name(Path(urlparse(link["url"]).path).stem)
        pdf_path = output / f"{stem}.pdf"
        text_path = output / f"{stem}.txt"
        pdf_path.write_bytes(data)
        reader = PdfReader(str(pdf_path), strict=True)
        pages = [page.extract_text() or "" for page in reader.pages]
        extracted = "\n\n".join(
            f"--- Page {index} ---\n{text.strip()}" for index, text in enumerate(pages, 1)
        ).rstrip() + "\n"
        text_path.write_text(extracted, encoding="utf-8", newline="\n")
        assets.append({
            "label": link["label"],
            "source_url": link["url"],
            "pdf_file": pdf_path.name,
            "text_file": text_path.name,
            "bytes": len(data),
            "pages": len(reader.pages),
            "sha256": sha256(data),
            "extracted_characters": len(extracted.strip()),
            "empty_extraction_pages": [i for i, text in enumerate(pages, 1) if not text.strip()],
        })

    manifest = {
        "source_page": args.source_page,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "landing_page_file": landing_path.name,
        "landing_page_sha256": sha256(landing_path.read_bytes()),
        "landing_page_text_characters": len(markdown),
        "landing_page_source_html_sha256": sha256(response.content),
        "repair_pdf_count": len(assets),
        "repair_pdfs": assets,
        "workflow_links": workflow_links,
        "notes": [
            "PDF scope is every unique first-party or TapeTech service-host PDF hyperlink found in the captured landing-page content.",
            "Workflow links are recorded as references; forms, enrollment, tracking portals, and submissions are not accessed or submitted.",
            "The Markdown page capture preserves headings, paragraph text, lists, and links, not visual layout or image-only text.",
            "PDF text files are convenience extractions; consult source PDFs for tables, diagrams, and formatting.",
        ],
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"Captured landing page ({len(markdown)} chars) and {len(assets)} repair PDFs to {output}")
    for asset in assets:
        print(f"{asset['pdf_file']}: {asset['pages']} pages; {asset['bytes']} bytes; sha256 {asset['sha256']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
