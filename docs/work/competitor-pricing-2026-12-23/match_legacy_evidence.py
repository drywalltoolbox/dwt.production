"""Match official SKU catalog against current All-Wall and historical Al's.

Reuse the legacy brand/identifier and contradiction classifier; preserve source
freshness and record ambiguous/conflicting prices, with no catalog mutations.
"""
import csv,json,sys
from collections import defaultdict,Counter
from decimal import Decimal
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from docs.work.dtb_scraper.dtb.match_official_catalog_to_competitors import load_official
from docs.work.dtb_scraper.dtb.competitor_identity import canonical_identifier,resolved_identifier
from docs.work.dtb_scraper.dtb.competitor_pricing_core import canonical_brand,classify_match

paths={'all_wall_current':HERE/'allwall-api-current.jsonl','als_historical':ROOT/'docs/work/dtb_scraper/dtb/reports/competitor-catalog/als_taping_tools/products.jsonl'}
idx=defaultdict(list)
for source,path in paths.items():
 with path.open(encoding='utf-8') as f:
  for line in f:
   x=json.loads(line); rawid=x.get('api_mpn_raw','') if source=='all_wall_current' else x.get('sku','')
   identifier=canonical_identifier(rawid);brand=canonical_brand(x.get('brand',''),x.get('title',''))
   if identifier:
    x['_source']=source;x['_brand']=brand;x['_id']=resolved_identifier(brand,identifier);idx[x['_id']].append(x)

products=[x for x in load_official() if x['_pricing_target']=='yes'];out=[];evidence=[]
for o in products:
 observations=defaultdict(list);seen=set()
 for ident in o['_resolved_ids']:
  for x in idx.get(ident,[]):
   unique=(x['_source'],x.get('canonical_url') or x.get('url'))
   if unique in seen:continue
   seen.add(unique)
   d=classify_match(official_name=o['_match_name'],official_brand_key=o['_brand_key'],official_identifiers=sorted(o['_resolved_ids']),competitor_name=x.get('title',''),competitor_brand_key=x['_brand'],competitor_identifier=x['_id'])
   if not d.method:continue
   e={'dtb_sku':o['SKU'],'dtb_name':o['Name'],'dtb_brand':o.get('Brands',''),'dtb_published':o.get('Published',''),'source':x['_source'],'identity_status':d.status,'method':d.method,'contradictions':' | '.join(d.contradictions),'competitor_title':x.get('title',''),'competitor_brand':x.get('brand',''),'competitor_identifier':x.get('api_mpn_raw','') if x['_source']=='all_wall_current' else x.get('sku',''),'competitor_price':x.get('price',''),'competitor_availability':x.get('availability',''),'competitor_price_visible':x.get('ispricevisible',''),'competitor_url':x.get('url',''),'observed_utc':x.get('retrieved_at','')}
   observations[x['_source']].append(e);evidence.append(e)
 row={'sku':o['SKU'],'name':o['Name'],'brand':o.get('Brands',''),'type':o.get('Type',''),'published':o.get('Published',''),'official_regular_price':o.get('Regular price',''),'official_sale_price':o.get('Sale price',''),'official_effective_price':o.get('_effective_price',''),'official_price_basis':o.get('_price_basis','')}
 for src in paths:
  allobs=observations[src];accepted=[x for x in allobs if x['identity_status']=='auto_accept' and x['competitor_price']]
  prices=sorted({Decimal(str(x['competitor_price'])) for x in accepted})
  row[src+'_match_count']=len(accepted);row[src+'_review_count']=len(allobs)-len(accepted)
  row[src+'_status']='conflicting_prices' if len(prices)>1 else ('exact_identity_candidate' if prices else ('review' if allobs else 'no_identifier_match'))
  row[src+'_price']=str(prices[0]) if len(prices)==1 else ''
  row[src+'_urls']=' | '.join(x['competitor_url'] for x in accepted)
  row[src+'_observed_utc']=' | '.join(sorted({x['observed_utc'] for x in accepted}))
  row[src+'_availability']=' | '.join(sorted({str(x['competitor_availability']) for x in accepted if x['competitor_availability']}))
  if src=='all_wall_current' and len(prices)==1 and o.get('_effective_price'):
   row['all_wall_price_gap_dollars']=str(Decimal(o['_effective_price'])-Decimal(prices[0]))
  else: row.setdefault('all_wall_price_gap_dollars','')
 out.append(row)
for filename,rows in [('official-vs-competitors-full-catalog.csv',out),('competitor-match-evidence.csv',evidence)]:
 with (HERE/filename).open('w',encoding='utf-8-sig',newline='') as f:
  if rows:
   w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print('official price-owning rows',len(out),'published',sum(x['published']=='1' for x in out))
for source in paths:print(source,dict(Counter(x[source+'_status'] for x in out)))
