"""Join observed prices to live WooCommerce, retaining match uncertainty."""
import csv,json,os,re
from decimal import Decimal,InvalidOperation
ROOT=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT,'all-wall-match-candidates.csv'),encoding='utf-8-sig',newline='') as f: candidates=list(csv.DictReader(f))
with open(os.path.join(ROOT,'live-woocommerce-sku-lookups.json'),encoding='utf-8') as f: live=json.load(f)
by={x['sku']:x for x in live['rows']};rows=[]
for c in candidates:
 sku=c['dtb_sku']; source=by.get(sku,{}); products=[p for p in source.get('products',[]) if p['sku']==sku]
 if len(products)!=1: continue
 p=products[0]; title=c['competitor_title']; brand=c['dtb_brand'];
 # Hyphens remain part of a model to avoid matching 07TT with 07TT-C.
 # A component code inside a bundle or an accessory title is not the offer's
 # model. Require the entire SKU at the end of the public listing title.
 exact=bool(re.search(r'(?<![a-z0-9-])'+re.escape(sku)+r'\s*$',title,re.I))
 brand_ok=brand.lower().replace(' tools','') in title.lower()
 if not exact or not brand_ok or sku.upper()=='TAPER': continue
 try: ours=Decimal(p['price']); theirs=Decimal(c['competitor_price']); gap=ours-theirs
 except (InvalidOperation,ValueError,TypeError): continue
 rows.append({'dtb_sku':sku,'dtb_product_id':p['id'],'dtb_name':p['name'],'dtb_price':str(ours),'dtb_stock':p['stock_status'],'dtb_url':p['permalink'],'competitor_title':title,'competitor_price':str(theirs),'gap_dollars':str(gap),'gap_percent':str(round(gap/theirs*100,2)) if theirs else '', 'competitor_availability':c['competitor_availability'],'competitor_url':c['competitor_url'],'competitor_observed_utc':c['observed_utc'],'dtb_observed_utc':live['retrieved_at'],'status':'model and brand text agree; verify configuration, pack, product page and stock before pricing'})
fields=['dtb_sku','dtb_product_id','dtb_name','dtb_price','dtb_stock','dtb_url','competitor_title','competitor_price','gap_dollars','gap_percent','competitor_availability','competitor_url','competitor_observed_utc','dtb_observed_utc','status']
with open(os.path.join(ROOT,'all-wall-live-model-comparison.csv'),'w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print('comparison rows',len(rows),'unique sku',len(set(r['dtb_sku'] for r in rows)))
print('above',sum(Decimal(r['gap_dollars'])>Decimal('.01') for r in rows),'within one cent',sum(abs(Decimal(r['gap_dollars']))<=Decimal('.01') for r in rows),'below',sum(Decimal(r['gap_dollars'])<Decimal('-.01') for r in rows))
for r in sorted(rows,key=lambda r:abs(Decimal(r['gap_dollars'])),reverse=True)[:20]:print(r['dtb_sku'],r['dtb_name'],r['dtb_price'],r['competitor_price'],r['gap_dollars'],r['competitor_availability'])
