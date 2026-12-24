"""Augment the full official comparison with current Al's category evidence."""
import csv,collections,re,sys
from decimal import Decimal
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from docs.work.dtb_scraper.dtb.competitor_identity import resolved_identifier
from docs.work.dtb_scraper.dtb.competitor_pricing_core import canonical_brand
def read(name):
 with (HERE/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
catalog=read('official-vs-competitors-full-catalog.csv');matches=read('als-current-category-matches.csv');by=collections.defaultdict(list)
with (HERE.parents[2]/'products/launch/official/dtb_official_catalog.csv').open(encoding='utf-8-sig',newline='') as f:
 source={x['SKU']:x for x in csv.DictReader(f) if x.get('SKU')}
for m in matches:by[m['sku']].append(m)
allwall_review=collections.defaultdict(list)
als_details={x['dtb_sku']:x for x in read('als-detail-sample-validation.csv')} if (HERE/'als-detail-sample-validation.csv').exists() else {}
for e in read('competitor-match-evidence.csv'):
 if e['source']!='all_wall_current' or e['identity_status']!='auto_accept':continue
 tail=re.search(r'(?<![A-Za-z0-9])([0-9]{5,}[A-Za-z]?)\s*$',e['competitor_title'])
 brand=canonical_brand(e['competitor_brand'],e['competitor_title'])
 if tail and resolved_identifier(brand,tail.group(1))!=resolved_identifier(brand,e['competitor_identifier']):allwall_review[e['dtb_sku']].append(tail.group(1))
for row in catalog:
 original=source.get(row['sku'],{})
 scheduled=bool(original.get('Date sale price starts') or original.get('Date sale price ends'))
 row['official_sale_schedule_review']='scheduled sale: verify current WooCommerce price' if scheduled else ''
 if scheduled:
  row['official_effective_price']=''
  row['official_price_basis']='scheduled_sale_requires_verification'
  row['all_wall_price_gap_dollars']=''
 if row['sku'] in allwall_review:
  row['all_wall_current_status']='title_mpn_conflict_review'
  row['all_wall_price_gap_dollars']=''
 row['all_wall_title_code_review']=' | '.join(allwall_review[row['sku']])
 m=by[row['sku']];approved=[x for x in m if x['identity_status']=='current_price_historical_identifier_candidate' and x['current_price']]
 prices=sorted({Decimal(x['current_price']) for x in approved});
 row['als_current_status']='conflicting_prices' if len(prices)>1 else ('category_price_historical_identity_candidate' if prices else ('review' if m else 'not_refreshed_or_no_match'))
 row['als_current_candidate_count']=len(approved);row['als_current_review_count']=len(m)-len(approved)
 row['als_current_price']=str(prices[0]) if len(prices)==1 else ''
 row['als_current_price_gap_dollars']=str(Decimal(row['official_effective_price'])-prices[0]) if len(prices)==1 and row['official_effective_price'] else ''
 row['als_current_urls']=' | '.join(x['url'] for x in approved)
 row['als_current_observed_utc']=' | '.join(sorted({x['price_observed_utc'] for x in approved}))
 detail=als_details.get(row['sku'],{}); detail_maker=detail.get('detail_manufacturer','')
 row['als_detail_manufacturer']=detail_maker
 if detail_maker and any(x in detail_maker.casefold() for x in ('northstar','porter cable')) and not any(x in row['brand'].casefold() for x in ('northstar','porter cable')):
  row['als_current_status']='detail_manufacturer_conflict_review'
  row['als_current_price_gap_dollars']=''
with (HERE/'official-vs-both-current-comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=catalog[0].keys());w.writeheader();w.writerows(catalog)
pub=[x for x in catalog if x['published']=='1'];print('all rows',len(catalog),'published',len(pub),'als statuses',dict(collections.Counter(x['als_current_status'] for x in pub)))
