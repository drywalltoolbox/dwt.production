"""Validate priority All-Wall API gap observations against public detail pages."""
import csv,datetime,json,sys,time,re
from decimal import Decimal
from pathlib import Path
import requests,bs4
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'docs/work/dtb_scraper/dtb'))
from competitor_catalog_scraper import extract_product_record,SITES
from competitor_identity import canonical_identifier

with (HERE/'official-vs-competitors-full-catalog.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
candidates=[x for x in rows if x['published']=='1' and x['all_wall_current_status']=='exact_identity_candidate' and x['all_wall_price_gap_dollars'] and x['all_wall_current_urls']]
above=sorted([x for x in candidates if Decimal(x['all_wall_price_gap_dollars'])>Decimal('.01')],key=lambda x:Decimal(x['all_wall_price_gap_dollars']),reverse=True)[:15]
below=sorted([x for x in candidates if Decimal(x['all_wall_price_gap_dollars'])<Decimal('-.01')],key=lambda x:Decimal(x['all_wall_price_gap_dollars']))[:15]
selected=above+below;out=[];s=requests.Session();s.headers['User-Agent']='GPTBot (Drywall Toolbox competitor price research)'
path=HERE/'allwall-gap-detail-validation.csv'; stop='completed'
def save():
 if not out:return
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
for row in selected:
 sku=row['sku'];url=row['all_wall_current_urls'].split(' | ')[0]
 result={'sku':sku,'official_name':row['name'],'official_price':row['official_effective_price'],'api_price':row['all_wall_current_price'],'api_gap_dollars':row['all_wall_price_gap_dollars'],'api_availability':row['all_wall_current_availability'],'url':url,'http_status':'','detail_title':'','detail_brand':'','detail_mpn':'','detail_price':'','detail_availability':'','detail_observed_utc':'','check_status':'','source_hash':''}
 try:
  r=s.get(url,timeout=25);result['http_status']=r.status_code
  if r.status_code in (403,429):result['check_status']='rate_or_access_limited';out.append(result);save();stop='HTTP '+str(r.status_code);break
  r.raise_for_status();p=extract_product_record(SITES['all_wall'],r.url,r.text)
  if not p.price:
   soup=bs4.BeautifulSoup(r.text,'html.parser');node=soup.select_one('.product-views-price-exact meta[itemprop="price"]')
   if node:p.price=node.get('content','')
  result.update({'detail_title':p.title,'detail_brand':p.brand,'detail_mpn':p.mpn,'detail_price':p.price,'detail_availability':p.availability,'detail_observed_utc':p.retrieved_at,'source_hash':p.source_hash})
  if not p.price:result['check_status']='detail_price_missing'
  elif Decimal(str(p.price))!=Decimal(str(row['all_wall_current_price'])):result['check_status']='price_changed_or_mismatch'
  elif p.mpn.casefold()!=sku.casefold():result['check_status']='page_mpn_differs_from_dtb_sku_review_alias'
  else:result['check_status']='price_and_mpn_confirmed_review_configuration'
  tail=re.search(r'(?<![A-Za-z0-9])([0-9]{5,}[A-Za-z]?)\s*$',p.title)
  if tail and canonical_identifier(tail.group(1))!=canonical_identifier(p.mpn):result['check_status']='detail_title_code_differs_from_mpn_review'
 except Exception as e:result['check_status']='error '+type(e).__name__
 out.append(result);save();print(sku,result['check_status'],flush=True);time.sleep(1.5)
print('DONE',len(out),'of',len(selected),stop,flush=True)
