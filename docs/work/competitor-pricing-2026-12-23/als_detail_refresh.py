"""Checkpointed Al's product-detail refresh for unresolved official rows.

One worker, at least 15 seconds between requests, no retries, and immediate
stop on 403/429. Does not alter catalog or retry a site restriction elsewhere.
Legacy identifiers and sitemap slugs are discovery cues, not accepted identity.
"""
import argparse,csv,datetime,json,re,sys,time,subprocess
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import bs4,requests
HERE=Path(__file__).resolve().parent; REPO=HERE.parents[2];sys.path.insert(0,str(REPO))
from docs.work.dtb_scraper.dtb.match_official_catalog_to_competitors import load_official
from docs.work.dtb_scraper.dtb.competitor_identity import canonical_identifier,resolved_identifier
from docs.work.dtb_scraper.dtb.competitor_pricing_core import canonical_brand,classify_match
def read(name):
 with (HERE/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def key(url):
 p=urlsplit(url);return urlunsplit((p.scheme.lower(),p.netloc.lower(),p.path.rstrip('/')+'/', '', ''))
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
ap=argparse.ArgumentParser();ap.add_argument('--max-pages',type=int,default=300);ap.add_argument('--interval',type=float,default=15);ap.add_argument('--queue-only',action='store_true');args=ap.parse_args()
if args.interval<10:raise SystemExit('Interval must be at least 10 seconds.')
catalog=read('official-vs-both-current-comparison.csv')
targets={x['sku']:x for x in catalog if x['published']=='1' and x['als_current_status']!='category_price_historical_identity_candidate'}
official={x['SKU']:x for x in load_official() if x['_pricing_target']=='yes'}
urls=defaultdict(dict)
def add(sku,url,reason,rank):
 if sku not in targets or not url:return
 # Start with the specifically requested unrefreshed/unmatched group, then
 # return to the separately requested identity-review rows.
 if targets[sku]['als_current_status']=='not_refreshed_or_no_match':rank-=10
 u=key(url);p=urlsplit(u)
 if p.scheme!='https' or p.hostname!='www.alstapingtools.com' or not p.path or p.path=='/':return
 old=urls[u].get(sku)
 if old is None or rank<old['rank']:urls[u][sku]={'sku':sku,'reason':reason,'rank':rank}
for x in read('als-current-category-matches.csv'):add(x['sku'],x['url'],'current_category_identity_review',0)
for x in read('competitor-match-evidence.csv'):
 if x['source']=='als_historical':add(x['dtb_sku'],x['competitor_url'],'legacy_'+x['identity_status'],1 if x['identity_status']=='auto_accept' else 2)
for x in read('als-sitemap-match-candidates.csv'):
 if x['dtb_sku'].upper()!='TAPER':add(x['dtb_sku'],x['candidate_url'],'sitemap_sku_in_slug',3)
for path,sku_field in [(REPO/'docs/catalog_prices/als/als_fallback_pricing_master.csv','dtb_sku'),(REPO/'docs/pricing_engine/reports/live_price_update_report_alstaping.csv','sku')]:
 if path.exists():
  with path.open(encoding='utf-8-sig',newline='') as f:
   for x in csv.DictReader(f):add(x.get(sku_field,''),x.get('source_url',''),'legacy_pricing_evidence',2)
if (HERE/'als-title-discovery-review.csv').exists():
 for x in read('als-title-discovery-review.csv'):add(x['sku'],x['candidate_url'],'title_discovery_review_only',4)
if (HERE/'als-title-code-leads.csv').exists():
 for x in read('als-title-code-leads.csv'):add(x['sku'],x['candidate_url'],'title_code_discovery_review_only',3)
queue=sorted(urls.items(),key=lambda x:(min(z['rank'] for z in x[1].values()),x[0]))
with (HERE/'als-detail-refresh-queue.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['url','official_skus','discovery_reasons','priority']);
 for url,entries in queue:w.writerow([url,' | '.join(entries),' | '.join(x['reason'] for x in entries.values()),min(x['rank'] for x in entries.values())])
covered={sku for entries in urls.values() for sku in entries};missing=sorted(set(targets)-covered)
with (HERE/'als-no-detail-candidate.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['sku','name','brand','als_current_status']);w.writeheader();w.writerows({k:targets[s].get(k,'') for k in w.fieldnames} for s in missing)
print('target rows',len(targets),'with candidate URL',len(covered),'without candidate URL',len(missing),'unique URLs',len(queue),flush=True)
if args.queue_only:raise SystemExit(0)
resultpath=HERE/'als-detail-refresh.jsonl'; done=set()
if resultpath.exists():
 with resultpath.open(encoding='utf-8') as f:
  for line in f:
   try:done.add(json.loads(line)['url'])
   except (ValueError,KeyError):pass
session=requests.Session();session.headers.update({'User-Agent':'GPTBot (Drywall Toolbox competitor price research)','Accept':'text/html,application/xhtml+xml'})
remaining=[(u,e) for u,e in queue if u not in done];pending=remaining[:args.max_pages];stop='running';start=now();cnt=0
def status():
 (HERE/'als-detail-refresh-progress.json').write_text(json.dumps({'started_utc':start,'updated_utc':now(),'stop_reason':stop,'candidate_urls':len(queue),'already_recorded':len(done),'fetched_this_run':cnt,'rows_without_candidate':len(missing),'interval_seconds':args.interval},indent=2),encoding='utf-8')
for u,entries in pending:
 time.sleep(args.interval)
 try:
  r=session.get(u,timeout=30);cnt+=1
  if r.status_code in (403,429):stop='http_'+str(r.status_code)+' retry_after='+str(r.headers.get('Retry-After','not provided'));status();print('STOP',stop,flush=True);break
  s=bs4.BeautifulSoup(r.text,'html.parser');get=lambda sel:(s.select_one(sel).get_text(' ',strip=True) if s.select_one(sel) else '')
  meta=lambda sel:(s.select_one(sel).get('content','') if s.select_one(sel) else '')
  detail={'url':u,'http_status':r.status_code,'observed_utc':now(),'title':get('h1.productView-title'),'retailer_sku':get('[data-product-sku]'),'manufacturer':get('.productView-info-value--cfManufacturer'),'brand':get('.productView-brand a'),'mpn':get('[data-product-mpn]'),'price':meta('meta[property="product:price:amount"]'),'currency':meta('meta[property="product:price:currency"]'),'related_official_skus':list(entries),'decisions':[]}
  for sku,info in entries.items():
   o=official[sku]; maker=detail['manufacturer'] or detail['brand']; makerkey=canonical_brand(maker,'')
   # Manufacturer labels on replacement pages can explicitly indicate a
   # different maker. Never infer away a known third-party label from title.
   thirdparty=any(v in maker.casefold() for v in ('northstar','porter cable')) and not any(v in o['_brand_key'] for v in ('northstar','porter'))
   ids=[detail['mpn'],detail['retailer_sku']];matched=[v for v in ids if v and resolved_identifier(o['_brand_key'],v) in o['_resolved_ids']]
   ident=resolved_identifier(o['_brand_key'],matched[0]) if matched else ''
   d=classify_match(official_name=o['_match_name'],official_brand_key=o['_brand_key'],official_identifiers=sorted(o['_resolved_ids']),competitor_name=detail['title'],competitor_brand_key=makerkey,competitor_identifier=ident)
   state='detail_identity_candidate' if d.status=='auto_accept' and not thirdparty and r.status_code==200 else 'review_or_unavailable'
   tail=re.search(r'(?<![A-Za-z0-9])([0-9]{5,}[A-Za-z]?)\s*$',detail['title'])
   conflict=bool(tail and resolved_identifier(o['_brand_key'],tail.group(1)) not in o['_resolved_ids'])
   if conflict:state='review_current_title_code_conflict'
   detail['decisions'].append({'sku':sku,'status':state,'method':d.method,'contradictions':list(d.contradictions),'current_identifiers':matched,'third_party_label':thirdparty,'discovery':info['reason']})
  with resultpath.open('a',encoding='utf-8') as f:f.write(json.dumps(detail,ensure_ascii=False)+'\n');f.flush()
  done.add(u);status();print(cnt,r.status_code,u,' '.join(d['status'] for d in detail['decisions']),flush=True)
  if cnt%4==0:subprocess.run([sys.executable,str(HERE/'apply_als_detail_results.py')],check=True,stdout=subprocess.DEVNULL)
 except Exception as e:stop=type(e).__name__+': '+str(e);status();print('STOP',stop,flush=True);break
else:
 stop='batch_limit_reached' if len(remaining)>len(pending) else 'all_candidate_urls_processed'
status();subprocess.run([sys.executable,str(HERE/'apply_als_detail_results.py')],check=True);print('DONE',cnt,'stop',stop,flush=True)
