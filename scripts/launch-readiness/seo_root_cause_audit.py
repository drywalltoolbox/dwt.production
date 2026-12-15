"""Read-only, evidence-first crawl for SEO discovery and response diagnosis.

This collector does not claim to emulate Google's crawler or index decision.
It records the source, time, status, headers, raw HTML signals and link graph
for sitemap-discovered public URLs. Browser rendering is available as an opt-in,
bounded Playwright pass; Search Console inspection and origin logs require
separately authorized evidence and remain not tested until supplied.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import zipfile
import datetime as dt
import hashlib
import io
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
import urllib.parse
import urllib.robotparser
import urllib.request
import urllib.error
from urllib.request import HTTPRedirectHandler, build_opener
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

UA = "DTB-SEO-Root-Cause-Audit/1.0 (+read-only; contact=engineering@drywalltoolbox.com)"
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
GOOGLEBOT_UA = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
MAX_BODY = 2_000_000
TIMEOUT = 20

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def redact_response_headers(headers):
    """Preserve diagnostic headers without persisting cookies or auth values."""
    sensitive={"set-cookie","set-cookie2","cookie","authorization","proxy-authorization","x-api-key"}
    return {str(key):("[REDACTED]" if str(key).lower() in sensitive else value) for key,value in (headers or {}).items()}

def fetch(url, ua=UA):
    started=now(); current=url; hops=[]; seen=set(); opener=build_opener(NoRedirect)
    for _ in range(8):
        if current in seen: break
        seen.add(current); req=urllib.request.Request(current,headers={"User-Agent":ua,"Accept":"text/html,application/xml,text/plain,*/*"})
        try:
            with opener.open(req,timeout=TIMEOUT) as r:
                status=r.status; headers=dict(r.headers.items()); data=r.read(MAX_BODY+1); final=r.geturl(); error=None
        except urllib.error.HTTPError as e:
            status=e.code; headers=dict(e.headers.items()) if e.headers else {}; data=e.read(MAX_BODY+1); final=current; error=str(e)
        except Exception as e:
            return {"requested_url":url,"timestamp_utc":started,"status":None,"final_url":current,"redirect_chain":hops,"headers":{},"body":"","body_bytes":0,"truncated":False,"error":str(e)}
        location=headers.get("Location") or headers.get("location")
        if status in (301,302,303,307,308) and location:
            nxt=urllib.parse.urljoin(current,location); hops.append({"url":current,"status":status,"location":nxt,"headers":redact_response_headers(headers)}); current=nxt; continue
        body_truncated=len(data)>MAX_BODY
        data=data[:MAX_BODY]
        return {"requested_url":url,"timestamp_utc":started,"status":status,"final_url":final,"redirect_chain":hops,"headers":redact_response_headers(headers),"body":data.decode("utf-8","replace"),"body_bytes":len(data),"truncated":body_truncated,"error":error}
    return {"requested_url":url,"timestamp_utc":started,"status":None,"final_url":current,"redirect_chain":hops,"headers":{},"body":"","body_bytes":0,"truncated":False,"error":"redirect_limit_or_loop"}

def infrastructure_probe(site):
    """Capture bounded local-resolver DNS and verified TLS evidence; this is not an origin or firewall test."""
    parsed=urllib.parse.urlsplit(site)
    hostname=parsed.hostname
    if not hostname or parsed.scheme not in ("http","https"):
        raise ValueError("--site must be an absolute HTTP or HTTPS URL")
    hostnames=list(dict.fromkeys([hostname,"www."+hostname.removeprefix("www.")]))
    dns={}
    for host in hostnames:
        observed=now()
        try:
            answers=socket.getaddrinfo(host,None,type=socket.SOCK_STREAM)
            addresses=sorted({answer[4][0] for answer in answers})
            dns[host]={"observed_at_utc":observed,"status":"resolved","addresses":addresses,"resolver":"local system resolver; authoritative DNS and TTL not queried"}
        except Exception as exc:
            dns[host]={"observed_at_utc":observed,"status":"resolution_error","addresses":[],"error":str(exc)}
    tls_result={"status":"not_tested_non_https" if parsed.scheme!="https" else "not_tested"}
    if parsed.scheme=="https":
        observed=now()
        try:
            context=ssl.create_default_context()
            with socket.create_connection((hostname,parsed.port or 443),timeout=TIMEOUT) as raw:
                with context.wrap_socket(raw,server_hostname=hostname) as secured:
                    certificate=secured.getpeercert()
                    not_after=certificate.get("notAfter")
                    tls_result={"observed_at_utc":observed,"status":"verified","hostname":hostname,"tls_version":secured.version(),"cipher":secured.cipher()[0] if secured.cipher() else None,"peer_certificate_subject":certificate.get("subject"),"peer_certificate_issuer":certificate.get("issuer"),"subject_alt_names":certificate.get("subjectAltName",[]),"not_before":certificate.get("notBefore"),"not_after":not_after,"seconds_until_expiry":ssl.cert_time_to_seconds(not_after)-time.time() if not_after else None,"hostname_and_chain_validation":"passed using system trust store"}
        except Exception as exc:
            tls_result={"observed_at_utc":observed,"status":"verification_error","hostname":hostname,"error":str(exc),"hostname_and_chain_validation":"failed or connection unavailable"}
    return {"created_at_utc":now(),"site":site,"dns":dns,"tls":tls_result,"firewall_or_waf":"not_tested; resolver and TLS handshakes do not identify firewall rules or Googlebot treatment","origin_access_logs":"not_tested; this probe does not inspect hosting logs","scope":"local system-resolver DNS lookup and one verified TLS handshake to the requested host; no DNS record mutation or application request"}

def links(html, base):
    out=[]
    for m in re.finditer(r'<a\b[^>]*?href\s*=\s*(["\'])(.*?)\1',html,re.I|re.S):
        u=urllib.parse.urljoin(base,m.group(2).strip())
        p=urllib.parse.urlsplit(u)
        if p.scheme in ("http","https"): out.append(urllib.parse.urlunsplit((p.scheme,p.netloc,p.path,p.query,"")))
    return out

def inspect_html(row):
    h=row.pop("body"); url=row["requested_url"]
    def tags(pattern): return re.findall(pattern,h,re.I|re.S)
    title=tags(r'<title\b[^>]*>(.*?)</title>')
    canonical=tags(r'<link\b(?=[^>]*\brel=["\'][^"\']*canonical[^"\']*["\'])(?=[^>]*\bhref=["\']([^"\']+)["\'])[^>]*>')
    # Attribute-order-independent canonical extraction.
    canon=[]
    for tag in re.findall(r'<link\b[^>]*>',h,re.I):
        rel=re.search(r'\brel=["\']([^"\']+)',tag,re.I); href=re.search(r'\bhref=["\']([^"\']+)',tag,re.I)
        if rel and href and "canonical" in rel.group(1).lower(): canon.append(urllib.parse.urljoin(row["final_url"],href.group(1)))
    robots=re.findall(r'<meta\b[^>]*name=["\']robots["\'][^>]*content=["\']([^"\']*)',h,re.I)
    if not robots:
        for tag in re.findall(r'<meta\b[^>]*>',h,re.I):
            if re.search(r'name=["\']robots',tag,re.I):
                m=re.search(r'content=["\']([^"\']*)',tag,re.I)
                if m: robots.append(m.group(1))
    text=re.sub(r'<(script|style|svg)\b[^>]*>.*?</\1>',' ',h,flags=re.I|re.S)
    text=re.sub(r'<[^>]+>',' ',text); text=re.sub(r'\s+',' ',text).strip()
    h1_text=[re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',item)).strip() for item in tags(r'<h1\b[^>]*>(.*?)</h1>')]
    row.update({"title":re.sub(r'<[^>]+>',' ',title[0]).strip() if title else "","canonical":canon[0] if canon else "","canonical_matches_requested": bool(canon and canon[0].rstrip("/")==url.rstrip("/")),"meta_robots":" | ".join(robots),"x_robots_tag":row["headers"].get("X-Robots-Tag",row["headers"].get("x-robots-tag","")),"noindex":bool(re.search(r'noindex'," ".join(robots)+" "+str(row["headers"].get("X-Robots-Tag","")),re.I)),"h1_count":len(h1_text),"h1_text":h1_text,"raw_text_chars":len(text),"raw_text_sample":text[:400],"html_sha256":hashlib.sha256(h.encode("utf-8")).hexdigest(),"internal_links":links(h,row["final_url"]),"raw_html_evidence":h[:12000],"rendered_dom_status":"not_tested","gsc_url_inspection_status":"not_tested","googlebot_access_log_status":"not_tested"})
    return row

def sitemap_urls(root):
    queue=[root]; seen_s=set(); urls=[]; errors=[]
    while queue and len(seen_s)<100:
        s=queue.pop(0)
        if s in seen_s: continue
        seen_s.add(s); res=fetch(s)
        if res["status"]!=200: errors.append({"sitemap":s,"status":res["status"],"error":res["error"]}); continue
        try: doc=ET.fromstring(res["body"])
        except Exception as e: errors.append({"sitemap":s,"error":str(e)}); continue
        for loc in doc.findall(".//{*}loc"):
            if not loc.text: continue
            val=loc.text.strip()
            if doc.tag.endswith("sitemapindex"): queue.append(val)
            else: urls.append((val,s))
    return list(dict.fromkeys(urls)),errors

def normalized_public_url(url, host):
    parsed=urllib.parse.urlsplit(url)
    if parsed.scheme not in ("http","https") or parsed.netloc.lower() not in {host.lower(),("www."+host).lower()}:
        return None
    return urllib.parse.urlunsplit(("https",host,parsed.path,parsed.query,""))

def linked_route_crawl(seeds, sitemap_set, rp, host, max_depth, max_urls, workers):
    """Bounded same-origin BFS. Counts routes as fetched; it is not an indexability verdict."""
    # Do not pre-mark sitemap URLs as visited: fetching linked sitemap routes
    # is required to measure overlap rather than force it to zero.
    seen=set(); queue=[]
    for seed in seeds:
        normalized=normalized_public_url(seed,host)
        if normalized and normalized not in seen: queue.append((normalized,1))
    rows=[]; skipped_robots=0
    while queue and len(rows)<max_urls:
        batch=[]
        while queue and len(batch)<max(1,min(workers,16)) and len(rows)+len(batch)<max_urls:
            url,depth=queue.pop(0)
            if url in seen: continue
            if not rp.can_fetch(UA,url): skipped_robots+=1; seen.add(url); continue
            seen.add(url); batch.append((url,depth))
        if not batch: continue
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(workers,16))) as pool:
            fetched=list(pool.map(lambda item:inspect_html(fetch(item[0])),batch))
        for (url,depth),row in zip(batch,fetched):
            discovered=row.get("internal_links",[])
            row["crawl_depth"]=depth; row["robots_allowed_audit_ua"]=True
            row["sitemap_member"]=url.rstrip("/") in sitemap_set
            rows.append(row)
            if depth<max_depth and row.get("status")==200:
                for target in discovered:
                    normalized=normalized_public_url(target,host)
                    if normalized and normalized not in seen: queue.append((normalized,depth+1))
    return rows,skipped_robots,len(queue)

def route_identity(url):
    """Group query variants and trailing-slash forms under one public path."""
    parsed=urllib.parse.urlsplit(url)
    return urllib.parse.unquote(parsed.path).rstrip("/") or "/"

def route_type(url):
    path=route_identity(url)
    parts=[part for part in path.split("/") if part]
    if path.startswith("/parts/schematics/"): return "schematic"
    if path.startswith("/category/"): return "category"
    if path.startswith("/products/brands/"): return "brand"
    if path=="/products/brands": return "brands_hub"
    if len(parts)==2 and parts[0]=="products": return "product"
    if path.startswith("/parts"): return "parts"
    return "other"

def raw_html_identity_summary(rows):
    """Measure byte-identical successful HTML responses across the captured population."""
    successful=[row for row in rows if row.get("status")==200 and row.get("html_sha256")]
    hash_members=defaultdict(list)
    for row in successful: hash_members[row["html_sha256"]].append(row)
    hashes=Counter({fingerprint:len(members) for fingerprint,members in hash_members.items()})
    duplicate_hashes={fingerprint for fingerprint,count in hashes.items() if count>1}
    duplicate_rows=[row for fingerprint in duplicate_hashes for row in hash_members[fingerprint]]
    by_route_type={}
    route_groups=defaultdict(list)
    for row in successful: route_groups[route_type(row.get("requested_url",row.get("url","")))].append(row)
    for family,family_rows in sorted(route_groups.items()):
        family_hashes=Counter(row["html_sha256"] for row in family_rows)
        family_duplicate_hashes={fingerprint for fingerprint,count in family_hashes.items() if count>1}
        affected=sum(count for count in family_hashes.values() if count>1)
        by_route_type[family]={"successful_urls":len(family_rows),"unique_full_body_hashes":len(family_hashes),"duplicate_hash_groups":len(family_duplicate_hashes),"urls_in_duplicate_groups":affected,"duplicate_url_percent":round(100*affected/len(family_rows),2) if family_rows else None}
    duplicate_groups=[]
    for fingerprint in sorted(duplicate_hashes):
        members=hash_members[fingerprint]
        member_records=[]
        for row in members:
            headers=row.get("headers") or row.get("response_headers") or {}
            member_records.append({"url":row.get("requested_url",row.get("url")),"observed_at_utc":row.get("timestamp_utc",row.get("observed_at_utc")),"status":row.get("status"),"response_headers":{key:value for key,value in headers.items() if key.lower() in {"content-type","content-length","cache-control","etag","last-modified","vary","server","x-robots-tag","x-proxy-cache","x-proxy-cache-info","sg-f-cache"}},"title":row.get("title"),"canonical":row.get("canonical"),"h1_count":row.get("h1_count"),"raw_text_chars":row.get("raw_text_chars"),"html_sha256":fingerprint,"raw_html_evidence_file":"url-evidence.jsonl"})
        duplicate_groups.append({"sha256":fingerprint,"url_count":len(members),"route_types":sorted({route_type(row.get("requested_url",row.get("url",""))) for row in members}),"members":member_records})
    affected_count=len(duplicate_rows)
    population_count=len(rows)
    affected_percent=round(100*affected_count/population_count,2) if population_count else None
    return {"status":"observed" if duplicate_groups else "no_matching_observation","population_count":population_count,"affected_count":affected_count,"affected_percent":affected_percent,"successful_html_population":len(successful),"successful_urls_without_html_hash":sum(row.get("status")==200 and not row.get("html_sha256") for row in rows),"unique_successful_html_hashes":len(hashes),"duplicate_hash_group_count":len(duplicate_groups),"urls_in_duplicate_groups":affected_count,"duplicate_url_percent_of_population":affected_percent,"duplicate_url_percent_of_successful_html":round(100*affected_count/len(successful),2) if successful else None,"expected_behavior":"Different public routes should deliver route-appropriate HTML; byte-identical bodies across distinct routes warrant inspection as a possible shared fallback or route-rendering defect.","observed_behavior":f"{len(duplicate_groups)} exact-body groups affect {affected_count}/{population_count} captured URLs ({affected_percent}%)." if duplicate_groups else "No byte-identical full response bodies were found among successful responses with captured hashes.","affected_urls":[row.get("requested_url",row.get("url")) for row in duplicate_rows],"suspected_owner":"server HTML rendering and route-content owner; causal owner remains unverified","confidence":"high for captured byte identity and population counts; low for any causal explanation" if duplicate_groups else "high for the exact-body comparison across the supplied captured population","rendered_dom_status":"not_tested by the raw HTML fingerprint; see separately correlated rendered evidence","google_url_inspection_status":"not inferred by raw HTML identity comparison; use separate URL Inspection evidence","verified_googlebot_access_log_status":"not inferred by raw HTML identity comparison; use separate verified access-log evidence","outstanding_verification":["Google URL Inspection for Google's fetch and canonical decision","verified production access logs for actual Googlebot requests"],"by_route_type":by_route_type,"duplicate_groups":duplicate_groups,"evidence_file":"url-evidence.jsonl","interpretation":"A matching full-response SHA-256 is exact byte identity for the captured response body. No duplicate hash does not rule out semantically similar copy, canonical conflicts, or Google's rendering and indexing decisions."}

def select_user_agent_probe_urls(urls, limit):
    """Select a deterministic, route-family-balanced subset of sitemap URLs."""
    unique=[]; seen=set()
    for url in urls:
        key=route_identity(url)
        if key not in seen: seen.add(key); unique.append(url)
    if limit<=0: return []
    families=defaultdict(list)
    for url in unique: families[route_type(url)].append(url)
    selected=[]; selected_keys=set()
    for family in sorted(families):
        if len(selected)>=limit: break
        url=families[family][0]; selected.append(url); selected_keys.add(route_identity(url))
    for url in unique:
        if len(selected)>=limit: break
        key=route_identity(url)
        if key not in selected_keys: selected.append(url); selected_keys.add(key)
    return selected

def user_agent_observation(url, user_agent, robot_parser, robots_http_status):
    row=inspect_html(fetch(url,user_agent))
    robots_checked=robots_http_status==200
    return {"url":url,"observed_at_utc":row["timestamp_utc"],"user_agent":user_agent,"robots_txt_http_status":robots_http_status,"robots_allowed":robot_parser.can_fetch(user_agent,url) if robots_checked else None,"robots_policy_status":"observed" if robots_checked else "not_tested_robots_fetch_failed","status":row["status"],"final_url":row["final_url"],"redirect_chain":row["redirect_chain"],"response_headers":row["headers"],"title":row["title"],"canonical":row["canonical"],"canonical_matches_requested":row["canonical_matches_requested"],"meta_robots":row["meta_robots"],"x_robots_tag":row["x_robots_tag"],"noindex":row["noindex"],"h1_count":row["h1_count"],"h1_text":row["h1_text"],"raw_text_chars":row["raw_text_chars"],"raw_text_sample":row["raw_text_sample"],"html_sha256":row["html_sha256"],"error":row["error"],"raw_html_excerpt":row["raw_html_evidence"][:4000]}

def compare_user_agent_observations(urls, robot_parser, robots_http_status):
    """Compare request-header variants; this is not a verified Googlebot test."""
    comparisons=[]; changed_fields=Counter()
    signal_fields=("status","final_url","redirect_chain","robots_allowed","canonical","canonical_matches_requested","meta_robots","x_robots_tag","noindex","title","h1_count","h1_text","raw_text_chars","raw_text_sample")
    for url in urls:
        audit=user_agent_observation(url,UA,robot_parser,robots_http_status)
        googlebot=user_agent_observation(url,GOOGLEBOT_UA,robot_parser,robots_http_status)
        differences=[field for field in signal_fields if audit.get(field)!=googlebot.get(field)]
        changed_fields.update(differences)
        comparisons.append({"url":url,"pair_started_at_utc":audit["observed_at_utc"],"audit_observation":audit,"googlebot_user_agent_observation":googlebot,"signal_differences":differences,"full_body_hash_match":audit.get("html_sha256")==googlebot.get("html_sha256") if audit.get("html_sha256") and googlebot.get("html_sha256") else None})
    affected=[row for row in comparisons if row["signal_differences"]]
    population=len(comparisons)
    return {"created_at_utc":now(),"status":"tested" if population else "not_tested_empty_sample","robots_txt_http_status":robots_http_status,"robots_permission_status":"tested" if robots_http_status==200 else "not_tested; robots.txt did not return HTTP 200","scope":"bounded, paired User-Agent-header comparison on sitemap URLs; no Google crawler IP, reverse DNS, or Search Console Inspection is used","audit_user_agent":UA,"comparison_user_agent":GOOGLEBOT_UA,"population_count":population,"affected_count":len(affected),"affected_percent":round(100*len(affected)/population,2) if population else None,"urls_with_full_body_hash_difference":sum(row["full_body_hash_match"] is False for row in comparisons),"signal_difference_counts":dict(changed_fields),"expected_behavior":"Ordinary and Googlebot User-Agent requests to the same public route should have equivalent crawl-relevant status, redirect, robots, canonical, title, and page-content signals unless a documented policy says otherwise.","observed_behavior":"Differences indicate User-Agent-conditioned response signals in this bounded header-string sample; matching signals do not establish real Googlebot access or rendering." if affected else "No crawl-relevant signal differences were observed in this bounded User-Agent-header sample; this is not evidence of actual Googlebot behavior.","affected_urls":[row["url"] for row in affected],"suspected_owner":"hosting/edge rules, cache variation, or application conditional behavior; exact owner unverified","confidence":"high for captured header-string response comparison; low for real Googlebot impact or causal owner","verified_googlebot_status":"not_tested; requests used a spoofable User-Agent and did not verify source IP","outstanding_verification":["actual production access logs with Google source-IP verification","Search Console URL Inspection and rendered page evidence"],"comparisons":comparisons}

def run_not_found_route_probe(site, robot_parser, robots_http_status):
    """Probe one nonce-like route to distinguish real 404s from possible soft 404 pages."""
    observed_at=now()
    suffix=dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    url=site.rstrip("/")+f"/__dtb_seo_audit_not_found_probe_{suffix}__"
    if robots_http_status!=200:
        return {"status":"not_tested_robots_fetch_failed","requested_url":url,"observed_at_utc":observed_at,"robots_txt_http_status":robots_http_status,"robots_allowed":None,"reason":"robots.txt did not return HTTP 200; crawler permission is unknown"}
    robots_allowed=robot_parser.can_fetch(UA,url)
    if not robots_allowed:
        return {"status":"not_tested_robots_disallowed","requested_url":url,"observed_at_utc":observed_at,"robots_txt_http_status":robots_http_status,"robots_allowed":False,"reason":"the probe URL is disallowed to the audit User-Agent"}
    row=inspect_html(fetch(url,UA))
    signals={"title":row["title"],"h1_text":row["h1_text"],"raw_text_sample":row["raw_text_sample"]}
    text=" ".join([row["title"],*row["h1_text"],row["raw_text_sample"]])
    not_found_terms=["404", "not found", "does not exist", "could not be found", "no longer available"]
    matched_terms=sorted({term for term in not_found_terms if term in text.lower()})
    status=row["status"]
    if status in (404,410): outcome="not_found_http_status"
    elif status==200 and matched_terms: outcome="possible_soft_404"
    elif status==200: outcome="http_200_without_not_found_text; soft_404_not_confirmed"
    else: outcome="unexpected_status_or_request_error"
    return {"status":"observed","outcome":outcome,"requested_url":url,"observed_at_utc":row["timestamp_utc"],"expected_behavior":"A nonce-like nonexistent public route should return HTTP 404 or 410; a 200 error page is a possible soft 404 and requires content review.","observed_behavior":{"http_status":status,"final_url":row["final_url"],"redirect_chain":row["redirect_chain"],"response_headers":row["headers"],"title":row["title"],"canonical":row["canonical"],"meta_robots":row["meta_robots"],"x_robots_tag":row["x_robots_tag"],"h1_count":row["h1_count"],"h1_text":row["h1_text"],"raw_text_chars":row["raw_text_chars"],"raw_text_sample":row["raw_text_sample"],"raw_html_excerpt":row["raw_html_evidence"],"raw_html_sha256":row["html_sha256"],"not_found_text_markers":matched_terms,"error":row["error"]},"robots_txt_http_status":robots_http_status,"robots_allowed":robots_allowed,"population_count":1,"affected_count":1 if outcome=="possible_soft_404" else 0,"affected_percent_of_probe_only":100.0 if outcome=="possible_soft_404" else 0.0,"suspected_owner":"WordPress/server route handling or storefront not-found rendering; causal owner unverified","confidence":"high for captured HTTP and content signals; low for soft-404 classification from a keyword heuristic","google_url_inspection_status":"not_tested; Search Console may classify soft 404 differently","verified_googlebot_access_log_status":"not_tested; request used the audit User-Agent","outstanding_verification":["review the captured error-page content and route handling","use Search Console URL Inspection for Google's soft-404 classification"]}

def react_route_regex(pattern):
    """Translate the active React Router path syntax needed for inventory matching."""
    if pattern=="/": return re.compile(r"^/$")
    output=""
    for segment in pattern.split("/")[1:]:
        if segment.endswith("?") and segment.startswith(":"):
            output+="(?:/[^/]+)?"
        elif segment.startswith(":"):
            output+="/[^/]+"
        elif segment=="*":
            output+="(?:/.*)?"
        else:
            output+="/"+re.escape(segment)
    return re.compile("^"+output+"/?$")

def build_source_route_inventory(sitemap_rows, rendered_rows, out):
    """Reconcile observed sitemap/link URLs with active React and WP route sources."""
    repo=Path(__file__).resolve().parents[2]
    app_path=repo/"frontend/src/App.jsx"
    manifest_path=repo/"frontend/public/storefront-public-routes.json"
    repository_path=repo/"drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapUrlRepository.php"
    service_path=repo/"drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapService.php"
    app_source=app_path.read_text(encoding="utf-8")
    app_patterns=re.findall(r'<Route\s+path="([^"]+)"',app_source)
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    repository_source=repository_path.read_text(encoding="utf-8")
    static_block=re.search(r"public static function static_routes\(\): array \{\s*return \[(.*?)\n\s*\];",repository_source,re.S)
    static_patterns=re.findall(r"'([^']+)'\s*=>",static_block.group(1)) if static_block else []
    react_routes=[(pattern,react_route_regex(pattern)) for pattern in app_patterns]
    sitemap_by_path={route_identity(row["requested_url"]):row["requested_url"] for row in sitemap_rows}
    unmatched=[]; matched_patterns=Counter()
    for path,url in sitemap_by_path.items():
        matching=[pattern for pattern,rx in react_routes if rx.match(path)]
        if not matching: unmatched.append(url)
        else: matched_patterns[matching[0]]+=1
    site_host=urllib.parse.urlsplit(sitemap_rows[0]["requested_url"]).netloc.lower() if sitemap_rows else ""
    raw_targets=Counter()
    raw_href_edges=set()
    for source in sitemap_rows:
        source_targets=set()
        for href in source.get("internal_links",[]):
            parsed=urllib.parse.urlsplit(href)
            if parsed.netloc.lower() in {site_host,"www."+site_host}:
                source_targets.add(route_identity(href)); raw_href_edges.add((route_identity(source["requested_url"]),href))
        raw_targets.update(source_targets)
    rendered_source_ids={
        route_identity(source.get("url") or source.get("requested_url"))
        for source in rendered_rows
        if (source.get("url") or source.get("requested_url"))
        and has_complete_rendered_link_snapshot(source)
        and route_identity(source.get("url") or source.get("requested_url")) in sitemap_by_path
    }
    rendered_coverage_complete=set(sitemap_by_path).issubset(rendered_source_ids)
    rendered_targets=Counter()
    rendered_href_edges=set()
    for source in rendered_rows:
        source_url=source.get("url") or source.get("requested_url")
        if not source_url or not has_complete_rendered_link_snapshot(source) or route_identity(source_url) not in sitemap_by_path: continue
        source_targets=set()
        for link in source.get("links",source.get("hrefs",[])):
            href=link.get("href") if isinstance(link,dict) else link
            if isinstance(href,str) and urllib.parse.urlsplit(href).netloc.lower() in {site_host,"www."+site_host}:
                source_targets.add(route_identity(href)); rendered_href_edges.add((route_identity(source_url),href))
        rendered_targets.update(source_targets)
    out_of_sitemap=sorted(path for path in rendered_targets if path not in sitemap_by_path)
    route_family_counts=Counter(route_type(row["requested_url"]) for row in sitemap_rows)
    source_file_owners={
        "frontend/src/App.jsx":"React route declarations",
        "frontend/src/utils/catalogUrlState.js":"React brand URL identity and catalog URL generation",
        "frontend/src/components/schematics/ToolSelector.jsx":"React schematic tool-card navigation",
        "frontend/src/components/selectors/SelectorCards.jsx":"Shared React selector anchor/button semantics",
        "frontend/src/components/catalog/ProductsCategorySelector.jsx":"React catalog category/brand selector composition",
        "frontend/src/components/product/ProductDetailHeader.jsx":"React product-to-brand relationship links",
        "drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php":"DTB server route rendering and public relationship anchors",
        "drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapUrlRepository.php":"DTB sitemap route population",
        "drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapService.php":"WordPress sitemap service integration",
        "drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Services/BrandNormalizer.php":"DTB catalog brand identity-to-slug normalization",
        "drywalltoolbox/wp/wp-content/mu-plugins/dtb-marketing/Seo/ProductSeoController.php":"DTB product SEO metadata policy",
        ".htaccess":"Repository-root Apache rewrite snapshot; active deployment mapping must be verified",
        "drywalltoolbox/.htaccess":"Tracked WordPress deployment Apache rewrite snapshot; active deployment mapping must be verified",
    }
    source_file_inventory=[]
    for relative,owner in source_file_owners.items():
        path=repo/relative
        source_file_inventory.append({"path":relative,"owner_or_concern":owner,"status":"available_in_checkout" if path.is_file() else "not_tested_missing_checkout_file","sha256":hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None,"runtime_deployment_verified":False})
    data={"created_at_utc":now(),"scope":"Current repository route-source snapshot reconciled against captured sitemap and rendered-anchor evidence; rendered source coverage is explicit, and this does not enumerate external links or prove every historical/public URL.","sources":{str(path.relative_to(repo)):hashlib.sha256(path.read_bytes()).hexdigest() for path in (app_path,manifest_path,repository_path,service_path)},"react_router":{"path_patterns":app_patterns,"pattern_count":len(app_patterns),"sitemap_unique_paths_matched":len(sitemap_by_path)-len(unmatched),"sitemap_unique_paths_unmatched_count":len(unmatched),"unmatched_urls":unmatched,"sitemap_paths_per_matched_pattern":dict(matched_patterns)},"server_rendered_route_manifest":{"version":manifest.get("version"),"path_count":len(manifest.get("routes",{})),"paths":sorted(manifest.get("routes",{}))},"wordpress_sitemap_source":{"static_route_paths":static_patterns,"dynamic_families":[{"pattern":"/products/{product-slug}","owner":"published WooCommerce product query","source":"SitemapUrlRepository::product_urls"},{"pattern":"/category/{term-slug}","owner":"published product_cat taxonomy terms","source":"SitemapUrlRepository::taxonomy_urls"},{"pattern":"/products/brands/{brand-slug}","owner":"published brand taxonomy terms","source":"SitemapUrlRepository::taxonomy_urls"},{"pattern":"/help/guides/{guide-slug}","owner":"published, eligible dtb_guide records","source":"SitemapUrlRepository::guide_urls"},{"pattern":"/parts/schematics/{brand}/{tool}","owner":"public schematic projection, gated by detail-route capability","source":"SitemapUrlRepository::public_schematic_urls"}],"parts_brand_sitemap_pages":0,"parts_brand_policy_source":"SitemapUrlRepository::parts_brand_pages explicitly returns 0; these rendered routes remain outside the sitemap."},"observed_sitemap":{"url_count":len(sitemap_rows),"route_type_counts":dict(route_family_counts)},"internal_link_inventory":{"rendered_source_population":{"sitemap_sources_observed":len(rendered_source_ids),"sitemap_source_total":len(sitemap_by_path),"coverage_percent":round(100*len(rendered_source_ids)/len(sitemap_by_path),2) if sitemap_by_path else None,"complete":rendered_coverage_complete,"status":"complete" if rendered_coverage_complete else "partial; absent source pages are not tested"},"settled_source_pages":len(rendered_rows),"unique_rendered_internal_anchor_edges":len(rendered_href_edges),"unique_rendered_source_to_route_edges":sum(rendered_targets.values()),"unique_raw_internal_anchor_edges":len(raw_href_edges),"unique_raw_source_to_route_edges":sum(raw_targets.values()),"unique_rendered_internal_path_destinations":len(rendered_targets),"rendered_sitemap_routes_with_incoming_anchor":sum(1 for p in sitemap_by_path if rendered_targets[p]>0) if rendered_coverage_complete else None,"rendered_sitemap_routes_with_incoming_anchor_observed":sum(1 for p in sitemap_by_path if rendered_targets[p]>0),"rendered_sitemap_routes_without_incoming_anchor":sum(1 for p in sitemap_by_path if rendered_targets[p]==0) if rendered_coverage_complete else None,"unique_rendered_internal_destinations_outside_sitemap":len(out_of_sitemap),"out_of_sitemap_destinations":[{"path":p,"incoming_rendered_anchor_count":rendered_targets[p],"raw_html_incoming_anchor_count":raw_targets[p],"react_route_patterns":[pattern for pattern,rx in react_routes if rx.match(p)]} for p in out_of_sitemap]},"interpretation":"Anchor edge counts deduplicate identical hrefs per source page; route edge counts also collapse query variants to a path. A path's presence in React Router or the public route manifest is not an indexing decision. Sitemap eligibility comes from the active WordPress sitemap projection; noindex/session policy is a separate route-level check. Missing rendered source pages are not treated as pages with zero links."}
    data["source_file_inventory"]=source_file_inventory
    data["architectural_layer_map"]={
        "siteground_infrastructure":{"status":"partially_observed_external_probes_only","local_probe":"DNS system resolver and verified TLS handshakes","not_tested":"SiteGround firewall/WAF rules, per-request cache decisions, and off-webroot access logs"},
        "apache_htaccess":{"status":"checkout_source_snapshots_recorded","runtime_status":"not_tested_deployed_file_readback required to establish active rules","evidence_source_paths":[".htaccess","drywalltoolbox/.htaccess"]},
        "wordpress":{"status":"source_reconciled","evidence_source_paths":["drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapUrlRepository.php","drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/SitemapService.php"],"runtime_gaps":"live permalink/plugin composition may differ from checkout"},
        "dtb_mu_plugins":{"status":"owning_source_files_hashed_in_checkout","evidence_source_paths":["drywalltoolbox/wp/wp-content/mu-plugins/dtb-platform/Seo/StorefrontRouteRenderer.php","drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/Services/BrandNormalizer.php","drywalltoolbox/wp/wp-content/mu-plugins/dtb-marketing/Seo/ProductSeoController.php"],"runtime_gaps":"deployed source equivalence must be verified per confirmed defect"},
        "react_storefront":{"status":"route_and_link_source_snapshot_recorded","evidence_source_paths":["frontend/src/App.jsx","frontend/src/utils/catalogUrlState.js","frontend/src/components/schematics/ToolSelector.jsx","frontend/src/components/selectors/SelectorCards.jsx","frontend/src/components/catalog/ProductsCategorySelector.jsx","frontend/src/components/product/ProductDetailHeader.jsx"]},
        "woocommerce_catalog":{"status":"runtime_identity_not_tested_by_local_source_inventory","owner":"WooCommerce runtime product and taxonomy records; use live catalog readback for URL identity and visibility"},
        "google_search":{"status":"performance_data_is_not_index_verdict","evidence":"URL Inspection and verified access-log evidence are joined separately; missing evidence remains not_tested"}
    }
    target=out/"route-inventory-source-reconciliation.json"
    target.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")
    return data

def read_jsonl(path):
    rows=[]
    with path.open(encoding="utf-8-sig") as stream:
        for number,line in enumerate(stream,1):
            if not line.strip(): continue
            try: rows.append(json.loads(line))
            except Exception as exc: raise ValueError(f"{path}:{number}: invalid JSON: {exc}") from exc
    return rows

def has_complete_rendered_link_snapshot(row):
    """Require a ready page and an explicit captured anchor list for graph coverage."""
    links=row.get("links",row.get("hrefs"))
    if not isinstance(links,list): return False
    if row.get("route_content_ready") is False: return False
    if row.get("rendered_dom_status") in {"tested_but_not_ready","not_tested","not_tested_missing_rendered_source_capture"}: return False
    return True

def load_gsc_performance(path):
    """Load page-performance rows from JSON or a Search Console performance ZIP."""
    if path.suffix.lower()==".zip":
        try:
            with zipfile.ZipFile(path) as archive:
                name=next((item for item in archive.namelist() if item.lower().endswith("pages.csv")),None)
                if not name: raise ValueError(f"{path}: ZIP has no Pages.csv")
                rows=list(csv.DictReader(io.StringIO(archive.read(name).decode("utf-8-sig",errors="replace"))))
                filters=list(csv.DictReader(io.StringIO(archive.read(next((item for item in archive.namelist() if item.lower().endswith("filters.csv")),"")).decode("utf-8-sig",errors="replace")))) if any(item.lower().endswith("filters.csv") for item in archive.namelist()) else []
        except (OSError,zipfile.BadZipFile) as exc: raise ValueError(f"{path}: invalid Search Console performance ZIP: {exc}") from exc
        normalized=[]
        for row in rows:
            url=row.get("Top pages") or row.get("Page") or row.get("URL")
            if not url: continue
            normalized.append({"keys":[url],"clicks":int(row.get("Clicks") or 0),"impressions":int(row.get("Impressions") or 0),"ctr":parse_gsc_percent(row.get("CTR")),"position":parse_gsc_number(row.get("Position"))})
        return {"rows":normalized,"start_date":None,"end_date":None,"captured_at_utc":None,"report_date":path.stem[-10:],"export_format":"search_console_performance_zip","archive":path.name,"member":"Pages.csv","filters":{row.get("Filter"):row.get("Value") for row in filters}}
    try:
        payload=json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        raise ValueError(f"{path}: unable to read Google Search Console performance JSON: {exc}") from exc
    if not isinstance(payload,dict): raise ValueError(f"{path}: expected a JSON object")
    nested=payload.get("performance")
    if isinstance(nested,dict) and isinstance(nested.get("rows"),list):
        query=payload.get("query") if isinstance(payload.get("query"),dict) else {}
        return {**payload,"rows":nested["rows"],"start_date":payload.get("start_date") or query.get("start_date"),"end_date":payload.get("end_date") or query.get("end_date"),"captured_at_utc":payload.get("captured_at_utc") or payload.get("captured_at")}
    rows=payload.get("rows")
    if not isinstance(rows,list): raise ValueError(f"{path}: expected `rows` or `performance.rows` as an array")
    return payload

def parse_gsc_number(value):
    try: return float(str(value).strip()) if value not in (None,"") else None
    except ValueError: return None

def parse_gsc_percent(value):
    if value in (None,""): return None
    raw=str(value).strip()
    try: return float(raw[:-1])/100 if raw.endswith("%") else float(raw)
    except ValueError: return None

def load_gsc_coverage(drilldown_path,summary_path):
    """Parse Search Console Coverage ZIPs without treating export dates as crawl times."""
    if not drilldown_path and not summary_path: return None,{}
    result={"report_date":"2026-12-14","captured_at_utc":None,"timestamp_note":"The export filenames provide a report date but no time-of-day timestamp.","sitemap_property":None,"issue_counts":{},"drilldown_issue":None,"urls":{}}
    sources={}
    def members(path):
        with zipfile.ZipFile(path) as archive:
            return {Path(name).name:archive.read(name) for name in archive.namelist() if name.lower().endswith(".csv")}
    if summary_path:
        try: data=members(summary_path)
        except (OSError,zipfile.BadZipFile) as exc: raise ValueError(f"{summary_path}: invalid Search Console coverage ZIP: {exc}") from exc
        sources["coverage_summary"]={"archive":summary_path.name,"sha256":hashlib.sha256(summary_path.read_bytes()).hexdigest()}
        metadata=list(csv.DictReader(io.StringIO(data.get("Metadata.csv",b"").decode("utf-8-sig",errors="replace"))))
        result["sitemap_property"]=next((row.get("Value") for row in metadata if row.get("Property")=="Sitemap"),None)
        for member in ("Critical issues.csv","Non-critical issues.csv"):
            for row in csv.DictReader(io.StringIO(data.get(member,b"").decode("utf-8-sig",errors="replace"))):
                reason=(row.get("Reason") or "").replace("\ufffd","").replace("\u2018","").replace("\u2019","").strip()
                try: count=int(row.get("Pages") or 0)
                except ValueError: count=0
                result["issue_counts"][reason]={"pages":count,"source":row.get("Source"),"validation":row.get("Validation"),"severity_file":member}
    if drilldown_path:
        try: data=members(drilldown_path)
        except (OSError,zipfile.BadZipFile) as exc: raise ValueError(f"{drilldown_path}: invalid Search Console drilldown ZIP: {exc}") from exc
        sources["coverage_drilldown"]={"archive":drilldown_path.name,"sha256":hashlib.sha256(drilldown_path.read_bytes()).hexdigest()}
        metadata=list(csv.DictReader(io.StringIO(data.get("Metadata.csv",b"").decode("utf-8-sig",errors="replace"))))
        result["drilldown_issue"]=next((row.get("Value") for row in metadata if row.get("Property")=="Issue"),None)
        for row in csv.DictReader(io.StringIO(data.get("Table.csv",b"").decode("utf-8-sig",errors="replace"))):
            url=row.get("URL")
            if not url: continue
            result["urls"][route_identity(url)]={"url":url,"coverage_status":result["drilldown_issue"],"last_crawled_report_value":row.get("Last crawled"),"last_crawled_interpretation":"Google Search Console export sentinel 1969-12-31; no crawl timestamp is available in this row" if row.get("Last crawled")=="1969-12-31" else "reported by Search Console"}
    result["sources"]=sources
    return result,result["urls"]

APACHE_ACCESS_RE=re.compile(r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>\S+) (?P<target>\S+) (?P<protocol>[^\"]+)" (?P<status>\d{3}) (?P<size>\S+)(?: "(?P<referer>[^\"]*)" "(?P<ua>[^\"]*)")?.*$')
GOOGLE_COMMON_CRAWLERS_RANGES="https://developers.google.com/static/crawling/ipranges/common-crawlers.json"

def read_inspection_evidence(path):
    """Read URL Inspection JSONL and normalize the Search Console API fields."""
    if path is None: return {}
    output={}
    for number,row in enumerate(read_jsonl(path),1):
        url=row.get("inspection_url") or row.get("url") or row.get("inspected_url")
        if not isinstance(url,str) or not urllib.parse.urlsplit(url).netloc:
            raise ValueError(f"{path}:{number}: missing fully qualified inspection_url/url")
        result=row.get("inspectionResult") or row.get("inspection_result") or row.get("result") or row
        request_error=row.get("error") or row.get("tool_error")
        if isinstance(result,dict) and isinstance(result.get("content"),list):
            # MCP wrappers may preserve the API payload as JSON text in content.
            parsed=[]; content_errors=[]
            for item in result["content"]:
                if isinstance(item,dict) and isinstance(item.get("text"),str):
                    try: parsed.append(json.loads(item["text"]))
                    except Exception:
                        if re.search(r"\b(error|refused|not own|permission)\b",item["text"],re.I): content_errors.append(item["text"])
            parsed_result=next((item for item in parsed if isinstance(item,dict)),None)
            if parsed_result is not None: result=parsed_result
            elif content_errors: request_error=request_error or " | ".join(content_errors)
            else: result={}
        index=result.get("indexStatusResult",result.get("index_status_result",{})) if isinstance(result,dict) else {}
        if not isinstance(index,dict): index={}
        has_index_fields=any(index.get(key) is not None for key in ("verdict","coverageState","coverage_state","robotsTxtState","robots_txt_state","indexingState","indexing_state","pageFetchState","page_fetch_state","lastCrawlTime","last_crawl_time","googleCanonical","google_canonical","userCanonical","user_canonical"))
        record={"inspection_url":url,"observed_at_utc":row.get("observed_at_utc") or row.get("inspected_at_utc") or row.get("timestamp_utc"),"status":"request_refused" if request_error else ("observed" if has_index_fields else "not_tested_incomplete_response"),"request_error":request_error,"verdict":index.get("verdict"),"coverage_state":index.get("coverageState",index.get("coverage_state")),"robots_txt_state":index.get("robotsTxtState",index.get("robots_txt_state")),"indexing_state":index.get("indexingState",index.get("indexing_state")),"page_fetch_state":index.get("pageFetchState",index.get("page_fetch_state")),"last_crawl_time":index.get("lastCrawlTime",index.get("last_crawl_time")),"google_canonical":index.get("googleCanonical",index.get("google_canonical")),"user_canonical":index.get("userCanonical",index.get("user_canonical")),"inspection_result_link":result.get("inspectionResultLink",result.get("inspection_result_link")) if isinstance(result,dict) else None}
        if not record["observed_at_utc"]: raise ValueError(f"{path}:{number}: missing inspection observation timestamp")
        output.setdefault(route_identity(url),[]).append(record)
    return output

def google_crawler_networks(path, out):
    """Load a provenance-preserved Google common crawler IP range document."""
    if path:
        payload=json.loads(path.read_text(encoding="utf-8")); source=str(path)
    else:
        req=urllib.request.Request(GOOGLE_COMMON_CRAWLERS_RANGES,headers={"User-Agent":UA,"Accept":"application/json"})
        with urllib.request.urlopen(req,timeout=TIMEOUT) as response: body=response.read(2_000_000)
        payload=json.loads(body.decode("utf-8")); out.mkdir(parents=True,exist_ok=True)
        path=out/"google-common-crawlers-ip-ranges.json"; path.write_bytes(body); source=GOOGLE_COMMON_CRAWLERS_RANGES
    prefixes=payload.get("prefixes",[])
    networks=[]
    for item in prefixes:
        cidr=item.get("ipv4Prefix") or item.get("ipv6Prefix")
        if cidr:
            try: networks.append(ipaddress.ip_network(cidr))
            except ValueError: continue
    if not networks: raise ValueError("Google common crawler IP range document contains no valid CIDR prefixes")
    return networks,{"source":source,"creation_time":payload.get("creationTime"),"fetched_at_utc":now() if not str(source).startswith("http") else None,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"prefix_count":len(networks)}

def parse_access_log(path, host, networks):
    """Parse Apache/Nginx combined or normalized JSONL; never trust UA alone."""
    if path.stat().st_size>500_000_000: raise ValueError(f"{path}: access log exceeds the 500 MB processing bound; split by time window")
    events=[]; parse_failures=0; non_googlebot_rows=0; parsed_rows=0; out_of_scope_rows=0
    is_jsonl=path.suffix.lower()==".jsonl"
    with path.open(encoding="utf-8",errors="replace") as stream:
      for number,line in enumerate(stream,1):
        if len(line)>65536: parse_failures+=1; continue
        if is_jsonl:
            try:
                item=json.loads(line)
                data={"ip":item.get("client_ip") or item.get("remote_addr"),"time":item.get("timestamp_utc") or item.get("timestamp"),"method":item.get("method") or "GET","target":item.get("request_url") or item.get("url") or item.get("request_target"),"status":str(item.get("status","")),"ua":item.get("user_agent") or item.get("http_user_agent") or "","size":str(item.get("bytes","-")),"cache_status":item.get("cache_status") or item.get("upstream_cache_status")}
                if not all(data.get(key) for key in ("ip","time","target","status")): raise ValueError("required access-log field missing")
                int(data["status"])
            except Exception: parse_failures+=1; continue
        else:
            match=APACHE_ACCESS_RE.match(line)
            if not match: parse_failures+=1; continue
            data=match.groupdict(); data["cache_status"]=None
        parsed_rows+=1; ua=data.get("ua") or ""
        try: address=ipaddress.ip_address(data["ip"])
        except ValueError: parse_failures+=1; continue
        in_google_ranges=any(address.version==network.version and address in network for network in networks)
        is_googlebot=in_google_ranges and bool(re.search(r"googlebot",ua,re.I))
        if not is_googlebot:
            non_googlebot_rows+=1; continue
        try:
            try: parsed_time=dt.datetime.strptime(data["time"],"%d/%b/%Y:%H:%M:%S %z")
            except ValueError: parsed_time=dt.datetime.fromisoformat(data["time"].replace("Z","+00:00"))
            if parsed_time.tzinfo is None: raise ValueError("timestamp lacks timezone")
            timestamp=parsed_time.astimezone(dt.timezone.utc).isoformat(timespec="seconds")
        except ValueError: parse_failures+=1; continue
        target=data["target"]
        if target.startswith(("http://","https://")): request_url=target
        elif target.startswith("/"): request_url=urllib.parse.urlunsplit(("https",host,target,"",""))
        else: parse_failures+=1; continue
        request_host=urllib.parse.urlsplit(request_url).netloc.lower()
        if request_host not in {host.lower(),("www."+host).lower()}:
            out_of_scope_rows+=1; continue
        status=int(data["status"])
        parsed_request=urllib.parse.urlsplit(request_url)
        query=[]
        for key,value in urllib.parse.parse_qsl(parsed_request.query,keep_blank_values=True):
            if re.search(r"token|session|nonce|secret|password|auth|email|customer|order|coupon|signature",key,re.I): value="[REDACTED]"
            query.append((key,value))
        request_url=urllib.parse.urlunsplit((parsed_request.scheme,parsed_request.netloc,parsed_request.path,urllib.parse.urlencode(query),""))
        events.append({"request_url":request_url,"route_identity":route_identity(request_url),"timestamp_utc":timestamp,"status":status,"method":data["method"],"user_agent":ua,"verified_client_ip":data["ip"],"verification":"source IP matched Google's published common-crawler CIDR and user-agent identified Googlebot","bytes":None if data["size"]=="-" else int(data["size"]),"cache_status":data.get("cache_status")})
    return events,{"status":"supplied","input_file":str(path),"format":"normalized_jsonl" if is_jsonl else "apache_or_nginx_combined","parsed_rows":parsed_rows,"parsed_googlebot_events":len(events),"non_googlebot_or_unverified_rows_excluded":non_googlebot_rows,"out_of_scope_host_rows_excluded":out_of_scope_rows,"parse_failures":parse_failures,"classification":"Google common-crawler CIDR match AND Googlebot user-agent match; this identifies Search Googlebot-labelled requests within Google's common-crawler networks"}

def build_systemic_findings(records, rendered_coverage_complete, access_log_summary, gsc_coverage=None):
    """Build reviewable cross-surface signals with URL-level evidence references."""
    population=len(records)
    def evidence(row, expected):
        observed=row.get("observed",{}); discovery=row.get("discovery",{})
        return {
            "url":row["url"],"observed_at_utc":observed.get("http_timestamp_utc"),"expected_behavior":expected,
            "observed_behavior":{
                "http_status":observed.get("http_status"),"final_url":observed.get("final_url"),
                "redirect_chain":observed.get("redirect_chain",[]),"response_headers":observed.get("response_headers",{}),
                "robots_txt_http_status":observed.get("robots_txt_http_status"),"robots_allowed_audit_ua":observed.get("robots_allowed_audit_ua"),
                "declared_canonical":observed.get("canonical"),"canonical_matches_requested":observed.get("canonical_matches_requested"),
                "meta_robots":observed.get("meta_robots"),"x_robots_tag":observed.get("x_robots_tag"),
                "title":observed.get("raw_html_title"),"h1":observed.get("raw_html_h1"),
                "raw_text_chars":observed.get("raw_text_chars"),"raw_text_sample":observed.get("raw_text_sample"),
                "raw_html_excerpt":(observed.get("raw_html_excerpt") or "")[:2000],"raw_html_sha256":observed.get("raw_html_sha256"),
                "rendered_dom":{
                    "capture_status":observed.get("rendered_dom_capture_status"),"observed_at_utc":observed.get("rendered_timestamp_utc"),
                    "http_status":observed.get("rendered_status"),"response_headers":observed.get("rendered_response_headers",{}),
                    "final_url":observed.get("rendered_final_url"),"title":observed.get("rendered_title"),
                    "canonical":observed.get("rendered_canonical"),"meta_robots":observed.get("rendered_meta_robots"),
                    "h1":observed.get("rendered_h1"),"text_chars":observed.get("rendered_text_chars"),
                    "text_excerpt":observed.get("rendered_text_excerpt"),"anchor_count":observed.get("rendered_anchor_count"),
                    "anchor_examples":observed.get("rendered_anchor_examples",[]),"route_content_ready":observed.get("rendered_route_content_ready"),
                    "page_errors":observed.get("rendered_page_errors"),"console_errors":observed.get("rendered_console_errors"),
                    "failed_requests":observed.get("rendered_failed_requests"),"http_error_responses":observed.get("rendered_http_error_responses")
                },
                "discovery":{"raw_incoming_anchor_count":discovery.get("raw_html_incoming_anchor_count_from_sitemap_pages"),
                    "rendered_incoming_anchor_count":discovery.get("rendered_dom_incoming_anchor_count_from_sitemap_pages"),
                    "rendered_link_evidence_status":discovery.get("rendered_dom_incoming_anchor_evidence_status"),
                    "rendered_source_examples":discovery.get("rendered_dom_source_examples",[])},
                "gsc_page_performance":row.get("gsc_page_performance"),
                "gsc_indexing_coverage":row.get("gsc_indexing_coverage",{"status":"not_tested; no Coverage report supplied"}),
                "gsc_url_inspection":row.get("gsc_url_inspection"),
                "verified_googlebot_access_logs":row.get("verified_googlebot_access_logs")
            },
            "evidence_files":{"per_url_correlation":"url-correlation.jsonl","raw_html":"input URL-evidence JSONL","rendered_dom":"input rendered-link JSONL"}
        }
    def finding(pattern, affected, expected, observed, owner, confidence, verification, severity="investigate", status=None, denominator=None):
        denominator=population if denominator is None else denominator
        count=len(affected) if not (status or "").startswith("not_tested") else None
        return {
            "pattern":pattern,"status":status or ("observed" if affected else "no_matching_observation"),
            "classification":"diagnostic_signal; causal impact is not established","severity":severity,
            "affected_url_count":count,"population_count":denominator,
            "affected_percent":round(100*count/denominator,2) if count is not None and denominator else None,
            "expected_behavior":expected,"observed_behavior":observed,"affected_urls":[row["url"] for row in affected],
            "url_observations":[evidence(row,expected) for row in affected],"suspected_architectural_owner":owner,
            "confidence":confidence,"outstanding_verification":verification
        }

    findings=[]
    http_bad=[r for r in records if r["observed"].get("http_status") is None or int(r["observed"].get("http_status",0))>=400]
    findings.append(finding("sitemap_url_http_error",http_bad,
        "Every sitemap URL should return a successful response or a deliberate canonical redirect.",
        "One or more sitemap fetches failed or returned HTTP 4xx/5xx.","SiteGround/edge, Apache rewrite, WordPress route, or owning DTB route handler",
        "high for captured response; causal layer requires trace","Correlate the failed URL with current origin/server logs and the active route handler.","high"))
    robots_bad=[r for r in records if r["observed"].get("robots_allowed_audit_ua") is False]
    findings.append(finding("sitemap_url_disallowed_by_robots",robots_bad,
        "A public sitemap URL should be crawlable unless its exclusion is an intentional policy.",
        "The fetched robots policy disallows one or more sitemap URLs to the audit User-Agent.","robots.txt/hosting crawl policy owner",
        "high for the captured robots policy; Googlebot policy is not established by another User-Agent string","Verify the exact Googlebot product token policy and the route's intended public/indexing policy.","high"))
    noindex=[r for r in records if r["observed"].get("noindex") is True]
    findings.append(finding("sitemap_url_has_noindex_signal",noindex,
        "A sitemap-listed route should have an intentional and consistent sitemap/indexing policy.",
        "The HTTP response contains a noindex directive; this is a policy conflict candidate, not automatically a defect.","WordPress/DTB SEO policy and sitemap projection owner",
        "high for the observed directive; whether it is erroneous depends on route policy","Confirm route eligibility and why the URL is included in the sitemap.","review"))
    if gsc_coverage:
        coverage_urls=gsc_coverage.get("urls",{})
        records_by_identity={r["route_identity"]:r for r in records}
        matched=[r for r in records if r["route_identity"] in coverage_urls]
        issue=gsc_coverage.get("drilldown_issue") or ""
        expected_count=gsc_coverage.get("issue_counts",{}).get(issue,{}).get("pages")
        coverage_observations=[]
        for identity,item in sorted(coverage_urls.items()):
            route=records_by_identity.get(identity)
            coverage_observations.append({"url":item["url"],"observed_at_utc":None,"report_date":gsc_coverage.get("report_date"),"timestamp_note":gsc_coverage.get("timestamp_note"),"gsc_indexing_coverage":item,"http_observation":route.get("observed") if route else {"status":"not_tested_not_in_current_sitemap_crawl"},"rendered_dom_observation":route.get("rendered_dom") if route else {"status":"not_tested_not_in_current_rendered_capture"},"discovery_observation":route.get("discovery") if route else {"status":"not_tested_not_in_current_sitemap_population"},"gsc_page_performance":route.get("gsc_page_performance") if route else {"status":"not_joined_to_sitemap_page-performance-cohort"},"outstanding_verification":"Run URL Inspection for this URL to obtain current verdict, last crawl, crawl/indexing allowed, and selected canonical."})
        findings.append({"pattern":"gsc_discovered_currently_not_indexed","status":"observed","classification":"Google Search Console reported indexing state; cause is not established","severity":"high","affected_url_count":len(coverage_urls),"population_count":len(coverage_urls),"affected_percent":100.0 if coverage_urls else None,"expected_behavior":"A discovered URL may be crawled and evaluated for indexing; this issue label alone does not identify a technical defect.","observed_behavior":f"The supplied Search Console drilldown lists {len(coverage_urls)} URLs as {issue!r}; the export filename gives report date {gsc_coverage.get('report_date')} but no export time.","affected_urls":sorted(item["url"] for item in coverage_urls.values()),"url_observations":coverage_observations,"drilldown_url_count":len(coverage_urls),"matched_sitemap_url_count":len(matched),"matched_sitemap_population":population,"matched_sitemap_percent":round(100*len(matched)/population,2) if population else None,"unmatched_drilldown_url_count":len(coverage_urls)-len(matched),"coverage_summary_expected_count":expected_count,"suspected_architectural_owner":"undetermined; inspect canonical, page quality, discovery, rendering, and crawl evidence before assigning ownership","confidence":"high that the supplied export lists these URLs in this issue; low about current state or cause because the report is dated and has no per-row inspection timestamp","outstanding_verification":"Capture current URL Inspection evidence and verified Googlebot logs for affected URLs; reconcile the report date against the latest report."})
    canonical_bad=[r for r in records if r["observed"].get("http_status")==200 and r["observed"].get("canonical_matches_requested") is False]
    findings.append(finding("sitemap_url_declared_canonical_mismatch",canonical_bad,
        "An indexable sitemap URL should declare its intended canonical identity.",
        "The response canonical differs from the requested sitemap URL after the collector's trailing-slash normalization.","DTB canonicalization, WordPress SEO, and route identity owners",
        "high for declared-versus-requested value; Google-selected canonical is not established","Inspect route-aware canonical policy and obtain URL Inspection's Google-selected canonical.","high"))
    short_raw=[r for r in records if r["observed"].get("http_status")==200 and isinstance(r["observed"].get("raw_text_chars"),int) and r["observed"]["raw_text_chars"]<120]
    findings.append(finding("sitemap_route_very_short_raw_html",short_raw,
        "A public route expected to contain useful page content should deliver meaningful server HTML or be intentionally rendering-dependent.",
        "The extracted server HTML contains fewer than 120 visible text characters; the threshold is a triage heuristic.","WordPress/server-rendered route-content owner",
        "high for measured raw text; low for content-quality or Google impact","Review the URL-specific raw HTML and compare with the rendered DOM and Google URL Inspection.","review"))
    hashes=Counter(r["observed"].get("raw_html_sha256") for r in records if r["observed"].get("http_status")==200 and r["observed"].get("raw_html_sha256"))
    duplicate_hashes={fingerprint for fingerprint,count in hashes.items() if count>1}
    duplicate_html=[r for r in records if r["observed"].get("raw_html_sha256") in duplicate_hashes]
    findings.append(finding("distinct_sitemap_routes_have_identical_raw_html",duplicate_html,
        "Distinct public routes should deliver route-appropriate server HTML; exact body identity merits review as a possible shared fallback.",
        f"{len(duplicate_hashes)} exact response-body hash group(s) affect {len(duplicate_html)} captured sitemap URL(s). Exact identity is a signal, not proof of a rendering defect.","WordPress server rendering, route-content output, and hosting cache variation",
        "high for byte identity and URL count; low for causal explanation","Compare route-aware raw HTML, cache variation, rendered DOM, and source/runtime composition.","review"))
    raw_render_gap=[r for r in records if isinstance(r["observed"].get("raw_text_chars"),int) and r["observed"]["raw_text_chars"]<120 and isinstance(r["observed"].get("rendered_text_chars"),int) and r["observed"]["rendered_text_chars"]>=200 and r["observed"].get("rendered_route_content_ready") is True]
    findings.append(finding("server_html_depends_on_javascript_for_content",raw_render_gap,
        "Important route content should be present in server HTML or have a deliberate, tested rendering path.",
        "Raw HTML is very short while the ready rendered DOM contains substantive text; this indicates rendering dependence, not a Google rendering failure by itself.","React rendering/hydration and WordPress server-render fallback owners",
        "high for paired local captures; Google rendering and indexing impact remain unverified","Verify Google URL Inspection rendered output and correlate Googlebot fetches with response/cache logs.","review"))
    render_not_ready=[r for r in records if r["observed"].get("rendered_dom_capture_status")=="observed_without_complete_anchor_snapshot" and (r["observed"].get("rendered_route_content_ready") is False or (isinstance(r["observed"].get("rendered_status"),int) and r["observed"].get("rendered_status")>=400))]
    rendered_population=sum(1 for r in records if r["observed"].get("rendered_dom_capture_status")!="not_tested_missing_rendered_source_capture")
    findings.append(finding("rendered_route_not_ready_or_http_error",render_not_ready,
        "A rendered public route should mount and expose its route content without fatal page errors.",
        "The local browser capture was not ready or the navigation returned HTTP 4xx/5xx.","React route bootstrap/API dependencies, hosting/edge, or route content owner",
        "high for local browser observation; Google rendering and cause need separate verification","Review captured page/console/request errors and compare with verified Googlebot logs and URL Inspection.","high",denominator=rendered_population))
    if rendered_coverage_complete:
        no_rendered_inlinks=[r for r in records if r["discovery"].get("rendered_dom_incoming_anchor_count_from_sitemap_pages")==0]
        findings.append(finding("sitemap_route_without_rendered_incoming_anchor",no_rendered_inlinks,
            "Public sitemap routes should have an intentional discoverability path through crawlable internal anchors or another verified discovery mechanism.",
            "No incoming `<a href>` was found in the complete captured rendered DOM population; sitemap membership remains a separate discovery signal.","React internal-link architecture and owning route/component",
            "high for the captured rendered graph; Google discovery impact remains unverified","Check Search Console URL Inspection, sitemap processing, and actual Googlebot requests.","medium"))
        rendered_only_inlinks=[r for r in records if r["discovery"].get("raw_html_incoming_anchor_count_from_sitemap_pages")==0 and r["discovery"].get("rendered_dom_incoming_anchor_count_from_sitemap_pages",0)>0]
        findings.append(finding("sitemap_route_linked_only_after_javascript_render",rendered_only_inlinks,
            "Public sitemap routes should have a discoverability path that does not depend solely on client-side rendering where crawl resilience is required.",
            "The route has no incoming raw-HTML anchor from captured sitemap pages but has one or more rendered-DOM anchors. This is a JavaScript-dependent discovery signal, not evidence Google failed to render it.","React internal-link rendering and WordPress server-rendered link output",
            "high for the captured raw-versus-rendered link graph; Google rendering/discovery impact unverified","Use Google URL Inspection rendered output and verified Googlebot request history to determine whether this affects discovery.","review"))
    else:
        findings.append(finding("sitemap_route_without_rendered_incoming_anchor",[],
            "Public sitemap routes should have an intentional discoverability path through crawlable internal anchors or another verified discovery mechanism.",
            "Rendered source coverage is incomplete or one or more captures lacked an explicit ready-page anchor array; zero-inlink counts are not computed.","React internal-link architecture and owning route/component",
            "not_tested because the rendered anchor graph is incomplete","Capture every sitemap source page with a ready rendered DOM and explicit anchor array.","not_tested",status="not_tested_incomplete_rendered_population"))
    no_perf=[r for r in records if r.get("gsc_page_performance",{}).get("status")=="no_page_dimension_row"]
    findings.append(finding("sitemap_url_without_gsc_page_performance_row",no_perf,
        "A page row appears in this Search Console report when the page has reportable performance during the selected period; this is not an indexing eligibility requirement.",
        "No page-dimension performance row was returned for the URL. This is a visibility signal only and is not an index verdict.","Google Search visibility/discovery; the responsible component is undetermined",
        "high that the row is absent; no confidence about indexing state or cause","Use URL Inspection and verified Googlebot access logs to distinguish discovery, crawl, rendering, canonical, and indexing states.","signal"))
    if rendered_coverage_complete:
        no_perf_no_links=[r for r in no_perf if r["discovery"].get("rendered_dom_incoming_anchor_count_from_sitemap_pages")==0]
        findings.append(finding("no_performance_row_and_no_rendered_incoming_anchor",no_perf_no_links,
            "URLs should have a verified discovery path; performance absence is not index evidence.",
            "The URL has no page-performance row and no incoming rendered anchor in the complete captured sitemap-source graph; this combination is a discovery hypothesis only.","React linking and sitemap/discovery architecture",
            "high for the measured signals; low for causal impact on Google visibility","Verify sitemap processing, Googlebot access, URL Inspection verdict, and selected canonical.","medium"))

    selected_canonical_conflicts=[]
    for r in records:
        declared=r["observed"].get("canonical")
        for inspection in r.get("gsc_url_inspection",{}).get("observations",[]):
            google=inspection.get("google_canonical")
            declared_parts=urllib.parse.urlsplit(declared or "")
            google_parts=urllib.parse.urlsplit(google or "")
            declared_key=(declared_parts.netloc.lower(),route_identity(declared)) if declared else None
            google_key=(google_parts.netloc.lower(),route_identity(google)) if google else None
            if inspection.get("status")=="observed" and declared and google and declared_key!=google_key:
                selected_canonical_conflicts.append(r); break
    findings.append(finding("google_selected_canonical_differs_from_declared",selected_canonical_conflicts,
        "Google's selected canonical should align with the page's declared canonical or have a documented consolidation reason.",
        "URL Inspection returned a Google-selected canonical whose route identity differs from the fetched page's declared canonical.","Google canonicalization signals plus WordPress/DTB canonical and route identity owners",
        "high only for successful URL Inspection observations and captured raw canonical; causal signals remain to be traced","Compare inspected rendered page, internal links, sitemap URL identity, redirects, and duplicate content.","high"))

    googlebot_errors=[]; verified_route_population=sum(1 for r in records if r.get("verified_googlebot_access_logs",{}).get("request_count",0)>0)
    for r in records:
        if any(int(event.get("status",0))>=400 for event in r.get("verified_googlebot_access_logs",{}).get("requests",[])):
            googlebot_errors.append(r)
    access_status=access_log_summary.get("status","")
    if access_status.startswith("not_tested"):
        findings.append(finding("verified_googlebot_request_http_error",[],
            "Verified Googlebot requests to public sitemap URLs should receive a successful response or intentional canonical redirect.",
            "Production access logs with client IP, request status, timestamp, and User-Agent were not supplied; crawler HTTP behavior is not tested.","SiteGround/edge firewall/cache, Apache rewrite, WordPress route, or owning DTB handler",
            "not_tested because no production access-log evidence was supplied","Supply the production log export and verify source IP against Google's published crawler ranges.","not_tested",status="not_tested_no_production_access_log"))
    elif access_log_summary.get("parsed_googlebot_events",0)==0:
        findings.append(finding("verified_googlebot_request_http_error",[],
            "Verified Googlebot requests to public sitemap URLs should receive a successful response or intentional canonical redirect.",
            "The supplied access-log file contained no request that matched both Google's published common-crawler ranges and a Googlebot User-Agent; log completeness/window was not independently established.","SiteGround/edge firewall/cache, Apache rewrite, WordPress route, or owning DTB handler",
            "high that no qualifying row was present in the supplied file; crawler history outside the file is unknown","Confirm the export covers the desired time window and includes client IP, request status, timestamp, and User-Agent.","signal",status="no_verified_googlebot_event_in_supplied_log",denominator=0))
    else:
        findings.append(finding("verified_googlebot_request_http_error",googlebot_errors,
            "Verified Googlebot requests to public sitemap URLs should receive a successful response or intentional canonical redirect.",
            "One or more access-log requests matched Google's published common-crawler IP ranges and Googlebot User-Agent, and returned HTTP 4xx/5xx.","SiteGround/edge firewall/cache, Apache rewrite, WordPress route, or owning DTB handler",
            "high for IP+UA-classified access-log entries and recorded status; cause requires request correlation","Correlate timestamp, URL, cache headers/edge telemetry, and active route handling; review Search Console URL Inspection.","high",denominator=verified_route_population))
    return findings

def correlate_evidence(url_evidence_path, rendered_evidence_path, gsc_path, out, inspection_path=None, access_log_path=None, google_ip_ranges_path=None, linked_route_evidence_path=None, gsc_coverage_summary_path=None, gsc_coverage_drilldown_path=None):
    """Join sitemap HTTP, rendered-anchor, and Search Console page evidence.

    A missing performance row is reported as missing impressions data, never
    as an indexing verdict. This mode is offline and does not fetch or mutate.
    """
    raw=read_jsonl(url_evidence_path)
    rendered=read_jsonl(rendered_evidence_path)
    gsc=load_gsc_performance(gsc_path)
    gsc_coverage,gsc_coverage_urls=load_gsc_coverage(gsc_coverage_drilldown_path,gsc_coverage_summary_path)
    sitemap_rows=[row for row in raw if row.get("sitemap_source")]
    sitemap_paths={route_identity(row["requested_url"]):row["requested_url"] for row in sitemap_rows}
    rendered_by_path={}
    for item in rendered:
        source_url=item.get("url") or item.get("requested_url")
        if source_url and route_identity(source_url) in sitemap_paths:
            rendered_by_path[route_identity(source_url)]=item
    rendered_capture_source_ids=set(rendered_by_path)
    rendered_source_ids={
        route_identity(item.get("url") or item.get("requested_url"))
        for item in rendered
        if (item.get("url") or item.get("requested_url"))
        and has_complete_rendered_link_snapshot(item)
        and route_identity(item.get("url") or item.get("requested_url")) in sitemap_paths
    }
    rendered_coverage_complete=set(sitemap_paths).issubset(rendered_source_ids)
    if not sitemap_rows: raise ValueError("URL evidence contains no sitemap_source records")
    site_host=urllib.parse.urlsplit(sitemap_rows[0]["requested_url"]).netloc.lower()

    raw_incoming=Counter()
    for source in sitemap_rows:
        source_targets=set()
        for href in source.get("internal_links",[]):
            parsed=urllib.parse.urlsplit(href)
            if parsed.netloc.lower() in {site_host,"www."+site_host}:
                source_targets.add(route_identity(href))
        raw_incoming.update(source_targets)

    rendered_incoming=Counter()
    rendered_sources={}
    for source in rendered:
        source_url=source.get("url") or source.get("requested_url")
        if not source_url or not has_complete_rendered_link_snapshot(source) or route_identity(source_url) not in sitemap_paths: continue
        source_targets=set()
        for link in source.get("links",source.get("hrefs",[])):
            href=link.get("href") if isinstance(link,dict) else link
            if not isinstance(href,str): continue
            parsed=urllib.parse.urlsplit(href)
            if parsed.netloc.lower() not in {site_host,"www."+site_host}: continue
            source_targets.add(route_identity(href))
        for target in source_targets:
            rendered_incoming[target]+=1
            rendered_sources.setdefault(target,[]).append(source_url)

    # Join rendered out-of-sitemap anchors to independently fetched linked-route
    # HTTP evidence. This surfaces broken internal destinations without treating
    # route presence, sitemap absence, or noindex policy as an index verdict.
    destination_sources={}
    destination_anchor_samples={}
    for source in rendered:
        source_url=source.get("url") or source.get("requested_url")
        if not source_url or not has_complete_rendered_link_snapshot(source) or route_identity(source_url) not in sitemap_paths: continue
        for link in source.get("links",source.get("hrefs",[])):
            href=link.get("href") if isinstance(link,dict) else link
            if not isinstance(href,str): continue
            parsed=urllib.parse.urlsplit(href)
            if parsed.netloc.lower() not in {site_host,"www."+site_host}: continue
            identity=route_identity(href)
            if identity in sitemap_paths: continue
            destination_sources.setdefault(href,set()).add(source_url)
            if isinstance(link,dict):
                sample={"source_url":source_url,"anchor_text":link.get("text") or link.get("label"),"href":href}
                destination_anchor_samples.setdefault(href,[])
                if sample not in destination_anchor_samples[href] and len(destination_anchor_samples[href])<10:
                    destination_anchor_samples[href].append(sample)
    linked_http={}
    if linked_route_evidence_path:
        for item in read_jsonl(linked_route_evidence_path):
            url=item.get("requested_url") or item.get("url")
            if isinstance(url,str): linked_http[url]=item
    http_by_identity={}
    for url,item in linked_http.items(): http_by_identity.setdefault(route_identity(url),item)
    linked_only_destinations=[]
    for target,sources in sorted(destination_sources.items()):
        observation=linked_http.get(target) or http_by_identity.get(route_identity(target))
        status=(observation.get("status",observation.get("http_status")) if observation else None)
        headers=(observation.get("headers") or observation.get("response_headers") or {}) if observation else {}
        timestamp=(observation.get("timestamp_utc") or observation.get("captured_at_utc") or observation.get("observed_at_utc") if observation else None)
        record={"url":target,"route_identity":route_identity(target),"sitemap_member":False,"incoming_source_page_count":len(sources),"source_page_examples":sorted(sources)[:10],"anchor_examples":destination_anchor_samples.get(target,[]),"expected_behavior":"same-origin anchor target resolves successfully or redirects to its canonical destination","observed_behavior":"not_tested; no linked-route HTTP evidence supplied","http_observation":None,"rendered_dom_status":"source-page anchors observed; destination rendering not tested"}
        if observation:
            record["observed_behavior"]="HTTP "+str(status)+(" with redirect" if observation.get("redirect_chain") else "")
            record["http_observation"]={"observed_at_utc":timestamp,"status":status,"final_url":observation.get("final_url"),"redirect_chain":observation.get("redirect_chain",[]),"headers":headers,"title":observation.get("title"),"canonical":observation.get("canonical"),"meta_robots":observation.get("meta_robots"),"x_robots_tag":observation.get("x_robots_tag"),"noindex":observation.get("noindex"),"h1_count":observation.get("h1_count"),"raw_text_chars":observation.get("raw_text_chars"),"raw_text_sample":observation.get("raw_text_sample"),"html_sha256":observation.get("html_sha256"),"rendered_dom_status":observation.get("rendered_dom_status","not_tested"),"error":observation.get("error")}
            if status is not None and int(status)>=400:
                record["diagnostic_hypothesis"]="internal anchor points to a destination returning an HTTP error; check frontend URL generation and server route/data ownership"
                record["confidence"]="high for observed status and link incidence; cause unverified"
            else:
                record["diagnostic_hypothesis"]="none from this HTTP observation"
                record["confidence"]="high for captured link and HTTP observations" if status is not None else "high for link incidence; HTTP not tested"
        linked_only_destinations.append(record)

    gsc_rows=gsc.get("rows",[])
    gsc_by_path={}
    for row in gsc_rows:
        keys=row.get("keys")
        url=keys[0] if isinstance(keys,list) and keys else row.get("url")
        if not isinstance(url,str): continue
        if urllib.parse.urlsplit(url).netloc.lower() not in {site_host,"www."+site_host}: continue
        identity=route_identity(url)
        group=gsc_by_path.setdefault(identity,{"row_count":0,"clicks":0,"impressions":0,"urls":[]})
        group["row_count"]+=1; group["clicks"]+=int(row.get("clicks",0) or 0); group["impressions"]+=int(row.get("impressions",0) or 0); group["urls"].append(url)

    inspections=read_inspection_evidence(inspection_path)
    googlebot_events=[]; access_log_summary={"status":"not_tested; no production access log supplied"}; ip_range_provenance=None
    if access_log_path:
        networks,ip_range_provenance=google_crawler_networks(google_ip_ranges_path,out)
        googlebot_events,access_log_summary=parse_access_log(access_log_path,site_host,networks)
    googlebot_by_path={}
    for event in googlebot_events: googlebot_by_path.setdefault(event["route_identity"],[]).append(event)

    records=[]
    for row in sitemap_rows:
        url=row["requested_url"]; identity=route_identity(url); perf=gsc_by_path.get(identity)
        rendered_row=rendered_by_path.get(identity,{})
        records.append({
            "url":url,
            "route_identity":identity,
            "observed":{
                "http_timestamp_utc":row.get("timestamp_utc"),"http_status":row.get("status"),"final_url":row.get("final_url"),
                "redirect_chain":row.get("redirect_chain",[]),"response_headers":row.get("headers",{}),
                "robots_txt_http_status":row.get("robots_status"),"robots_allowed_audit_ua":row.get("robots_allowed_audit_ua"),
                "canonical":row.get("canonical"),"canonical_matches_requested":row.get("canonical_matches_requested"),
                "meta_robots":row.get("meta_robots"),"x_robots_tag":row.get("x_robots_tag"),"noindex":row.get("noindex"),
                "raw_html_title":row.get("title"),"raw_html_h1":row.get("h1_text"),"raw_html_h1_count":row.get("h1_count"),
                "raw_text_chars":row.get("raw_text_chars"),"raw_text_sample":row.get("raw_text_sample"),
                "raw_html_excerpt":row.get("raw_html_evidence"),"raw_html_sha256":row.get("html_sha256"),
                "rendered_timestamp_utc":rendered_row.get("observed_at_utc",rendered_row.get("timestamp_utc")),
                "rendered_status":rendered_row.get("status"),"rendered_response_headers":rendered_row.get("response_headers",{}),
                "rendered_final_url":rendered_row.get("final_url"),"rendered_title":rendered_row.get("title"),
                "rendered_canonical":rendered_row.get("canonical"),"rendered_meta_robots":rendered_row.get("meta_robots"),
                "rendered_h1":rendered_row.get("h1"),"rendered_text_chars":rendered_row.get("root_text_chars",rendered_row.get("root_chars")),
                "rendered_text_excerpt":rendered_row.get("root_text_excerpt",rendered_row.get("text_excerpt")),
                "rendered_anchor_count":len(rendered_row.get("links",rendered_row.get("hrefs",[]))) if isinstance(rendered_row.get("links",rendered_row.get("hrefs",[])),list) else None,
                "rendered_anchor_examples":rendered_row.get("links",rendered_row.get("hrefs",[]))[:10] if isinstance(rendered_row.get("links",rendered_row.get("hrefs",[])),list) else [],
                "rendered_route_content_ready":rendered_row.get("route_content_ready"),"rendered_page_errors":rendered_row.get("page_errors"),
                "rendered_console_errors":rendered_row.get("console_errors"),"rendered_failed_requests":rendered_row.get("failed_requests"),
                "rendered_http_error_responses":rendered_row.get("http_error_responses"),
                "rendered_dom_capture_status":"observed_ready_anchor_snapshot" if identity in rendered_source_ids else ("observed_without_complete_anchor_snapshot" if identity in rendered_capture_source_ids else "not_tested_missing_rendered_source_capture")
            },
            "discovery":{"sitemap_member":True,"raw_html_incoming_anchor_count_from_sitemap_pages":raw_incoming[identity],"rendered_dom_incoming_anchor_count_from_sitemap_pages":rendered_incoming[identity],"rendered_dom_incoming_anchor_evidence_status":"observed_incoming_anchor" if rendered_incoming[identity]>0 else ("no_incoming_anchor_in_complete_rendered_population" if rendered_coverage_complete else "not_tested_incomplete_rendered_population"),"rendered_dom_source_examples":sorted(set(rendered_sources.get(identity,[])))[:10]},
            "gsc_page_performance":{"status":"row_present" if perf else "no_page_dimension_row","query_start_date":gsc.get("start_date"),"query_end_date":gsc.get("end_date"),"observed_at_utc":gsc.get("captured_at_utc"),"row_count":perf["row_count"] if perf else 0,"clicks":perf["clicks"] if perf else 0,"impressions":perf["impressions"] if perf else 0,"reported_urls":perf["urls"] if perf else [],"interpretation":"No page-dimension row is not an indexing verdict." if not perf else "Page performance is not an index verdict."},
            "gsc_indexing_coverage":gsc_coverage_urls.get(identity,{"status":"not_listed_in_supplied_coverage_drilldown" if gsc_coverage else "not_tested; no Coverage report supplied"}),
            "gsc_url_inspection":{"status":"observed" if any(item["status"]=="observed" for item in inspections[identity]) else ("request_refused" if all(item["status"]=="request_refused" for item in inspections[identity]) else "incomplete_response"),"observations":inspections[identity]} if identity in inspections else {"status":"not_tested; no URL Inspection evidence supplied"},
            "verified_googlebot_access_logs":{"status":"observed" if googlebot_by_path.get(identity) else ("no_verified_googlebot_request_in_supplied_log_window" if access_log_path else "not_tested; no production access log supplied"),"request_count":len(googlebot_by_path.get(identity,[])),"requests":googlebot_by_path.get(identity,[])},
        })

    out.mkdir(parents=True,exist_ok=True)
    route_inventory=build_source_route_inventory(sitemap_rows,rendered,out)
    jsonl_path=out/"url-correlation.jsonl"
    jsonl_path.write_text("".join(json.dumps(row,ensure_ascii=False)+"\n" for row in records),encoding="utf-8")
    destination_path=out/"linked-only-destination-correlation.json"
    destination_errors=[row for row in linked_only_destinations if row["http_observation"] and row["http_observation"]["status"] is not None and int(row["http_observation"]["status"])>=400]
    destination_edge_population=sum(row["incoming_source_page_count"] for row in linked_only_destinations)
    destination_path_population=len({row["route_identity"] for row in linked_only_destinations})
    error_paths={row["route_identity"] for row in destination_errors}
    destination_findings=[]
    if destination_errors:
        destination_findings.append({
            "pattern":"rendered_internal_destination_http_error",
            "status":"observed",
            "expected_behavior":"Every rendered same-origin anchor target resolves successfully or redirects to an appropriate canonical destination.",
            "observed_behavior":"One or more rendered same-origin link-only destinations returned an HTTP status >= 400.",
            "affected_urls":[row["url"] for row in destination_errors],
            "affected_destination_url_count":len(destination_errors),
            "affected_destination_path_count":len(error_paths),
            "destination_url_population":len(linked_only_destinations),
            "destination_path_population":destination_path_population,
            "affected_destination_path_percent":round(100*len(error_paths)/destination_path_population,2) if destination_path_population else None,
            "affected_source_page_link_edge_count":sum(row["incoming_source_page_count"] for row in destination_errors),
            "rendered_link_only_source_page_edge_population":destination_edge_population,
            "affected_link_edge_percent":round(100*sum(row["incoming_source_page_count"] for row in destination_errors)/destination_edge_population,2) if destination_edge_population else None,
            "affected_url_observations":[{"url":row["url"],"observed_at_utc":row["http_observation"]["observed_at_utc"],"status":row["http_observation"]["status"],"headers":row["http_observation"]["headers"],"rendered_dom_status":row["http_observation"]["rendered_dom_status"]} for row in destination_errors],
            "suspected_architectural_owner":"frontend route/link generation and WordPress route/catalog resolution; exact owner requires source and runtime trace",
            "confidence":"high for captured link incidence and HTTP status; causal owner unverified",
            "required_verification":"Reproduce against current production, trace the rendered href to the frontend/catalog source, inspect route resolver behavior, and use Search Console/origin logs to assess Google impact."
        })
    destination_path.write_text(json.dumps({
        "created_at_utc":now(),
        "population":{"distinct_rendered_link_only_destinations":len(linked_only_destinations),"distinct_rendered_link_only_paths":destination_path_population,"destinations_with_http_observation":sum(1 for row in linked_only_destinations if row["http_observation"] is not None),"http_status_counts":dict(Counter(str(row["http_observation"]["status"]) for row in linked_only_destinations if row["http_observation"] is not None)),"rendered_anchor_edge_count":destination_edge_population,"scope":"same-origin destinations outside sitemap linked from captured sitemap-page rendered DOMs"},
        "linked_route_http_evidence_file":str(linked_route_evidence_path) if linked_route_evidence_path else None,
        "rendered_evidence_file":str(rendered_evidence_path),
        "findings":destination_findings,
        "destinations":linked_only_destinations
    },indent=2,ensure_ascii=False),encoding="utf-8")
    no_perf=[row for row in records if row["gsc_page_performance"]["status"]=="no_page_dimension_row"]
    inspection_records=[item for route_observations in inspections.values() for item in route_observations]
    inspection_statuses=Counter(item["status"] for item in inspection_records)
    if not inspections: inspection_status="not_tested; no URL Inspection evidence supplied"
    elif inspection_statuses.get("observed",0) and (inspection_statuses.get("request_refused",0) or inspection_statuses.get("not_tested_incomplete_response",0)): inspection_status="mixed_observed_and_refused_or_incomplete"
    elif inspection_statuses.get("observed",0): inspection_status="observed"
    elif inspection_statuses.get("request_refused",0)==len(inspection_records): inspection_status="request_refused"
    else: inspection_status="incomplete_response"
    systemic_findings=build_systemic_findings(records,rendered_coverage_complete,access_log_summary,gsc_coverage)
    findings_path=out/"systemic-findings.json"
    findings_payload={
        "created_at_utc":now(),"site_host":site_host,"sitemap_population":len(records),
        "rendered_source_coverage":{"source_pages_observed":len(rendered_source_ids),"source_pages_expected":len(sitemap_paths),"complete":rendered_coverage_complete,"status":"complete" if rendered_coverage_complete else "not_tested_incomplete_rendered_population"},
        "gsc_query":{"start_date":gsc.get("start_date"),"end_date":gsc.get("end_date"),"captured_at_utc":gsc.get("captured_at_utc")},
        "inspection_status":inspection_status,"access_log_status":access_log_summary.get("status"),
        "evidence_inputs":{"url_evidence":str(url_evidence_path),"rendered_dom":str(rendered_evidence_path),"gsc_performance":str(gsc_path),"gsc_coverage_summary":str(gsc_coverage_summary_path) if gsc_coverage_summary_path else None,"gsc_coverage_drilldown":str(gsc_coverage_drilldown_path) if gsc_coverage_drilldown_path else None,"gsc_inspection":str(inspection_path) if inspection_path else None,"access_log":str(access_log_path) if access_log_path else None},
        "gsc_coverage_report":({"report_date":gsc_coverage.get("report_date"),"captured_at_utc":gsc_coverage.get("captured_at_utc"),"timestamp_note":gsc_coverage.get("timestamp_note"),"sitemap_property":gsc_coverage.get("sitemap_property"),"drilldown_issue":gsc_coverage.get("drilldown_issue"),"issue_counts":gsc_coverage.get("issue_counts"),"drilldown_url_count":len(gsc_coverage_urls),"matched_sitemap_url_count":sum(1 for r in records if r["route_identity"] in gsc_coverage_urls),"sources":gsc_coverage.get("sources")}) if gsc_coverage else {"status":"not_tested; no Coverage report supplied"},
        "gsc_performance_report":{"report_date":gsc.get("report_date"),"start_date":gsc.get("start_date"),"end_date":gsc.get("end_date"),"captured_at_utc":gsc.get("captured_at_utc"),"filters":gsc.get("filters"),"row_count":len(gsc_rows),"reported_clicks":sum(int(row.get("clicks",0) or 0) for row in gsc_rows),"reported_impressions":sum(int(row.get("impressions",0) or 0) for row in gsc_rows),"source_archive":gsc.get("archive")},
        "findings":systemic_findings
    }
    findings_path.write_text(json.dumps(findings_payload,indent=2,ensure_ascii=False),encoding="utf-8")
    summary={"created_at_utc":now(),"site_host":site_host,"sitemap_population":len(records),"systemic_patterns":{"raw_html_identity":raw_html_identity_summary(sitemap_rows)},"rendered_source_population":len(rendered_source_ids),"rendered_source_coverage":{"sitemap_sources_observed":len(rendered_source_ids),"sitemap_source_total":len(sitemap_paths),"coverage_percent":round(100*len(rendered_source_ids)/len(sitemap_paths),2) if sitemap_paths else None,"complete":rendered_coverage_complete,"status":"complete" if rendered_coverage_complete else "partial; missing rendered sources are not tested"},"gsc_page_rows":len(gsc_rows),"gsc_distinct_site_paths":len(gsc_by_path),"gsc_query":{"start_date":gsc.get("start_date"),"end_date":gsc.get("end_date"),"captured_at_utc":gsc.get("captured_at_utc")},"sitemap_urls_with_page_performance_row":len(records)-len(no_perf),"sitemap_urls_without_page_performance_row":len(no_perf),"without_page_row_percent":round(100*len(no_perf)/len(records),2) if records else None,"without_page_row_by_route_type":dict(Counter(route_type(row["url"]) for row in no_perf)),"zero_rendered_inlink_urls_with_no_performance_row":sum(row["discovery"]["rendered_dom_incoming_anchor_count_from_sitemap_pages"]==0 for row in no_perf) if rendered_coverage_complete else None,"raw_unlinked_but_rendered_linked_urls_with_no_performance_row":sum(row["discovery"]["raw_html_incoming_anchor_count_from_sitemap_pages"]==0 and row["discovery"]["rendered_dom_incoming_anchor_count_from_sitemap_pages"]>0 for row in no_perf) if rendered_coverage_complete else None,"no_performance_urls_with_observed_rendered_inlink_in_captured_sources":sum(row["discovery"]["rendered_dom_incoming_anchor_count_from_sitemap_pages"]>0 for row in no_perf),"gsc_url_inspection":{"status":inspection_status,"routes_with_evidence":len(inspections),"observations_by_status":dict(inspection_statuses),"input_file":str(inspection_path) if inspection_path else None,"scope_note":"evidence routes are a targeted sample; this is not complete sitemap inspection coverage"},"verified_googlebot_access_logs":access_log_summary,"google_common_crawler_ip_ranges":ip_range_provenance,"checks":{"indexing_status":"not_inferred_from_performance_rows"},"url_evidence_file":str(url_evidence_path),"rendered_evidence_file":str(rendered_evidence_path),"gsc_evidence_file":str(gsc_path),"url_correlation_file":str(jsonl_path),"route_inventory_file":str(out/"route-inventory-source-reconciliation.json"),"linked_only_destination_correlation_file":str(destination_path),"linked_only_destination_count":len(linked_only_destinations),"linked_only_destinations_with_http_observation":sum(1 for row in linked_only_destinations if row["http_observation"] is not None),"linked_only_destination_http_status_counts":dict(Counter(str(row["http_observation"]["status"]) for row in linked_only_destinations if row["http_observation"] is not None)),"route_inventory_react_patterns":route_inventory["react_router"]["pattern_count"],"route_inventory_unmatched_sitemap_paths":route_inventory["react_router"]["sitemap_unique_paths_unmatched_count"]}
    summary["systemic_findings_file"]=str(findings_path)
    summary["gsc_performance_report"]={"report_date":gsc.get("report_date"),"start_date":gsc.get("start_date"),"end_date":gsc.get("end_date"),"captured_at_utc":gsc.get("captured_at_utc"),"filters":gsc.get("filters"),"row_count":len(gsc_rows),"reported_clicks":sum(int(row.get("clicks",0) or 0) for row in gsc_rows),"reported_impressions":sum(int(row.get("impressions",0) or 0) for row in gsc_rows),"source_archive":gsc.get("archive")}
    summary["systemic_findings_count"]=len(systemic_findings)
    summary["systemic_findings_observed_count"]=sum(row["status"]=="observed" for row in systemic_findings)
    summary["systemic_findings_not_tested_count"]=sum(row["status"].startswith("not_tested") for row in systemic_findings)
    (out/"correlation-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    return summary

def capture_rendered_dom(urls, out, timeout_ms=25000):
    """Capture rendered public-route state with bounded, opt-in Chromium work."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Playwright is required for --render-browser; install scripts/launch-readiness/seo_root_cause_audit.requirements.txt and run `python -m playwright install chromium`.") from exc
    proxy=(urllib.request.getproxies().get("https") or urllib.request.getproxies().get("http"))
    started=now(); results=[]
    with sync_playwright() as playwright:
        launch={"headless":True}
        if proxy: launch["proxy"]={"server":proxy}
        browser=playwright.chromium.launch(**launch)
        context=browser.new_context(user_agent=BROWSER_UA)
        page=context.new_page(); page.set_default_navigation_timeout(timeout_ms); page.set_default_timeout(timeout_ms)
        console_errors=[]; page_errors=[]; failed_requests=[]; http_error_responses=[]
        page.on("console",lambda msg: console_errors.append(msg.text) if msg.type=="error" else None)
        page.on("pageerror",lambda err: page_errors.append(str(err)))
        page.on("requestfailed",lambda req: failed_requests.append({"url":req.url,"method":req.method,"failure":req.failure}))
        def capture_http_error_response(response):
            if response.status<400: return
            headers=response.headers
            length=headers.get("content-length")
            body=b""; body_capture_status="not_tested"
            try:
                if length is not None and int(length)>65536:
                    body_capture_status="not_captured_content_length_over_65536_bytes"
                else:
                    body=response.body()[:65536]; body_capture_status="captured_bounded_excerpt"
            except Exception as exc:
                body_capture_status="body_unavailable: "+str(exc)[:240]
            http_error_responses.append({"url":response.url,"status":response.status,"headers":redact_response_headers(headers),"body_capture_status":body_capture_status,"body_bytes_captured":len(body),"body_sha256":hashlib.sha256(body).hexdigest() if body else None,"body_excerpt":body.decode("utf-8","replace")[:8000] if body else ""})
        page.on("response",capture_http_error_response)
        for url in urls:
            console_errors.clear(); page_errors.clear(); failed_requests.clear(); http_error_responses.clear(); observed=now(); response=None
            try:
                response=page.goto(url,wait_until="domcontentloaded",timeout=timeout_ms)
                page.wait_for_function("""() => {
                    const root=document.querySelector('#root');
                    if (!root || root.getAttribute('aria-busy') === 'true') return false;
                    const h1=[...document.querySelectorAll('h1')].some(el => el.getClientRects().length && el.innerText.trim());
                    const text=(root.innerText || '').trim();
                    return h1 || text.length >= 200;
                }""",timeout=timeout_ms)
                page.wait_for_timeout(350)
                dom=page.evaluate("""() => {
                    const root=document.querySelector('#root');
                    const visible=el => !!(el && el.getClientRects().length);
                    const canonical=document.querySelector('link[rel~="canonical"]');
                    const robots=document.querySelector('meta[name="robots"]');
                    const anchors=[...document.querySelectorAll('#root a[href]')].map(a => ({href:a.href,text:(a.innerText || a.getAttribute('aria-label') || '').trim().slice(0,240)}));
                    const h1=[...document.querySelectorAll('#root h1')].filter(visible).map(el=>el.innerText.trim());
                    const text=(root?.innerText || '').trim();
                    return {mounted:!!root,route_content_ready:h1.length>0 || text.length>=200,readiness_basis:h1.length?'visible_h1':(text.length>=200?'root_text_200_chars':'timeout'),title:document.title,canonical:canonical?.href || '',meta_robots:robots?.content || '',h1,root_text_chars:text.length,root_text_excerpt:text.slice(0,1200),links:anchors};
                }""")
                row={"url":url,"observed_at_utc":observed,"user_agent":BROWSER_UA,"status":response.status if response else None,"final_url":page.url,"response_headers":redact_response_headers(response.all_headers()) if response else {},**dom,"page_errors":list(page_errors),"console_errors":list(console_errors),"failed_requests":list(failed_requests),"http_error_responses":list(http_error_responses),"rendered_dom_status":"tested"}
            except Exception as exc:
                try:
                    partial=page.evaluate("""() => { const root=document.querySelector('#root'); const text=(root?.innerText || '').trim(); return {mounted:!!root,title:document.title,canonical:document.querySelector('link[rel~=\"canonical\"]')?.href || '',meta_robots:document.querySelector('meta[name=\"robots\"]')?.content || '',h1:[...document.querySelectorAll('#root h1')].map(el=>el.innerText.trim()),root_text_chars:text.length,root_text_excerpt:text.slice(0,1200),body_text_excerpt:(document.body?.innerText || '').slice(0,1200),links:[...document.querySelectorAll('#root a[href]')].map(a=>({href:a.href,text:(a.innerText || a.getAttribute('aria-label') || '').trim().slice(0,240)}))}; }""")
                except Exception: partial={"mounted":False,"title":"","canonical":"","meta_robots":"","h1":[],"root_text_chars":0,"root_text_excerpt":"","body_text_excerpt":"","links":[]}
                row={"url":url,"observed_at_utc":observed,"user_agent":BROWSER_UA,"status":response.status if response else None,"final_url":page.url,"response_headers":redact_response_headers(response.all_headers()) if response else {},**partial,"route_content_ready":False,"readiness_basis":"not_ready_or_navigation_failed","page_errors":list(page_errors),"console_errors":list(console_errors),"failed_requests":list(failed_requests),"http_error_responses":list(http_error_responses),"rendered_dom_status":"tested_but_not_ready","error":str(exc)}
            results.append(row)
        context.close(); browser.close()
    out.mkdir(parents=True,exist_ok=True)
    evidence=out/"rendered-link-discovery.jsonl"
    evidence.write_text("".join(json.dumps(row,ensure_ascii=False)+"\n" for row in results),encoding="utf-8")
    summary={"started_at_utc":started,"completed_at_utc":now(),"user_agent":BROWSER_UA,"requested_url_count":len(urls),"rendered_ready_count":sum(bool(row.get("route_content_ready")) for row in results),"not_ready_count":sum(not row.get("route_content_ready") for row in results),"http_status_counts":dict(Counter(str(row.get("status")) for row in results)),"page_error_count":sum(len(row.get("page_errors",[])) for row in results),"console_error_count":sum(len(row.get("console_errors",[])) for row in results),"failed_request_count":sum(len(row.get("failed_requests",[])) for row in results),"scope":"opt-in, bounded Chromium rendering of sitemap-discovered public routes; a local browser result does not establish Google rendering","evidence_file":str(evidence)}
    (out/"rendered-link-discovery-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    return summary

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--site",default="https://drywalltoolbox.com"); ap.add_argument("--out",type=Path,default=Path("docs/work/dtb-frontend-seo-audit-2026-12-03/root-cause-audit")); ap.add_argument("--workers",type=int,default=8); ap.add_argument("--limit",type=int,default=0); ap.add_argument("--discover-links",action="store_true",help="run a separate bounded same-origin link crawl seeded by sitemap URLs"); ap.add_argument("--link-depth",type=int,default=3); ap.add_argument("--link-max-urls",type=int,default=600); ap.add_argument("--user-agent-compare",action="store_true",help="compare bounded sitemap responses using the audit and a spoofed Googlebot User-Agent; does not verify Googlebot"); ap.add_argument("--probe-not-found",action="store_true",help="probe one nonce-like unknown route for HTTP 404 versus a possible soft 404"); ap.add_argument("--render-browser",action="store_true",help="opt-in Playwright Chromium capture of sitemap-discovered rendered DOM"); ap.add_argument("--render-limit",type=int,default=0,help="maximum URLs to render; 0 means the complete fetched sitemap population"); ap.add_argument("--render-timeout-ms",type=int,default=25000,help="bounded per-navigation/readiness timeout for Chromium capture"); ap.add_argument("--correlate-only",action="store_true",help="correlate existing HTTP, rendered-link, GSC, inspection, and access-log evidence without site requests"); ap.add_argument("--input-url-evidence",type=Path); ap.add_argument("--input-rendered-links",type=Path); ap.add_argument("--input-gsc-performance",type=Path); ap.add_argument("--input-gsc-inspection",type=Path,help="JSONL of URL Inspection API/tool results keyed by inspection_url and observation timestamp"); ap.add_argument("--input-access-log",type=Path,help="Apache/Nginx combined access log; Googlebot requires both Google IP-range and user-agent match"); ap.add_argument("--input-linked-route-evidence",type=Path,help="HTTP evidence JSONL for rendered link-only destinations, such as linked-route-discovery.jsonl"); ap.add_argument("--google-ip-ranges",type=Path,help="saved official Google common-crawlers.json; downloaded from Google if omitted when --input-access-log is supplied"); ap.add_argument("--user-agent-compare-limit",type=int,default=7,help="maximum route-family-balanced sitemap URLs for the opt-in User-Agent header comparison (1-25)"); ap.add_argument("--input-gsc-coverage-summary",type=Path,help="Search Console Coverage ZIP with issue counts"); ap.add_argument("--input-gsc-coverage-drilldown",type=Path,help="Search Console Coverage Drilldown ZIP with URL rows"); args=ap.parse_args()
    if args.limit<0: ap.error("--limit cannot be negative; use 0 for every sitemap URL")
    if not 1<=args.workers<=16: ap.error("--workers must be between 1 and 16")
    if args.discover_links and args.link_depth<1: ap.error("--link-depth must be at least 1 when --discover-links is enabled")
    if args.discover_links and args.link_max_urls<1: ap.error("--link-max-urls must be at least 1 when --discover-links is enabled")
    if args.render_browser and args.render_limit<0: ap.error("--render-limit cannot be negative")
    if args.render_browser and not 1000<=args.render_timeout_ms<=120000: ap.error("--render-timeout-ms must be between 1000 and 120000")
    if args.correlate_only and (args.user_agent_compare or args.probe_not_found): ap.error("--user-agent-compare and --probe-not-found perform live requests and cannot be combined with --correlate-only")
    if args.correlate_only:
        missing=[name for name,value in (("--input-url-evidence",args.input_url_evidence),("--input-rendered-links",args.input_rendered_links),("--input-gsc-performance",args.input_gsc_performance)) if value is None]
        if missing: ap.error("--correlate-only requires "+", ".join(missing))
        summary=correlate_evidence(args.input_url_evidence,args.input_rendered_links,args.input_gsc_performance,args.out,args.input_gsc_inspection,args.input_access_log,args.google_ip_ranges,args.input_linked_route_evidence,args.input_gsc_coverage_summary,args.input_gsc_coverage_drilldown)
        print(json.dumps(summary)); return
    args.out.mkdir(parents=True,exist_ok=True); start=now(); base=args.site.rstrip("/")
    infrastructure=infrastructure_probe(base)
    (args.out/"infrastructure-probe.json").write_text(json.dumps(infrastructure,indent=2,ensure_ascii=False),encoding="utf-8")
    robots=fetch(base+"/robots.txt"); rp=urllib.robotparser.RobotFileParser(); rp.set_url(base+"/robots.txt")
    if robots["status"]==200: rp.parse(robots["body"].splitlines())
    pairs,sm_errors=sitemap_urls(base+"/sitemap.xml")
    all_sitemap_pairs=list(pairs)
    if args.user_agent_compare_limit<1 or args.user_agent_compare_limit>25: ap.error("--user-agent-compare-limit must be between 1 and 25")
    if args.limit: pairs=pairs[:args.limit]
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(args.workers,16))) as pool: rows=[inspect_html(r) for r in pool.map(fetch,[u for u,_ in pairs])]
    not_found_probe=run_not_found_route_probe(base,rp,robots["status"]) if args.probe_not_found else {"status":"not_tested; opt-in flag not supplied"}
    if args.probe_not_found: (args.out/"not-found-route-probe.json").write_text(json.dumps(not_found_probe,indent=2,ensure_ascii=False),encoding="utf-8")
    host=urllib.parse.urlsplit(base).netloc
    for r,(_,source) in zip(rows,pairs):
        r["sitemap_source"]=source; r["robots_status"]=robots["status"]; r["robots_allowed_audit_ua"]=rp.can_fetch(UA,r["requested_url"]) if robots["status"]==200 else None; r["robots_policy_status"]="observed" if robots["status"]==200 else "not_tested_robots_fetch_failed"; r["same_sitemap_crawl_incoming_link_count"]=0
    incoming=Counter(route_identity(link) for row in rows for link in row["internal_links"] if urllib.parse.urlsplit(link).netloc.lower() in {host.lower(),("www."+host).lower()})
    for r in rows:r["same_sitemap_crawl_incoming_link_count"]=incoming[route_identity(r["requested_url"])]
    html_identity=raw_html_identity_summary(rows)
    user_agent_comparison=None
    if args.user_agent_compare:
        probe_urls=select_user_agent_probe_urls([url for url,_ in all_sitemap_pairs],args.user_agent_compare_limit)
        user_agent_comparison=compare_user_agent_observations(probe_urls,rp,robots["status"])
        (args.out/"user-agent-comparison.json").write_text(json.dumps(user_agent_comparison,indent=2,ensure_ascii=False),encoding="utf-8")
    findings=[]
    pattern_specs=[
        ("non_200_sitemap_url",lambda r:r["status"]!=200,"Every sitemap-listed public URL should return a successful response or an intentional redirect to its canonical destination.","hosting/edge response and WordPress route owner","high"),
        ("robots_disallowed_sitemap_url",lambda r:r.get("robots_allowed_audit_ua") is False,"A public sitemap URL should not be disallowed to the audited crawler unless the exclusion is intentional and compatible with the indexing policy.","robots.txt / hosting crawler policy owner","high"),
        ("canonical_mismatch",lambda r:r["status"]==200 and not r["canonical_matches_requested"],"An indexable canonical sitemap URL should declare its intended canonical identity.","DTB SEO canonicalization / route owner","medium"),
        ("noindex_sitemap_url",lambda r:r["noindex"],"A sitemap-listed URL should be indexable unless an explicit route policy documents otherwise.","WordPress headers or DTB SEO owner; confirm sitemap policy","high"),
        ("sitemap_url_without_incoming_link_from_fetched_sitemap_pages",lambda r:r["same_sitemap_crawl_incoming_link_count"]==0,"Public routes should have an intentional discoverability path; sitemap membership alone does not prove internal-link discovery.","internal-link architecture; source crawl is limited to fetched sitemap-page raw HTML","low"),
        ("very_short_raw_content",lambda r:r["status"]==200 and r["raw_text_chars"]<120,"A public route expected to contain page content should deliver meaningful server HTML or be documented as rendering-dependent.","server-rendering / route-content owner","low"),
    ]
    for label,pred,expected,owner,confidence in pattern_specs:
        hit=[r for r in rows if pred(r)]
        observations=[{"url":r["requested_url"],"observed_at_utc":r["timestamp_utc"],"expected_behavior":expected,"observed_behavior":{"http_status":r["status"],"final_url":r["final_url"],"redirect_chain":r["redirect_chain"],"response_headers":r["headers"],"robots_txt_http_status":r.get("robots_status"),"robots_allowed_audit_ua":r.get("robots_allowed_audit_ua"),"robots_policy_status":r.get("robots_policy_status","not_tested"),"canonical":r["canonical"],"canonical_matches_requested":r["canonical_matches_requested"],"meta_robots":r["meta_robots"],"x_robots_tag":r["x_robots_tag"],"title":r["title"],"h1_count":r["h1_count"],"raw_text_chars":r["raw_text_chars"],"raw_text_sample":r["raw_text_sample"],"raw_html_excerpt":r["raw_html_evidence"],"raw_html_sha256":r["html_sha256"],"error":r["error"]},"rendered_dom_status":"not_tested in raw HTTP collector; see separate rendered evidence input","google_url_inspection_status":"not_tested in raw HTTP collector","verified_googlebot_access_log_status":"not_tested unless a verified access-log input is supplied"} for r in hit]
        findings.append({"pattern":label,"status":"observed" if hit else "no_matching_observation","affected_count":len(hit),"population_count":len(rows),"affected_percent":round(100*len(hit)/len(rows),2) if rows else None,"expected_behavior":expected,"suspected_owner":owner,"confidence":confidence if hit else "not_applicable","affected_urls":[r["requested_url"] for r in hit],"evidence_timestamps_utc":[r["timestamp_utc"] for r in hit],"observations":observations,"evidence_file":"url-evidence.jsonl"})
    result={"audit_started_utc":start,"audit_completed_utc":now(),"site":base,"user_agent":UA,"scope":"URLs discovered in fetched sitemap index and children; not all routes unless independently enumerated","sitemap_count":len({s for _,s in pairs}),"url_count":len(rows),"sitemap_errors":sm_errors,"robots":{"status":robots["status"],"timestamp_utc":robots["timestamp_utc"],"headers":robots["headers"],"body":robots["body"],"fetch_error":robots["error"]},"systemic_patterns":{"raw_html_identity":html_identity},"diagnostic_probes":{"not_found_route":not_found_probe},"infrastructure_probe":infrastructure,"user_agent_comparison":user_agent_comparison or {"status":"not_tested; opt-in flag not supplied"},"checks":{"route_inventory":"sitemap_only; internal hrefs recorded, not recursively crawled","http_and_raw_html":"tested","robots_txt":"tested" if robots["status"]==200 else "not_tested_fetch_failed","robots_disallowed_sitemap_url_count":sum(r.get("robots_allowed_audit_ua") is False for r in rows),"browser_rendering":"not_tested","google_url_inspection":"not_tested; requires authorized GSC property access","googlebot_origin_logs":"not_tested; requires hosting access logs with verified client identity","googlebot_user_agent_variance":"not tested; an optional spoofed User-Agent header comparison is not verified Googlebot" if not user_agent_comparison else "spoofed User-Agent header comparison tested; actual Googlebot behavior not tested","dns":"tested with local system resolver; authoritative DNS and TTL not tested" if all(row["status"]=="resolved" for row in infrastructure["dns"].values()) else "partial_or_failed; see infrastructure_probe","tls":"tested and verified" if infrastructure["tls"]["status"]=="verified" else infrastructure["tls"]["status"],"firewall_or_waf":"not_tested; no origin logs or provider firewall telemetry","origin_access_logs":"not_tested; no verified production logs supplied"},"findings":findings}
    (args.out/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    fields=["requested_url","timestamp_utc","status","final_url","redirect_chain","sitemap_source","headers","body_bytes","truncated","error","title","canonical","canonical_matches_requested","meta_robots","x_robots_tag","noindex","h1_count","h1_text","raw_text_chars","raw_text_sample","html_sha256","internal_links","same_sitemap_crawl_incoming_link_count","robots_status","robots_allowed_audit_ua","robots_policy_status","raw_html_evidence","rendered_dom_status","gsc_url_inspection_status","googlebot_access_log_status"]
    with (args.out/"url-evidence.jsonl").open("w",encoding="utf-8") as f:
        for r in rows:f.write(json.dumps({k:r.get(k) for k in fields},ensure_ascii=False)+"\n")
    if args.discover_links and robots["status"]==200:
        # Membership must use the complete fetched sitemap inventory even when
        # --limit intentionally bounds the source-page HTTP crawl.
        sitemap_set={normalized_public_url(url,host).rstrip("/") for url,_ in all_sitemap_pairs}
        seeds=[url for row in rows for url in row.get("internal_links",[])]
        linked,skipped,frontier=linked_route_crawl(seeds,sitemap_set,rp,host,max(1,args.link_depth),max(1,args.link_max_urls),args.workers)
        (args.out/"linked-route-discovery.jsonl").write_text("".join(json.dumps({k:v for k,v in row.items() if k!="raw_html_evidence"},ensure_ascii=False)+"\n" for row in linked),encoding="utf-8")
        sm_urls=sitemap_set; linked_urls={row["requested_url"].rstrip("/") for row in linked}
        link_summary={"timestamp_utc":now(),"sitemap_population_count":len(sm_urls),"source_sitemap_rows_fetched":len(rows),"linked_route_seed_count":len(seeds),"linked_urls_fetched":len(linked),"max_depth":max(1,args.link_depth),"url_cap":max(1,args.link_max_urls),"depth_counts":dict(Counter(row["crawl_depth"] for row in linked)),"status_counts":dict(Counter(str(row.get("status")) for row in linked)),"linked_only_count":len(linked_urls-sm_urls),"sitemap_overlap_count":len(linked_urls&sm_urls),"sitemap_only_count":len(sm_urls-linked_urls),"robots_disallowed_skipped":skipped,"frontier_remaining_at_cap_or_exit":frontier,"interpretation":"bounded link discovery seeded from links on fetched source pages; sitemap membership uses the complete sitemap inventory even when the source-page fetch is limited; no indexing verdict"}
        (args.out/"linked-route-discovery-summary.json").write_text(json.dumps(link_summary,indent=2),encoding="utf-8")
    elif args.discover_links:
        link_summary={"timestamp_utc":now(),"status":"not_tested_robots_fetch_failed","robots_txt_http_status":robots["status"],"seed_sitemap_urls":len(pairs),"linked_urls_fetched":0,"robots_disallowed_skipped":None,"frontier_remaining_at_cap_or_exit":None,"interpretation":"the bounded linked-route crawl was not started because robots.txt did not return HTTP 200; crawl permission is unknown"}
        (args.out/"linked-route-discovery-summary.json").write_text(json.dumps(link_summary,indent=2),encoding="utf-8")
    if args.render_browser:
        render_urls=[row["requested_url"] for row in rows]
        if args.render_limit: render_urls=render_urls[:args.render_limit]
        rendered_summary=capture_rendered_dom(render_urls,args.out,args.render_timeout_ms)
        result["checks"]["browser_rendering"]="tested; rendered readiness is recorded per URL and does not establish Google rendering"
        result["checks"]["browser_rendering_ready_count"]=rendered_summary["rendered_ready_count"]
        result["checks"]["browser_rendering_not_ready_count"]=rendered_summary["not_ready_count"]
        result["rendered_dom_summary_file"]=str(args.out/"rendered-link-discovery-summary.json")
        (args.out/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
        print(json.dumps({"rendered":rendered_summary}))
    print(json.dumps({"summary":str(args.out/"summary.json"),"url_evidence":str(args.out/"url-evidence.jsonl"),"url_count":len(rows),"sitemap_errors":len(sm_errors)}))
if __name__=="__main__": main()
