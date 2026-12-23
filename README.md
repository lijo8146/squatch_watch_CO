# Squatch Watch: Park County, Colorado

**Does Park County stand out in Colorado's published Bigfoot reports?** A playful geography investigation for a scientist who loves Bigfoot and lives in Park County.                       

## Start exploring

Open [the interactive map](https://lijo8146.github.io/squatch_watch_CO/) in a browser. It starts on Park County and its 13 reports. Switch to all Colorado counties, compare counts with reports per land area, filter by class or encounter year, and follow links to the accounts. The report table is an alternative to selecting map features.

The map is one file and works offline: no installation, accounts, map tiles, external libraries, or uploads. Clicking a BFRO link uses the internet.

Open [the executed notebook](colorado_bigfoot.ipynb) for reproducible analysis, figures, and teaching questions. GitHub can render its saved outputs. The map and notebook share [analysis.py](analysis.py).

![Park County compared by count and land-area density](figures/park_county_comparison.png)

## Findings

- **131 unique report pages in 37 counties**, with reported encounter years spanning 1926-2026. Collected December 22, 2026.
- BFRO's **134 listings** include three article entries; excluding these explains the difference.
- **Park leads by count with 13 reports**, about 9.9% of the collection. Teller has nine; Conejos, El Paso, Lake, and Larimer each have eight.
- **Park ranks sixth by land-area density**, about **5.9 reports per 1,000 land square miles**. Lake and Teller lead this measure.
- Park has **three class A and ten class B reports**, dated 1972-2018 in this snapshot. The notebook compares class and time subsets.


## Methods and limits

County analysis is primary. Counts use the county index where BFRO lists each report; all 64 counties are included. Zero means no report in this collection. Land-area densities use the **2025 Census County Gazetteer**, not area calculated from longitude/latitude polygons. Reference geography does not reconstruct historical boundaries.

Unique IDs remove duplicate database pages, not necessarily duplicate events. Different IDs can describe related or corroborating accounts; these have not been merged into independent encounters. BFRO classes are source categories only. Class B can include ambiguous visual reports.

Encounter years and original date labels are retained separately from retrieval timestamps. A single explicit year, including a month-plus-year label, supports filtering. Ranges, approximate dates, and decade labels stay in unfiltered totals but are excluded from year-filtered subsets. Source inconsistencies remain. Ties share the minimum county rank (competition ranking).

Voluntary submission, publication selection, recreation, roads, habitat, storytelling, and reporting behavior can all affect the pattern.                                      

**Optional town references:** a conservative matcher accepts complete, nonduplicated Census place labels after removing a trailing state/ZIP code. A rounded Bailey reference is added. **70 reports match; 61 remain unmatched or ambiguous.** Multi-town descriptions, repeated names, non-Census communities, landmarks, and narrative labels are unresolved. Original labels remain visible. Points refer to towns; withheld locations remain withheld. No witness names, addresses, full narratives, or encounter coordinates are redistributed.

The appendix's 10/25/50 km proxy counts demonstrate scale sensitivity. Comparison communities were chosen before calculating those counts: Bailey, Estes Park, Leadville, Woodland Park, Fairplay, Pagosa Springs, Lake City, and Steamboat Springs. This is a nonrandom teaching comparison with overlapping circles.

## Run or change it

From this folder, in your preferred Python environment:

```text
python -m pip install -r requirements.txt
jupyter notebook colorado_bigfoot.ipynb
```

JupyterLab or VS Code also works. Package installation needs internet; analysis can run offline. Rebuild the derived CSVs and HTML with `python analysis.py`.

Optional collection: `python collect_reports.py` makes sequential, delayed, cached requests to about 170 public BFRO pages on a first run. It writes a new dated folder under `work/snapshots/` and caches source HTML in ignored `work/bfro-cache/`. Review a new snapshot before deliberately replacing report files and rebuilding. Cached pages are reused; remove only cache files you deliberately want refreshed. Do not commit cached witness narratives. Site changes may require parser adjustments.

## Data and attribution

- [reports.csv](data/reports.csv) and `reports.json`: descriptive metadata, source links, and retrieval times.
- [collection_manifest.json](data/collection_manifest.json): index/report URLs, per-page timestamps, and excluded articles.
- [county_summary.csv](data/county_summary.csv): all counties, land areas, counts, classes, and ranks. Reference geography and optional proxy tables are also in `data/`; figures are in `figures/`.
- [BFRO Colorado index](https://www.bfro.net/GDB/state_listing.asp?state=CO), linked county indexes and reports. [Recent additions](https://bfro.net/GDB/newadd.asp?Show=AB) was the starting link. [BFRO classifications](https://www.bfro.net/GDB/classify.asp) supply the class definitions. BFRO retains rights to its material. This project is not affiliated with or endorsed by BFRO; full reports and images are not included or relicensed.
- [2025 Census Colorado county Gazetteer](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/2025_gaz_counties_08.txt): land areas. [Place Gazetteer](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/2025_gaz_place_08.txt): town reference points. Public-domain US government data, retrieved December 22, 2026.
- [Census-derived county GeoJSON distributed by Plotly](https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json): subset to Colorado/FIPS 08. Preserve attribution. Its older `CENSUSAREA` attribute is not the density denominator; the separate 2025 Gazetteer is used.
- [GNIS-linked Bailey reference](https://roadsidethoughts.com/co/bailey-xx-park-tidbits.htm): rounded community coordinate 39.4055, -105.4733, not a report location.

## Scope and checks

This is an educational academic GitHub project. The notebook was executed in Windows Python. Checks cover source-ID uniqueness, listings reconciliation, all-county coverage, classifications, Park totals, ambiguous location handling, and derived data.                                                                                  

Original project code and documentation are [MIT licensed](LICENSE); third-party material retains its terms.                                 
