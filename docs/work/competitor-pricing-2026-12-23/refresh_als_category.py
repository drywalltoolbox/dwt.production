"""Refresh public Al's category prices conservatively, stopping on rate limits.

The legacy page archive supplies identifiers; category price data is retained
separately and must be joined by exact product URL, never by a guessed title.
"""
import csv,datetime,json,time,sys,requests,bs4
from pathlib import Path
from urllib.parse import urljoin,urlparse,parse_qs
ROOT=Path(__file__).resolve().parent
seeds=['https://www.alstapingtools.com/tapetech/','https://www.alstapingtools.com/tapetech-parts/','https://www.alstapingtools.com/columbia-taping-tools/','https://www.alstapingtools.com/columbia-parts/','https://www.alstapingtools.com/usg-sheetrock/','https://www.alstapingtools.com/dura-stilts/','https://www.alstapingtools.com/dura-stilt-parts/','https://www.alstapingtools.com/level5-parts/']
stamp=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
rows={};pages=[];stop='completed_selected_brands';start=stamp()
s=requests.Session();s.headers.update({'User-Agent':'GPTBot (Drywall Toolbox competitor price research)','Accept':'text/html,application/xhtml+xml'})
def txt(el):return el.get_text(' ',strip=True) if el else ''
def save():
 fields=['url','title','brand_text','price','price_text','availability_text','observed_utc','category_url','product_id']
 with (ROOT/'als-category-observations.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows.values())
 with (ROOT/'als-category-progress.json').open('w',encoding='utf-8') as f:json.dump({'started_utc':start,'updated_utc':stamp(),'stop_reason':stop,'pages':pages,'distinct_product_urls':len(rows)},f,indent=2)
for seed in seeds:
 page=1
 while page<=50:
  url=seed+('?'+'page='+str(page) if page>1 else '')
  time.sleep(15)
  try:
   r=s.get(url,timeout=30)
   if r.status_code in (403,429):stop='http_'+str(r.status_code)+' retry_after='+str(r.headers.get('Retry-After','not provided'));print('STOP',url,stop,flush=True);save();sys.exit(0)
   r.raise_for_status();soup=bs4.BeautifulSoup(r.text,'html.parser');cards=soup.select('article.card'); count=0
   for card in cards:
    link=card.select_one('h3.card-title a, h4.card-title a, .card-title a');
    if not link: continue
    product=urljoin(url,link.get('href',''));parsed=urlparse(product)
    if parsed.scheme!='https' or parsed.hostname!='www.alstapingtools.com':continue
    price=card.select_one('[data-product-price-without-tax]') or card.select_one('.price--withoutTax')
    priceval=txt(price);raw=''.join(ch for ch in priceval if ch.isdigit() or ch=='.')
    brand=card.select_one('[data-test-info-type="brandName"]') or card.select_one('.card-text')
    pid=card.select_one('[data-product-id]')
    rows[product]={'url':product,'title':txt(link),'brand_text':txt(brand),'price':raw,'price_text':priceval,'availability_text':txt(card.select_one('.card-soldOut, .card-stock, [data-test-info-type="stock"]')),'observed_utc':stamp(),'category_url':url,'product_id':pid.get('data-product-id','') if pid else ''};count+=1
   next_url=None
   for a in soup.select('a[href]'):
    href=urljoin(url,a.get('href','')); pp=urlparse(href);qs=parse_qs(pp.query)
    if pp.hostname=='www.alstapingtools.com' and pp.path.rstrip('/')==urlparse(seed).path.rstrip('/') and qs.get('page')==[str(page+1)]:next_url=href;break
   pages.append({'url':url,'status':r.status_code,'cards':len(cards),'parsed':count,'observed_utc':stamp(),'next_page_found':bool(next_url)})
   print(seed,'page',page,'cards',len(cards),'parsed',count,'total_urls',len(rows),'next',bool(next_url),flush=True);save()
   if not next_url:break
   page+=1
  except Exception as e:stop=type(e).__name__+': '+str(e);print('STOP',stop,flush=True);save();sys.exit(1)
save();print('DONE',len(rows),'pages',len(pages),flush=True)
