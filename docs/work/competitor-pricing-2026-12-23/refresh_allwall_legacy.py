"""Refresh All-Wall's public catalog using the existing DTB SuiteCommerce parser.

Read only; checkpoints after every page; does not auto-enrich, retry 429, or
modify the canonical catalog. Completeness is assessed explicitly in metadata.
"""
import csv, datetime, hashlib, json, os, sys, time
from pathlib import Path
import requests
from urllib.parse import urlparse, parse_qs

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
sys.path.insert(0,str(REPO/'docs/work/dtb_scraper/dtb'))
from competitor_catalog_scraper import SITES, record_from_suitecommerce_item
from dataclasses import asdict

ENDPOINT='https://www.all-wall.com/api/cacheable/items'
HEADERS={'User-Agent':'GPTBot (Drywall Toolbox competitor price research)','Accept':'application/json'}
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
rows=[]; pages=[]; ids=set(); expected=None; offset=0; limit=100; reason='unknown'; begin=now()
with requests.Session() as s:
 s.headers.update(HEADERS)
 while offset<10000:
  try:
   r=s.get(ENDPOINT,params={'fieldset':'details','limit':limit,'offset':offset},timeout=45)
   if r.status_code in (403,429): reason='access_or_rate_limited_'+str(r.status_code);break
   r.raise_for_status(); payload=r.json(); items=payload.get('items')
   if not isinstance(items,list):reason='invalid_payload';break
   if expected is None:expected=payload.get('total')
   pages.append({'offset':offset,'count':len(items),'total':payload.get('total'),'at':now(),'sha256':hashlib.sha256(r.content).hexdigest()})
   for item in items:
    key=str(item.get('internalid',''))
    if key in ids or not key:continue
    ids.add(key); obj=asdict(record_from_suitecommerce_item(SITES['all_wall'],ENDPOINT,item))
    obj.update({'retailer_internal_id':key,'isinstock':item.get('isinstock'),'ispurchasable':item.get('ispurchasable'),'ispricevisible':item.get('ispricevisible'),'currency':'USD','api_mpn_raw':item.get('mpn',''),'manufacturer_raw':item.get('manufacturer','')})
    rows.append(obj)
   with open(HERE/'allwall-api-current.jsonl','w',encoding='utf-8') as out:
    for obj in rows:out.write(json.dumps(obj,ensure_ascii=False)+'\n')
   with open(HERE/'allwall-api-progress.json','w',encoding='utf-8') as out:json.dump({'started_utc':begin,'last_page_utc':now(),'expected_initial':expected,'pages':pages,'unique_items':len(rows),'status':'running'},out,indent=2)
   print('offset',offset,'received',len(items),'unique',len(rows),'total',payload.get('total'),flush=True)
   if not items:reason='empty_page';break
   next_links=[x.get('href','') for x in payload.get('links',[]) if x.get('rel')=='next']
   if not next_links:reason='no_next_link';break
   next_url=next_links[0]; parsed=urlparse(next_url)
   if parsed.scheme!='https' or parsed.hostname!='www.all-wall.com' or parsed.path!='/api/cacheable/items':reason='unexpected_next_link';break
   next_offset=int(parse_qs(parsed.query).get('offset',['-1'])[0])
   if next_offset<=offset:reason='invalid_next_offset';break
   offset=next_offset
   time.sleep(1.2)
  except Exception as e:reason=type(e).__name__+': '+str(e);break

fields=['retailer_internal_id','title','brand','sku','mpn','api_mpn_raw','price','regular_price','sale_price','currency','isinstock','ispurchasable','ispricevisible','url','retrieved_at','parse_method']
with open(HERE/'allwall-api-current.csv','w',encoding='utf-8-sig',newline='') as out:
 w=csv.DictWriter(out,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
meta={'started_utc':begin,'finished_utc':now(),'expected_initial':expected,'reported_totals':sorted(set(str(x['total']) for x in pages)),'unique_items':len(rows),'page_count':len(pages),'stop_reason':reason,'count_complete':reason=='no_next_link' and len(rows)==expected,'missing_mpn':sum(not r.get('mpn') for r in rows),'missing_price':sum(not r.get('price') for r in rows),'pages':pages}
with open(HERE/'allwall-api-progress.json','w',encoding='utf-8') as out:json.dump(meta,out,indent=2)
print(json.dumps({k:v for k,v in meta.items() if k!='pages'}),flush=True)
