"""Small, reusable analysis functions for the notebook and offline map."""
from pathlib import Path
import json, math, re, html
import pandas as pd

HERE = Path(__file__).resolve().parent
COMPARISON_TOWNS = ['Bailey', 'Estes Park', 'Leadville', 'Woodland Park', 'Fairplay',
                    'Pagosa Springs', 'Lake City', 'Steamboat Springs']

def county_summary(reports):
    """Raw counts and descriptive land-area densities for all 64 counties."""
    gaz=pd.read_csv(HERE/'data/colorado_county_gazetteer.csv',dtype={'GEOID':str})
    gaz['county']=gaz.NAME.str.replace(r' County$','',regex=True)
    result=gaz[['county','GEOID','ALAND_SQMI']].rename(columns={'ALAND_SQMI':'land_sq_miles'}).copy()
    counts=reports.groupby('county_index').size()
    result['reports']=result.county.map(counts).fillna(0).astype(int)
    for cls in ('A','B'):
        n=reports[reports['class']==cls].groupby('county_index').size()
        result[f'class_{cls}']=result.county.map(n).fillna(0).astype(int)
    result['reports_per_1000_sq_miles']=1000*result.reports/result.land_sq_miles
    result['count_rank']=result.reports.rank(method='min',ascending=False).astype(int)
    result['density_rank']=result.reports_per_1000_sq_miles.rank(method='min',ascending=False).astype(int)
    return result.sort_values(['reports','county'],ascending=[False,True])

def load_reports():
    df = pd.read_csv(HERE/'data/reports.csv', dtype={'report_id':str}, keep_default_na=False)
    def single_year(value):
        text=str(value).strip()
        if re.fullmatch(r'\d{4}',text): return int(text)
        # One clear year with a month label; retain uncertain dates as missing.
        if re.fullmatch(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4}',text,re.I):
            return int(text[-4:])
        return float('nan')
    df['year_numeric'] = df['year'].apply(single_year)
    return df

def load_places():
    df = pd.read_csv(HERE/'data/colorado_places.csv', dtype={'GEOID':str})
    # Bailey is an unincorporated community, absent from the Census place file.
    # Town reference only; rounded from the GNIS-linked location, not a report coordinate.
    return pd.concat([df, pd.DataFrame([{'place_name':'Bailey','GEOID':'',
        'latitude':39.4055,'longitude':-105.4733}])], ignore_index=True)

def locality_proxies(reports, places):
    """Match publicly named nearest towns, never infer encounter coordinates.

    Multiple recognized towns are left unmatched. Unknown localities are retained
    in the report table, rather than assigned to a county center.
    """
    # Repeated place names cannot be resolved without additional evidence.
    names = places[~places.place_name.duplicated(keep=False)].set_index('place_name')
    normalized = {n:re.sub(r'[^a-z0-9]+',' ', n.lower()).strip() for n in names.index}
    result = []
    for _, row in reports.iterrows():
        raw = str(row['nearest_town'])
        text = re.sub(r'[^a-z0-9]+',' ', raw.lower()).strip()
        text = text.replace('fortgarland','fort garland').replace('canyon city','canon city')
        matches = [n for n,v in normalized.items() if re.search(r'(?<!\w)'+re.escape(v)+r'(?!\w)',text)]
        # Prefer the full name over a substring (Leadville North vs Leadville).
        matches = [n for n in matches if not any(n != m and normalized[n] in normalized[m] for m in matches)]
        record = row.to_dict()
        record.update(proxy_town='', proxy_latitude=None, proxy_longitude=None,
                      proxy_status='unmatched or ambiguous nearest-town label')
        ambiguous=bool(re.search(r'\b(?:between|or|and)\b|/|\b(?:NM|New Mexico)\b',raw,re.I))
        cleaned=re.sub(r'\s+\d{5}$','',text)
        cleaned=re.sub(r'\s+(?:colorado|co)$','',cleaned)
        cleaned=re.sub(r'\s+',' ',cleaned).strip()
        # A substring is insufficient: Monument Lake is not the town Monument.
        if len(matches)==1 and not ambiguous and cleaned==normalized[matches[0]]:
            n=matches[0]; p=names.loc[n]
            record.update(proxy_town=n,proxy_latitude=float(p.latitude),proxy_longitude=float(p.longitude),
                          proxy_status='nearest-town reference; not encounter location')
        result.append(record)
    return pd.DataFrame(result)

def km_between(lat1,lon1,lat2,lon2):
    a,b = math.radians(lat1),math.radians(lat2)
    h = math.sin((b-a)/2)**2 + math.cos(a)*math.cos(b)*math.sin(math.radians(lon2-lon1)/2)**2
    return 6371.0088 * 2 * math.asin(min(1,math.sqrt(h)))

def compare_towns(proxies, places, radii=(10,25,50)):
    """Illustrative town-proxy counts, NOT encounter counts within real buffers."""
    rows=[]
    for town in COMPARISON_TOWNS:
        p=places.set_index('place_name').loc[town]
        subset=proxies[proxies.proxy_town!='']
        distances=[km_between(p.latitude,p.longitude,r.proxy_latitude,r.proxy_longitude) for r in subset.itertuples()]
        row={'town':town,'nearest_town_mentions':int((proxies.proxy_town==town).sum())}
        for radius in radii: row[f'proxy_reports_within_{radius}_km']=sum(d<=radius for d in distances)
        rows.append(row)
    return pd.DataFrame(rows)

def build_map(proxies, places, destination=None):
    """Single-file SVG map: no tiles, CDN, telemetry, or internet requirement."""
    counties=json.loads((HERE/'data/colorado_counties.geojson').read_text())
    rows=proxies.where(pd.notna(proxies),None).to_dict('records')
    payload=json.dumps({'reports':rows,'counties':counties,'county_summary':county_summary(proxies).to_dict('records'),'towns':places[places.place_name.isin(COMPARISON_TOWNS)].to_dict('records')},ensure_ascii=False).replace('</','<\\/')
    template=(HERE/'map_template.html').read_text(encoding='utf-8')
    path=Path(destination) if destination else HERE/'colorado_bigfoot_map.html'
    path.write_text(template.replace('__PAYLOAD__',payload),encoding='utf-8')
    return path

if __name__=='__main__':
    reports=load_reports(); places=load_places(); proxies=locality_proxies(reports,places)
    proxies.to_csv(HERE/'data/reports_with_locality_proxies.csv',index=False)
    compare_towns(proxies,places).to_csv(HERE/'data/town_comparison.csv',index=False)
    county_summary(reports).to_csv(HERE/'data/county_summary.csv',index=False)
    build_map(proxies,places)
    print(f'{len(reports)} reports; {sum(proxies.proxy_town!="")} town-reference matches')
