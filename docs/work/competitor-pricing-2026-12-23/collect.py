"""Bounded public-page pricing research; writes snapshots, never mutates stores."""
import csv, datetime, os, re, time, requests, bs4, xml.etree.ElementTree as ET
from urllib.parse import urljoin, unquote

ROOT = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.abspath(os.path.join(ROOT, '../../../products/launch/official/wc-product-export.csv'))
HEADERS = {'User-Agent': 'GPTBot (Drywall Toolbox competitor price research)'}
session = requests.Session(); session.headers.update(HEADERS)
def get(url):
    r = session.get(url, timeout=30); r.raise_for_status(); return r
def write(name, rows, fields):
    with open(os.path.join(ROOT, name), 'w', encoding='utf-8-sig', newline='') as f:
        w=csv.DictWriter(f, fieldnames=fields, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
def norm(s): return re.sub(r'[^a-z0-9]', '', (s or '').lower())
def txt(el): return el.get_text(' ', strip=True) if el else ''

with open(CATALOG, encoding='utf-8-sig', newline='') as f: catalog=list(csv.DictReader(f))
catalog=[r for r in catalog if r['Published']=='1' and r['Type'] in ('simple','variation') and r['SKU']]
stamp=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
allwall=[]; errors=[]
categories=['https://www.all-wall.com/shop-by-brand/tapetech-taping-tools/drywalltools', 'https://www.all-wall.com/shop-by-brand/columbia-taping-tools', 'https://www.all-wall.com/shop-by-brand/usg-sheetrock-drywall-tools']
for base in categories:
    for page in range(1, 31):
        url=base+('?page='+str(page) if page>1 else '')
        try:
            s=bs4.BeautifulSoup(get(url).text,'html.parser'); cards=s.select('.facets-item-cell-grid')
            if not cards: break
            before=len(allwall)
            for c in cards:
                title=txt(c.select_one('[itemprop=name]')); link=c.select_one('meta[itemprop=url]'); price=c.select_one('meta[itemprop=price]'); availability=c.select_one('link[itemprop=availability]')
                if link and price:
                    allwall.append({'source':'all-wall','title':title,'retailer_sku':c.get('data-sku',''),'url':urljoin(base,link.get('content','')),'price':price.get('content',''),'availability':availability.get('href','') if availability else '', 'observed_utc':stamp(),'page':url})
            print('all-wall',base,page,len(allwall)-before,flush=True)
            pages=[int(m.group(1)) for a in s.select('a[href*="page="]') if (m:=re.search(r'[?&]page=(\d+)',a.get('href','')))]
            if not pages or page>=max(pages): break
            time.sleep(1.2)
        except Exception as e: errors.append({'url':url,'error':str(e)}); break
unique={x['url']:x for x in allwall};allwall=list(unique.values())
write('all-wall-category-observations.csv',allwall,['source','title','retailer_sku','url','price','availability','observed_utc','page'])

# A candidate is not a validated same-item match. Manufacturer code must occur
# as an intact token and brand names must be compatible; retail SKU is excluded.
matches=[]
for c in catalog:
    sku=c['SKU']; brand=c['Brands'];
    if len(norm(sku))<4: continue
    pattern=re.compile(r'(?<![A-Za-z0-9])'+re.escape(sku)+r'(?![A-Za-z0-9])',re.I)
    for r in allwall:
        if pattern.search(r['title']):
            matches.append({'dtb_sku':sku,'dtb_name':c['Name'],'dtb_brand':brand,'dtb_snapshot_sale':c['Sale price'],'dtb_snapshot_regular':c['Regular price'],'competitor':'all-wall','competitor_title':r['title'],'competitor_price':r['price'],'competitor_availability':r['availability'],'competitor_url':r['url'],'observed_utc':r['observed_utc'],'classification':'candidate: verify brand, variation, pack, stock and live DTB price'})
write('all-wall-match-candidates.csv',matches,['dtb_sku','dtb_name','dtb_brand','dtb_snapshot_sale','dtb_snapshot_regular','competitor','competitor_title','competitor_price','competitor_availability','competitor_url','observed_utc','classification'])

url='https://www.alstapingtools.com/xmlsitemap.php?type=products&page=1'
try:
    root=ET.fromstring(get(url).content); urls=[x.text for x in root.iter() if x.tag.endswith('loc')]
except Exception as e: errors.append({'url':url,'error':str(e)}); urls=[]
potential=[]
for c in catalog:
    sku=c['SKU']; n=norm(sku)
    if len(n)<5: continue
    for u in urls:
        slug=unquote(u.rstrip('/').split('/')[-1]);
        if re.search(r'(?<![a-z0-9])'+re.escape(sku)+r'(?![a-z0-9])',slug,re.I):
            potential.append({'dtb_sku':sku,'dtb_name':c['Name'],'dtb_brand':c['Brands'],'dtb_snapshot_sale':c['Sale price'],'dtb_snapshot_regular':c['Regular price'],'candidate_url':u,'status':'unverified slug candidate'})
write('als-sitemap-match-candidates.csv',potential,['dtb_sku','dtb_name','dtb_brand','dtb_snapshot_sale','dtb_snapshot_regular','candidate_url','status'])
write('collection-errors.csv',errors,['url','error'])
print('DONE',len(catalog),'catalog rows',len(allwall),'all-wall offers',len(matches),'all-wall candidates',len(urls),'als sitemap urls',len(potential),'als candidates',len(errors),'errors',flush=True)
