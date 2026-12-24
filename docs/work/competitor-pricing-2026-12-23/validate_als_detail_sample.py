"""Validate a small sample of Al's category observations on detail pages."""
import csv,datetime,re,sys,time
from decimal import Decimal
from pathlib import Path
import requests,bs4
HERE=Path(__file__).resolve().parent
with (HERE/'als-current-category-matches.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
c=[x for x in rows if x['published']=='1' and x['identity_status']=='current_price_historical_identifier_candidate' and x['current_price'] and x['dtb_minus_als']]
a=sorted([x for x in c if Decimal(x['dtb_minus_als'])>Decimal('.01')],key=lambda x:Decimal(x['dtb_minus_als']),reverse=True)[:3]
b=sorted([x for x in c if Decimal(x['dtb_minus_als'])<Decimal('-.01')],key=lambda x:Decimal(x['dtb_minus_als']))[:3]
sel=a+b;out=[];s=requests.Session();s.headers['User-Agent']='GPTBot (Drywall Toolbox competitor price research)'
for x in sel:
 time.sleep(15);r=s.get(x['url'],timeout=30);entry={'dtb_sku':x['sku'],'url':x['url'],'category_price':x['current_price'],'http_status':r.status_code,'detail_price':'','detail_sku':'','detail_manufacturer':'','detail_title':'','result':'','observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
 if r.status_code in (403,429):entry['result']='rate_or_access_limited';out.append(entry);break
 if r.status_code!=200:entry['result']='http_error';out.append(entry);continue
 soup=bs4.BeautifulSoup(r.text,'html.parser');price=soup.select_one('meta[property="product:price:amount"]');name=soup.select_one('h1.productView-title');sku=soup.select_one('[data-product-sku]');brand=soup.select_one('.productView-info-value--cfManufacturer')
 txt=lambda t:t.get_text(' ',strip=True) if t else ''
 entry.update({'detail_price':price.get('content','') if price else '','detail_sku':txt(sku),'detail_manufacturer':txt(brand),'detail_title':txt(name)})
 try:entry['result']='price_agrees_identity_review' if Decimal(entry['detail_price'])==Decimal(entry['category_price']) else 'price_mismatch'
 except Exception:entry['result']='price_missing'
 out.append(entry)
 with (HERE/'als-detail-sample-validation.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
 print(x['sku'],entry['result'],entry['detail_sku'],flush=True)
if out:
 with (HERE/'als-detail-sample-validation.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
print('DONE',len(out),'of',len(sel),flush=True)
