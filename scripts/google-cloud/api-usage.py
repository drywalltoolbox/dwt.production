"""Collect bounded, read-only Cloud Monitoring API request summaries."""

import argparse
import collections
import concurrent.futures
import datetime as dt
import json
import os
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--quota-project", required=True)
    args = parser.parse_args()
    projects = json.loads((args.inventory / "projects.json").read_text(encoding="utf-8-sig"))
    gcloud = shutil.which("gcloud.cmd" if os.name == "nt" else "gcloud")
    if not gcloud:
        parser.error("gcloud is not on PATH")
    token = subprocess.run([gcloud, "auth", "print-access-token"], capture_output=True,
                           text=True, check=True).stdout.strip()
    end = dt.datetime.now(dt.timezone.utc)
    stamp = lambda value: value.isoformat(timespec="seconds").replace("+00:00", "Z")

    def collect(pid):
        query = {"filter": 'metric.type="serviceruntime.googleapis.com/api/request_count" AND '
                           'resource.type="consumed_api" AND resource.labels.project_id="' + pid + '"',
                 "interval.startTime": stamp(end - dt.timedelta(days=30)), "interval.endTime": stamp(end),
                 "aggregation.alignmentPeriod": "86400s", "aggregation.perSeriesAligner": "ALIGN_SUM",
                 "view": "FULL", "pageSize": 1000}
        counts = collections.Counter()
        result = {"status": "complete", "requests_by_service": {}}
        try:
            for _ in range(20):
                url = "https://monitoring.googleapis.com/v3/projects/" + pid + "/timeSeries?" + urllib.parse.urlencode(query)
                request = urllib.request.Request(url, headers={"Authorization": "Bearer " + token,
                                                                "x-goog-user-project": args.quota_project})
                with urllib.request.urlopen(request, timeout=60) as response:
                    page = json.load(response)
                for series in page.get("timeSeries", []):
                    service = series.get("resource", {}).get("labels", {}).get("service", "unknown")
                    for point in series.get("points", []):
                        value = point.get("value", {})
                        counts[service] += float(value.get("int64Value", value.get("doubleValue", 0)))
                if not page.get("nextPageToken"):
                    break
                query["pageToken"] = page["nextPageToken"]
            else:
                result["status"] = "partial_page_limit"
        except urllib.error.HTTPError as exc:
            result["status"] = "http_" + str(exc.code)
        except (OSError, ValueError, TimeoutError) as exc:
            result["status"] = "error_" + type(exc).__name__
        result["requests_by_service"] = dict(counts.most_common())
        return pid, result

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = dict(pool.map(collect, (p["projectId"] for p in projects)))
    output = {"start_utc": stamp(end - dt.timedelta(days=30)), "end_utc": stamp(end), "projects": results,
              "note": "No observed requests does not prove a project is unused. Metrics coverage is limited."}
    (args.inventory / "api-usage-30d.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print("API usage summary saved for", len(results), "projects.")


if __name__ == "__main__":
    main()
