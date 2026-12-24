"""Find review-only same-brand Al's URL leads for rows lacking identifier leads."""
import csv,json,sys,re
from collections import defaultdict
from pathlib import Path
from rapidfuzz import fuzz,process
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from docs.work.dtb_scraper.dtb.match_official_catalog_to_competitors import load_official
from docs.work.dtb_scraper.dtb.competitor_pricing_core import canonical_brand,canonical_text
with (HERE/'als-no-detail-candidate.csv').open(encoding='utf-8-sig',newline='') as f:missing=list(csv.DictReader(f))
official={x['SKU']:x for x in load_official()}; sources={}
archive=ROOT/'docs/work/dtb_scraper/dtb/reports/competitor-catalog/als_taping_tools/products.jsonl'
with archive.open(encoding='utf-8') as f:
 for line in f:
  x=json.loads(line);url=x.get('canonical_url') or x.get('url');
  if url:sources[url]={'url':url,'title':x.get('title',''),'brand':x.get('brand',''),'source':'2026-09 legacy archive'}
with (HERE/'als-category-observations.csv').open(encoding='utf-8-sig',newline='') as f:
 for x in csv.DictReader(f):sources[x['url']]={'url':x['url'],'title':x['title'],'brand':x['brand_text'],'source':'current category listing'}
groups=defaultdict(list)
for x in sources.values():
 brand=canonical_brand(x['brand'],'');title=canonical_text(x['title'],remove_brand=True)
 if brand and title:groups[brand].append((title,x))
results=[];code_results=[]
for item in missing:
 o=official.get(item['sku']);
 if not o:continue
 opts=groups.get(o['_brand_key'],[]);query=canonical_text(o['_match_name'],remove_brand=True)
 if len(query)<8 or not opts:continue
 sku=item['sku']
 if len(sku)>=4 and any(c.isdigit() for c in sku):
  pattern=re.compile(r'(?<![a-zA-Z0-9])'+re.escape(sku)+r'(?![a-zA-Z0-9])',re.I)
  for _,v in opts:
   if pattern.search(v['title']):code_results.append({'sku':sku,'official_name':o['Name'],'brand':item['brand'],'candidate_title':v['title'],'candidate_url':v['url'],'source':v['source'],'status':'title identifier discovery only; confirm on current detail page'})
 scored=process.extract(query,[v[0] for v in opts],scorer=fuzz.ratio,limit=3,score_cutoff=88)
 for title,score,i in scored:
  v=opts[i][1];results.append({'sku':item['sku'],'official_name':o['Name'],'brand':item['brand'],'candidate_title':v['title'],'candidate_url':v['url'],'title_similarity':round(score,1),'source':v['source'],'status':'discovery only; exact current identifier and manufacturer required'})
if results:
 with (HERE/'als-title-discovery-review.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
if code_results:
 with (HERE/'als-title-code-leads.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=code_results[0]);w.writeheader();w.writerows(code_results)
print('missing rows',len(missing),'with title leads',len(set(x['sku'] for x in results)),'title-code leads',len(set(x['sku'] for x in code_results)))
