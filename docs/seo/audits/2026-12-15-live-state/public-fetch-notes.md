# Public fetch probe notes

On December 15, 2026, an external HTTP probe requested 18 representative storefront, robots, and sitemap URLs. Every request returned HTTP 202 with `X-Robots-Tag: noindex`, a very small HTML response, and no page title or canonical. A follow-up response exposed a redirect to SiteGround's `/.well-known/sgcaptcha/` challenge.

This probe reached the hosting challenge rather than the storefront origin. Its 202 status and noindex header must not be treated as the actual route status or page directive. The raw response was not saved because the challenge URL included request-specific client data. The sanitized status and timing results are in `public-http-check.csv` and `public-http-check-summary.json`.

The SiteGuru crawl and Google's URL Inspection records provide separate evidence. Google reports successful page fetches for the homepage, `/help`, and the Columbia product-brand landing page. The selected URL Inspection API is an indexed-version report and cannot run Google's live test.
