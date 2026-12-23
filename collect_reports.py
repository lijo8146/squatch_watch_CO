from pathlib import Path
import requests, time, re, json, csv
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs
from datetime import datetime, timezone

PROJECT=Path(__file__).resolve().parent
OUT=PROJECT/'work'/'snapshots'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
CACHE=PROJECT/'work'/'bfro-cache'
OUT.mkdir(parents=True,exist_ok=True); (OUT/'data').mkdir(exist_ok=True); CACHE.mkdir(exist_ok=True)
S=requests.Session(); S.headers['User-Agent']='ColoradoReportsEducationalStudy/0.1 (cached, sequential public-page collection)'
manifest=[]
def get(url):
    key=re.sub(r'[^a-zA-Z0-9]','_',url)+'.html'
    p=CACHE/key
    if not p.exists():
        time.sleep(.6)
        r=S.get(url,timeout=45); r.raise_for_status(); p.write_bytes(r.content)
    manifest.append({'url':url,'retrieved_utc':datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat()})
    return BeautifulSoup(p.read_bytes(),'html.parser')

base='https://www.bfro.net/GDB/'
state=get(base+'state_listing.asp?state=CO')
county_links={a.get_text(' ',strip=True):urljoin(base,a['href']) for a in state.find_all('a',href=True) if 'show_county_reports.asp' in a['href']}
records={}; articles=[]
for county,url in county_links.items():
    soup=get(url)
    for a in soup.find_all('a',href=True):
        href=a['href']
        if 'show_article.asp' in href: articles.append({'county':county,'url':urljoin(base,href)})
        if 'show_report.asp' not in href: continue
        rid=parse_qs(urlparse(href).query).get('id',[''])[0]
        if rid: records[rid]={'report_id':rid,'county_index':county,'source_url':urljoin(base,href),'index_label':a.get_text(' ',strip=True)}
    print('County',county,'unique reports',len(records),flush=True)
labels=['YEAR','SEASON','MONTH','DATE','STATE','COUNTY','LOCATION DETAILS','NEAREST TOWN','NEAREST ROAD','OBSERVED','ALSO NOTICED','OTHER WITNESSES','OTHER STORIES','TIME AND CONDITIONS','ENVIRONMENT']
pattern=re.compile(r'\b('+ '|'.join(map(re.escape,labels))+r')\s*:')
for n,row in enumerate(records.values(),1):
    soup=get(row['source_url']); text=soup.get_text(' ',strip=True)
    matches=list(pattern.finditer(text))
    for i,m in enumerate(matches):
        key=m.group(1).lower().replace(' ','_')
        if key in row: continue
        val=text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)].strip()
        if key in ['year','season','month','date','state','county','nearest_town','nearest_road','location_details']: row[key]=val
    cl=re.search(r'Report\s*#\s*'+row['report_id']+r'\s*\(Class\s+([ABC])\)',text)
    row['class']=cl.group(1) if cl else ''
    row['location_withheld']=bool(re.search(r'withheld|not (?:be )?disclos|kept private',row.get('location_details',''),re.I))
    # Store descriptive metadata, not witness narratives or personal details.
    row['location_details']='' # Full location text stays only in the private source cache.
    row['retrieved_utc']=manifest[-1]['retrieved_utc']
    if n%15==0: print('Report pages',n,'/',len(records),flush=True)
rows=list(records.values())
(OUT/'data'/'reports.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
with (OUT/'data'/'reports.csv').open('w',newline='',encoding='utf-8') as f:
    fields=list(dict.fromkeys(k for r in rows for k in r)); w=csv.DictWriter(f,fields); w.writeheader(); w.writerows(rows)
(OUT/'data'/'collection_manifest.json').write_text(json.dumps({'pages':manifest,'articles_excluded':articles,'state_total_label':re.search(r'\d+ total listings',state.get_text(' ',strip=True)).group(),'method':'All linked Colorado county indexes; unique BFRO report IDs. A report is not necessarily an independent encounter.'},indent=2),encoding='utf-8')
print('DONE',len(rows),'reports;',len(articles),'article links',flush=True)
