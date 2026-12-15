# DTB Search Console Toolkit

A small local Python CLI for Google Search Console research and operational review. The default property is `sc-domain:drywalltoolbox.com`. It uses the Google Cloud CLI Application Default Credentials (ADC) already created for this Windows user. Credentials stay in `%APPDATA%\gcloud\application_default_credentials.json`; never copy that file into this repository.

## One-time local setup (PowerShell)

From the repository root:

```powershell
python -m venv .venv-gsc
.\.venv-gsc\Scripts\python.exe -m pip install -r scripts/search-console/requirements.txt
```

Read-only commands use `https://www.googleapis.com/auth/webmasters.readonly`. If ADC is missing or expired, sign in with the same Google account that owns the GSC properties:

```powershell
gcloud auth application-default login `
  --client-id-file="$env:APPDATA\gcloud\client_secret_669543670233-9ossktr5bdq6hudh0k2qdleib7heviva.apps.googleusercontent.com.json" `
  --scopes="https://www.googleapis.com/auth/webmasters.readonly,https://www.googleapis.com/auth/cloud-platform"
```

The client ID path above matches the file provided for this workspace. If it changes, update the command with the current path. Do not put the client JSON or ADC file in Git.

## Everyday commands

```powershell
$py = ".\.venv-gsc\Scripts\python.exe"

# Confirm which properties and permission levels this account can access
& $py scripts/search-console/gsc.py status

# Review sitemap submissions and processing status
& $py scripts/search-console/gsc.py sitemaps

# Page performance and prior-period comparison (default marketing/SEO landing-page view)
& $py scripts/search-console/gsc.py performance --dimension page --days 28

# Query demand, branded/non-branded split, and snippet/position review
& $py scripts/search-console/gsc.py performance --dimension query --days 28

# Trend report, or query by landing page for deeper intent research
& $py scripts/search-console/gsc.py performance --dimension date --days 90
& $py scripts/search-console/gsc.py performance --dimension query-page --days 28 --limit 10000

# Inspect Google's indexed record for one URL
& $py scripts/search-console/gsc.py inspect "https://drywalltoolbox.com/REPLACE-WITH-PUBLIC-URL/"

# Inspect a bounded list; one full URL per line, blank lines and # comments ignored
& $py scripts/search-console/gsc.py audit --urls-file .\priority-urls.txt --limit 25

# Save a smaller one-off report in a chosen location
& $py scripts/search-console/gsc.py performance --dimension page --out .\gsc-review
```

On Windows, the wrapper creates the virtual environment and installs the required packages the first time it runs. After that, use the shorter form:

```powershell
.\scripts\search-console\gsc.ps1 status
.\scripts\search-console\gsc.ps1 performance --dimension page --days 28
.\scripts\search-console\gsc.ps1 performance --dimension query --days 90 --brand-term "TapeTech"
```

The normal report directory is `scripts/reports/search-console/<timestamp>-<dimension>/`, which is ignored by Git. Reports include CSV data, `summary.json`, and a readable `review.md`. Inspect CSVs in Excel or import them to a spreadsheet; review formulas are escaped to prevent spreadsheet formula execution.

## Interpreting marketing and SEO signals

- Performance rows come from finalized Google Web Search data. The script chooses its rolling cutoff using the Chicago calendar (`America/Chicago`), ending three days before today, and compares with the previous equal-length window. Search Console itself groups its date-only daily data using Pacific Time (`America/Los_Angeles`), which the report labels explicitly.
- The query report classifies branded searches using `drywall toolbox` and `drywalltoolbox` by default. Add `--brand-term "TapeTech"` (repeatable) when you want manufacturer-brand queries counted as branded for that review. This text-match definition is explicit and configurable.
- Query reports also group search terms into branded, service/repair, commercial/product, informational/research, or general intent buckets using visible word rules. Inspect the exported query review before applying those labels to campaign decisions.
- CTR opportunities compare a row with the median CTR among returned rows in a similar average-position band. They are directional prioritization aids, not expected traffic or ranking guarantees.
- Average position and query/page data have sampling/aggregation limits. Reports mark when their requested row ceiling is reached; missing rows do not prove zero demand.
- Search Console measures Google search visibility and clicks, not orders or leads. Use analytics and commerce data to evaluate downstream conversion and revenue.
- For a public-site crawl audit of HTTP status, robots, canonicals, sitemap coverage and internal links, use the separate `scripts/seo/dtb_indexing_audit.py` workflow; this toolkit reports Google-owned Search Console data.
- Search Console API URL inspection reports the indexed version. It cannot run the browser UI's live test or invoke its per-URL **Request indexing** action. Use the Search Console URL Inspection UI for those tasks.
- Sitemaps can be explicitly submitted by API, but submission asks Google to process the sitemap and guarantees neither crawl nor indexing.

## Sitemap submission

Sitemap submission changes Search Console state and needs the broader `webmasters` OAuth scope. The command requires an exact confirmation string. Only reauthorize with the write scope when you intend to submit:

```powershell
gcloud auth application-default login `
  --client-id-file="$env:APPDATA\gcloud\client_secret_669543670233-9ossktr5bdq6hudh0k2qdleib7heviva.apps.googleusercontent.com.json" `
  --scopes="https://www.googleapis.com/auth/webmasters.readonly,https://www.googleapis.com/auth/webmasters,https://www.googleapis.com/auth/cloud-platform"

$sitemap = "https://drywalltoolbox.com/sitemap.xml"
& $py scripts/search-console/gsc.py submit-sitemap $sitemap --confirm "SUBMIT $sitemap"
```

The script does not submit individual URLs for indexing. After submission, check `sitemaps` again later for Google processing evidence.
