"""Join current category prices to archived product identities by exact URL."""
import csv,re,sys
from pathlib import Path
from urllib.parse import urlsplit
from decimal import Decimal, InvalidOperation
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from docs.work.dtb_scraper.dtb.match_official_catalog_to_competitors import load_official
from docs.work.dtb_scraper.dtb.competitor_identity import resolved_identifier
from docs.work.dtb_scraper.dtb.competitor_pricing_core import canonical_brand,classify_match
def read(n):
 with (HERE/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def key(u):
 p=urlsplit(u);return p.netloc.lower()+p.path.rstrip('/').lower()
observations={key(x['url']):x for x in read('als-category-observations.csv')}
evidence=[x for x in read('competitor-match-evidence.csv') if x['source']=='als_historical']
official={x['SKU']:x for x in load_official() if x['_pricing_target']=='yes'};out=[]
for h in evidence:
 x=observations.get(key(h['competitor_url']));o=official.get(h['dtb_sku'])
 if not x or not o:continue
 brand=canonical_brand(x['brand_text'],x['title']);ident=resolved_identifier(brand,h['competitor_identifier'])
 d=classify_match(official_name=o['_match_name'],official_brand_key=o['_brand_key'],official_identifiers=sorted(o['_resolved_ids']),competitor_name=x['title'],competitor_brand_key=brand,competitor_identifier=ident)
 # The historical retailer SKU is not proof of today's MPN. Treat even clean
 # model/brand/URL matches as candidates until their detail pages are checked.
 status='current_price_historical_identifier_candidate' if d.status=='auto_accept' and h['identity_status']=='auto_accept' else 'identity_review'
 # Numeric manufacturer codes printed at the end of the *current* title are
 # independent evidence. Do not trust an old URL-to-SKU mapping when the
 # title now ends in a different unapproved identifier.
 tail=re.search(r'(?<![A-Za-z0-9])([0-9]{5,}[A-Za-z]?)\s*$',x['title'])
 tail_conflict=bool(tail and resolved_identifier(brand,tail.group(1)) not in o['_resolved_ids'])
 if tail_conflict:status='identity_review_current_title_code_conflict'
 values=re.findall(r'\$\s*([\d,]+(?:\.\d{1,2})?)',x['price_text'])
 price=values[0].replace(',','') if len(values)==1 else ''
 if re.search(r'\b(from|starting|as low as)\b',x['price_text'],re.I):price='';status='price_range_review'
 try:gap=str(Decimal(o['_effective_price'])-Decimal(price)) if price and o['_effective_price'] else ''
 except InvalidOperation:price='';gap=''
 out.append({'sku':o['SKU'],'dtb_name':o['Name'],'dtb_brand':o.get('Brands',''),'published':o.get('Published',''),'official_price':o.get('_effective_price',''),'als_listing_title':x['title'],'als_category_brand':x['brand_text'],'historical_retailer_sku':h['competitor_identifier'],'legacy_identity_utc':h['observed_utc'],'current_price':price,'dtb_minus_als':gap,'price_observed_utc':x['observed_utc'],'url':x['url'],'category_url':x['category_url'],'identity_status':status,'contradictions':' | '.join(d.contradictions)+(' | current_title_code_conflict:'+tail.group(1) if tail_conflict else ''),'price_text':x['price_text']})
if out:
 with (HERE/'als-current-category-matches.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
print('observations',len(observations),'joined rows',len(out),'clean candidates',sum(x['identity_status']=='current_price_historical_identifier_candidate' for x in out))
