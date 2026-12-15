"""Compare stored URL Inspection results with a prior DTB sitemap cohort."""
import argparse
import collections
import json
from pathlib import Path


def read_inspections(paths):
    rows = {}
    for path in paths:
        if path.suffix == ".jsonl":
            values = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        else:
            values = json.loads(path.read_text(encoding="utf-8-sig"))["results"]
        for row in values:
            url = row["url"]
            if url in rows:
                raise ValueError(f"Duplicate inspection URL: {url}")
            rows[url] = row
    return rows


def summarize(baseline, current):
    successful = {url: row for url, row in current.items() if row.get("http_status") == 200}
    shared = baseline.keys() & successful.keys()
    states = collections.Counter(row.get("coverageState", "Unavailable") for row in successful.values())
    transitions = collections.Counter(
        (baseline[url].get("coverageState", "Unavailable"), successful[url].get("coverageState", "Unavailable"))
        for url in shared
        if baseline[url].get("coverageState") != successful[url].get("coverageState")
    )
    return {
        "baseline_urls": len(baseline),
        "inspected_urls": len(current),
        "successful_inspections": len(successful),
        "shared_successful_urls": len(shared),
        "baseline_not_yet_successfully_inspected": len(baseline.keys() - successful.keys()),
        "coverage_states": dict(sorted(states.items())),
        "changed_states": [
            {"before": before, "after": after, "count": count}
            for (before, after), count in sorted(transitions.items())
        ],
        "google_canonical_mismatches": [
            url for url, row in successful.items() if row.get("googleCanonical") and row["googleCanonical"] != url
        ],
        "inspection_errors": [url for url, row in current.items() if row.get("http_status") != 200],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--inspection", required=True, nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    report = summarize(read_inspections([args.baseline]), read_inspections(args.inspection))
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(report, output, indent=2, ensure_ascii=False)
        output.write("\n")


if __name__ == "__main__":
    main()
