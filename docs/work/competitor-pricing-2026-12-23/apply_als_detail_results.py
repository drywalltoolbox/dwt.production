"""Merge checkpointed live Al's detail observations without editing source data."""
import csv,json,collections
from decimal import Decimal,InvalidOperation
from pathlib import Path
HERE=Path(__file__).resolve().parent
with (HERE/'official-vs-both-current-comparison.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
by=collections.defaultdict(list);path=HERE/'als-detail-refresh.jsonl'
if path.exists():
 with path.open(encoding='utf-8') as f:
  for line in f:
   x=json.loads(line)
   for d in x.get('decisions',[]):by[d['sku']].append((x,d))
review=[]
for sku,observations in by.items():
 for x,d in observations:
  if d['status']=='detail_identity_candidate':continue
  review.append({'dtb_sku':sku,'detail_title':x['title'],'retailer_sku':x['retailer_sku'],'manufacturer':x['manufacturer'],'detail_price':x['price'],'currency':x['currency'],'decision':d['status'],'contradictions':' | '.join(d['contradictions']),'third_party_label':d['third_party_label'],'url':x['url'],'observed_utc':x['observed_utc']})
if review:
 with (HERE/'als-detail-identity-review.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=review[0].keys());w.writeheader();w.writerows(review)
for row in rows:
 observations=by.get(row['sku'],[]);approved=[]
 for x,d in observations:
  try:p=Decimal(x['price'])
  except (InvalidOperation,KeyError):continue
  if d['status']=='detail_identity_candidate' and x['currency']=='USD' and p>0:approved.append((x,d,p))
 prices=sorted({v[2] for v in approved});row['als_detail_status']='not_checked'
 if len(prices)>1:row['als_detail_status']='conflicting_detail_prices'
 elif len(prices)==1:row['als_detail_status']='detail_identity_candidate'
 elif observations:row['als_detail_status']='detail_review_or_unavailable'
 row['als_detail_price']=str(prices[0]) if len(prices)==1 else ''
 row['als_detail_gap_dollars']=str(Decimal(row['official_effective_price'])-prices[0]) if len(prices)==1 and row['official_effective_price'] else ''
 row['als_detail_urls']=' | '.join(x['url'] for x,_,_ in approved)
 row['als_detail_observed_utc']=' | '.join(sorted({x['observed_utc'] for x,_,_ in approved}))
 row['als_detail_review_count']=len(observations)-len(approved)
with (HERE/'official-vs-competitors-detail-audited.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
published=[x for x in rows if x['published']=='1'];print('published detail status',dict(collections.Counter(x['als_detail_status'] for x in published)))
