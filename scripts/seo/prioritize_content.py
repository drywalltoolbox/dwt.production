"""Join catalog content signals with Search Console evidence for manual review."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def product_slug(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname != "drywalltoolbox.com":
        return ""
    parts = parsed.path.strip("/").split("/")
    return parts[1] if len(parts) == 2 and parts[0] in ("product", "products") else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metrics", type=Path, required=True)
    parser.add_argument("--similarity", type=Path, required=True)
    parser.add_argument("--inspection", type=Path, required=True)
    parser.add_argument("--performance", type=Path, help="GSC page-current.csv from the local CLI")
    parser.add_argument("--out", type=Path, required=True, help="New output directory")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Output directory must be new")
    metrics = {r["slug"]: r for r in jsonl(args.metrics)}
    similarity = {r["slug"]: r for r in jsonl(args.similarity)}
    inspection = json.loads(args.inspection.read_text(encoding="utf-8-sig"))["results"]
    states = {product_slug(r["url"]): r.get("coverageState", "") for r in inspection
              if urlsplit(r["url"]).path.startswith("/products/")}
    performance = defaultdict(Counter)
    if args.performance:
        with args.performance.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                slug = product_slug(row["page"])
                if slug in metrics:
                    performance[slug].update({
                        "impressions": int(float(row["impressions"])),
                        "clicks": int(float(row["clicks"])),
                    })
    rows = []
    for slug, metric in metrics.items():
        sim = similarity.get(slug, {})
        score = sim.get("similarity", 0)
        rows.append({
            "slug": slug, "sku": metric.get("sku", ""), "coverage": states.get(slug, "Not in inspection"),
            "description_words": metric["description_words"], "short_words": metric["short_words"],
            "attributes": metric["attributes"], "similarity": score,
            "nearest_slug": sim.get("nearest_slug", ""),
            "impressions": performance[slug]["impressions"], "clicks": performance[slug]["clicks"],
        })
    rows.sort(key=lambda r: (-int(r["similarity"] >= .75), -r["impressions"], -r["similarity"], r["slug"]))
    args.out.mkdir(parents=True)
    with (args.out / "review.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]) if rows else ["slug"])
        writer.writeheader()
        for row in rows:
            # Prevent spreadsheet formula interpretation of catalog identifiers.
            writer.writerow({k: "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v
                             for k, v in row.items()})
    high = [r for r in rows if r["similarity"] >= .9]
    summary = {
        "products": len(rows), "inspected_products": sum(r["coverage"] != "Not in inspection" for r in rows),
        "similarity_at_least_075": sum(r["similarity"] >= .75 for r in rows),
        "similarity_at_least_090": len(high),
        "high_similarity_coverage": dict(Counter(r["coverage"] for r in high)),
        "limitations": [
            "Similarity is Jaccard overlap of five-word shingles after removing exact names and SKUs and normalizing numbers.",
            "High similarity requires human review against manufacturer and catalog evidence.",
            "Performance includes matching legacy paths and query variants grouped by exact slug, without query values.",
            "Missing performance rows do not establish zero search demand.",
        ],
    }
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
