"""Read a conservative, rate-limited sample of Al's public candidate pages."""
import csv, datetime, os, time, requests, bs4
ROOT=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT,'als-sitemap-match-candidates.csv'),encoding='utf-8-sig',newline='') as f: candidates=list(csv.DictReader(f))
wanted=['CT103','FA280','FA288','FA227','CFB10','FFB5-8','FFB9-10','CTA01TT','16TT90','15TTE','CA07TT','90TT','XHTT','07TT','CT42TT','CF25TT']
session=requests.Session();session.headers['User-Agent']='GPTBot (Drywall Toolbox competitor price research)'
rows=[]; path=os.path.join(ROOT,'als-page-sample.csv')
fields=['dtb_sku','dtb_name','dtb_brand','dtb_snapshot_sale','title','retailer_sku','manufacturer','price','currency','availability_text','url','observed_utc','status']
for sku in wanted:
    hits=[x for x in candidates if x['dtb_sku']==sku]
    if not hits: continue
    x=hits[0];url=x['candidate_url']
    try:
        r=session.get(url,timeout=25);r.raise_for_status();s=bs4.BeautifulSoup(r.text,'html.parser')
        t=lambda q:(s.select_one(q).get_text(' ',strip=True) if s.select_one(q) else '')
        meta=lambda q:(s.select_one(q).get('content','') if s.select_one(q) else '')
        row={'dtb_sku':sku,'dtb_name':x['dtb_name'],'dtb_brand':x['dtb_brand'],'dtb_snapshot_sale':x['dtb_snapshot_sale'],'title':t('h1.productView-title'),'retailer_sku':t('[data-product-sku]'),'manufacturer':t('.productView-info-value--cfManufacturer'),'price':meta('meta[property="product:price:amount"]'),'currency':meta('meta[property="product:price:currency"]'),'availability_text':t('.productView-availability'),'url':url,'observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'status':'review product identity, manufacturer and pack'}
    except Exception as e: row={'dtb_sku':sku,'url':url,'status':'error: '+str(e)}
    rows.append(row)
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    print(sku,row.get('title',''),row.get('manufacturer',''),row.get('price',''),flush=True)
    time.sleep(10)
