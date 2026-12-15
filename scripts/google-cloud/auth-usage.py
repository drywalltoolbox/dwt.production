"""Read bounded service-account and key authentication metrics from Cloud Monitoring."""

import argparse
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

    def collect(job):
        pid, metric = job
        query = {"filter": 'metric.type="iam.googleapis.com/' + metric + '" AND resource.type="iam_service_account" '
                           'AND resource.labels.project_id="' + pid + '"',
                 "interval.startTime": stamp(end - dt.timedelta(days=90)), "interval.endTime": stamp(end),
                 "aggregation.alignmentPeriod": "3600s", "aggregation.perSeriesAligner": "ALIGN_SUM",
                 "view": "FULL", "pageSize": 1000}
        result = {"status": "complete", "series": []}
        try:
            for _ in range(20):
                url = "https://monitoring.googleapis.com/v3/projects/" + pid + "/timeSeries?" + urllib.parse.urlencode(query)
                req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token,
                                                           "x-goog-user-project": args.quota_project})
                with urllib.request.urlopen(req, timeout=60) as response:
                    page = json.load(response)
                for series in page.get("timeSeries", []):
                    points = [p for p in series.get("points", []) if int(p.get("value", {}).get("int64Value", 0)) > 0]
                    result["series"].append({"unique_id": series.get("resource", {}).get("labels", {}).get("unique_id"),
                                              "key_id": series.get("metric", {}).get("labels", {}).get("key_id"),
                                              "events": sum(int(p["value"]["int64Value"]) for p in points),
                                              "latest_hour_end": max((p["interval"]["endTime"] for p in points), default=None)})
                if not page.get("nextPageToken"):
                    break
                query["pageToken"] = page["nextPageToken"]
            else:
                result["status"] = "partial_page_limit"
        except urllib.error.HTTPError as exc:
            result["status"] = "http_" + str(exc.code)
        except (OSError, ValueError, KeyError, TimeoutError) as exc:
            result["status"] = "error_" + type(exc).__name__
        return pid, metric, result

    metrics = ["service_account/authn_events_count", "service_account/key/authn_events_count"]
    jobs = [(p["projectId"], metric) for p in projects for metric in metrics]
    results = {p["projectId"]: {} for p in projects}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for pid, metric, result in pool.map(collect, jobs):
            results[pid][metric] = result
    output = {"start_utc": stamp(end - dt.timedelta(days=90)), "end_utc": stamp(end), "projects": results,
              "note": "Hourly aligned metrics can be delayed or incomplete. No events does not prove disuse."}
    (args.inventory / "auth-usage-90d.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print("Authentication metrics saved for", len(projects), "projects.")


if __name__ == "__main__":
    main()
