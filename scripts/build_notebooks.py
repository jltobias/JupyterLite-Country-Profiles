"""Generate the browser-ready Python notebooks from documented examples.

Run after changing an example: python scripts/build_notebooks.py
The generated .ipynb files are committed; this script is not run by Pages.
"""

import json
import hashlib
from pathlib import Path


OUT = Path(__file__).resolve().parents[1] / "lite" / "contents"
CREATED = []
FOOTER = """### Sources and limits

Data: [World Bank World Development Indicators](https://databank.worldbank.org/source/world-development-indicators), repository snapshot generated **7 December 2026**. Indicator metadata in `data/countries.json` identifies the originating organizations. ISO identifiers: [datasets/country-codes](https://github.com/datasets/country-codes), ODC-PDDL. Country outlines where used: [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), public domain. See the repository [README](https://github.com/jltobias/JupyterLite-Country-Profiles#data-sources-and-attribution) and [REFERENCES.md](https://github.com/jltobias/JupyterLite-Country-Profiles/blob/main/REFERENCES.md) for full citations. Missing observations are left missing; visual relationships are descriptive, not causal.
"""
UNAIDS_FOOTER = """### Sources and limits

Data: [UNAIDS AIDSinfo 2026 estimates](https://aidsinfo.unaids.org/dataset), selected and retrieved 8 December 2026. [AIDSinfo guidance](https://aidsinfo.unaids.org/dataset) recommends its rounded display values for narrative reports and unrounded estimates for graphs. The repository includes only eight headline indicators and one short trend per available country; see [README](https://github.com/jltobias/JupyterLite-Country-Profiles#data-sources-and-attribution) and [REFERENCES.md](https://github.com/jltobias/JupyterLite-Country-Profiles/blob/main/REFERENCES.md). Missing values are not zero; modeled estimates and past values can change between releases. Cross-country associations are descriptive, not causal.
"""


def cell(kind, body):
    return {"cell_type": kind, "id": hashlib.sha1((kind + body).encode("utf-8")).hexdigest()[:12],
            "metadata": {}, "source": body.splitlines(keepends=True),
            **({"execution_count": None, "outputs": []} if kind == "code" else {})}


def book(name, title, introduction, blocks, footer=FOOTER):
    cells = [cell("markdown", f"# {title}\n\n{introduction}\n")]
    cells.extend(cell(kind, body) for kind, body in blocks)
    cells.append(cell("markdown", footer))
    notebook = {"cells": cells,
                "metadata": {"kernelspec": {"display_name": "Python (Pyodide)", "language": "python", "name": "python"},
                             "language_info": {"name": "python"}},
                "nbformat": 4, "nbformat_minor": 5}
    (OUT / name).write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    CREATED.append((name, title))


book("01_inventory.ipynb", "01 · Atlas inventory and coverage",
     "Count ISO entries, inspect the indicator catalog, and see where this snapshot has observations. A missing bar means no observations for that indicator, not zero disease or zero service.", [
    ("code", """from atlas_helpers import atlas, countries
import pandas as pd
import matplotlib.pyplot as plt

data = atlas()
country_table = countries()
assert len(country_table) == 249
print(f"Snapshot: {data['generated']} | ISO entries: {len(country_table)} | indicators: {len(data['indicators'])}")
display(country_table[['name', 'iso2', 'iso3', 'region']].head(12))
"""),
    ("code", """coverage = pd.DataFrame([
    {'indicator': meta['label'], 'code': code,
     'countries_with_data': sum(bool(c['indicators'].get(code)) for c in data['countries'])}
    for code, meta in data['indicators'].items()
]).sort_values('countries_with_data')
ax = coverage.plot.barh(x='indicator', y='countries_with_data', legend=False,
                        figsize=(9, 6), color='#16889a')
ax.set(xlabel='ISO entries with at least one observation', ylabel='')
ax.axvline(249, color='#555', linestyle=':', linewidth=1)
plt.tight_layout(); plt.show()
display(coverage)
""")])

book("02_population_trends.ipynb", "02 · Population trends",
     "Compare annual population series for five countries. The y-axis shows people in millions; this is not a growth-rate chart. Edit `codes` to use any bundled ISO-3 CSV.", [
    ("code", """from atlas_helpers import series
import matplotlib.pyplot as plt

codes = ['BRA', 'IND', 'KEN', 'NGA', 'USA']
fig, ax = plt.subplots(figsize=(10, 5))
for iso3 in codes:
    frame = series(iso3, 'SP.POP.TOTL')
    assert not frame.empty, iso3
    ax.plot(frame.year, frame.value / 1_000_000, label=frame.country.iloc[0], linewidth=2)
ax.set(xlabel='Observation year', ylabel='Population (millions)',
       title='Population, 2000 onward')
ax.legend(ncol=3); ax.grid(alpha=.2)
plt.tight_layout(); plt.show()
"""),
    ("markdown", "Indicator: [SP.POP.TOTL](https://data.worldbank.org/indicator/SP.POP.TOTL). Annual observations are plotted as published; lines visually connect available years.\n")])

book("03_age_structure.ipynb", "03 · Age structure",
     "Build broad age-share bands for one country. The 15–64 share is calculated as 100 minus the published 0–14 and 65+ shares **only in years where both exist**. This is not a sex-specific population pyramid.", [
    ("code", """from atlas_helpers import series
import matplotlib.pyplot as plt

iso3 = 'KEN'  # Change to another ISO-3 code.
young = series(iso3, 'SP.POP.0014.TO.ZS')[['year', 'value']].rename(columns={'value': 'age_0_14'})
older = series(iso3, 'SP.POP.65UP.TO.ZS')[['year', 'value']].rename(columns={'value': 'age_65_plus'})
frame = young.merge(older, on='year', validate='one_to_one')
frame['age_15_64'] = 100 - frame.age_0_14 - frame.age_65_plus
assert frame.age_15_64.between(0, 100).all()
fig, ax = plt.subplots(figsize=(10, 5))
ax.stackplot(frame.year, frame.age_0_14, frame.age_15_64, frame.age_65_plus,
             labels=['0–14', '15–64 (derived)', '65+'], colors=['#38b6a5', '#2c5f9e', '#eea44f'])
ax.set(xlabel='Observation year', ylabel='Share of total population (%)', ylim=(0, 100),
       title=f'Broad age shares · {iso3}')
ax.legend(loc='lower left'); plt.tight_layout(); plt.show()
"""),
    ("markdown", "Indicators: [SP.POP.0014.TO.ZS](https://data.worldbank.org/indicator/SP.POP.0014.TO.ZS) and [SP.POP.65UP.TO.ZS](https://data.worldbank.org/indicator/SP.POP.65UP.TO.ZS).\n")])

book("04_child_mortality.ipynb", "04 · Under-five mortality trends",
     "Explore country trends in deaths before age five per 1,000 live births. A lower value is better. The starting level and pace vary by country; this chart does not explain why.", [
    ("code", """from atlas_helpers import series
import matplotlib.pyplot as plt

codes = ['BGD', 'ETH', 'NGA', 'PER', 'VNM']
fig, ax = plt.subplots(figsize=(10, 5))
for iso3 in codes:
    frame = series(iso3, 'SH.DYN.MORT')
    if frame.empty:
        continue
    ax.plot(frame.year, frame.value, marker='.', label=frame.country.iloc[0])
ax.set(xlabel='Observation year', ylabel='Deaths per 1,000 live births',
       title='Under-five mortality')
ax.legend(); ax.grid(alpha=.2); plt.tight_layout(); plt.show()
"""),
    ("markdown", "Indicator: [SH.DYN.MORT](https://data.worldbank.org/indicator/SH.DYN.MORT). Originating source: [UN Inter-agency Group for Child Mortality Estimation](https://childmortality.org/).\n")])

book("05_burden_panels.ipynb", "05 · Maternal mortality and tuberculosis",
     "Compare two health burden indicators in separate panels because they have different denominators. Edit the ISO-3 codes to explore other countries. There is no direct comparison between panel heights.", [
    ("code", """from atlas_helpers import series
import matplotlib.pyplot as plt

codes = ['IND', 'KEN', 'NGA']
metrics = [('SH.STA.MMRT', 'Maternal mortality ratio', 'Deaths per 100,000 live births'),
           ('SH.TBS.INCD', 'Tuberculosis incidence', 'Cases per 100,000 people')]
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
for ax, (indicator, title, unit) in zip(axes, metrics):
    for iso3 in codes:
        frame = series(iso3, indicator)
        if not frame.empty:
            ax.plot(frame.year, frame.value, label=iso3, marker='.', markersize=3)
    ax.set(title=title, xlabel='Observation year', ylabel=unit)
    ax.grid(alpha=.2); ax.legend()
plt.tight_layout(); plt.show()
"""),
    ("markdown", "Indicators: [SH.STA.MMRT](https://data.worldbank.org/indicator/SH.STA.MMRT) and [SH.TBS.INCD](https://data.worldbank.org/indicator/SH.TBS.INCD). Originating sources include WHO and partner agencies; inspect `data/countries.json` for the exact WDI metadata.\n")])

book("06_spending_scatter.ipynb", "06 · Spending and life expectancy",
     "Use an **exact-year** country match to compare current health expenditure (% of GDP) and life expectancy. Points are observational; no causal relationship is implied.", [
    ("code", """from atlas_helpers import paired
import matplotlib.pyplot as plt

year = 2022
frame = paired('SH.XPD.CHEX.GD.ZS', 'SP.DYN.LE00.IN', year)
assert frame.year.eq(year).all() and len(frame) > 100
fig, ax = plt.subplots(figsize=(9, 6))
for region, group in frame.groupby('region'):
    ax.scatter(group.x, group.y, label=region, alpha=.7, s=24)
ax.set(xlabel='Current health expenditure (% of GDP)',
       ylabel='Life expectancy at birth (years)',
       title=f'Same-country, same-year observations · {year} · n={len(frame)}')
ax.legend(ncol=2, fontsize=8); ax.grid(alpha=.2)
plt.tight_layout(); plt.show()
display(frame[['country', 'iso3', 'region', 'year', 'x', 'y']].head())
"""),
    ("markdown", "Indicators: [SH.XPD.CHEX.GD.ZS](https://data.worldbank.org/indicator/SH.XPD.CHEX.GD.ZS) and [SP.DYN.LE00.IN](https://data.worldbank.org/indicator/SP.DYN.LE00.IN). Expenditure is a **share of GDP**, not dollars or spending per person.\n")])

book("07_health_systems.ipynb", "07 · Beds and physicians",
     "Compare two health-system capacity indicators for an exact year. Coverage is narrower than for population, and definitions of capacity and staffing can vary across national systems.", [
    ("code", """from atlas_helpers import paired
import matplotlib.pyplot as plt

year = 2022
frame = paired('SH.MED.BEDS.ZS', 'SH.MED.PHYS.ZS', year)
assert frame.year.eq(year).all() and len(frame) > 40
fig, ax = plt.subplots(figsize=(9, 6))
for region, group in frame.groupby('region'):
    ax.scatter(group.x, group.y, label=region, alpha=.75, s=25)
ax.set(xlabel='Hospital beds per 1,000 people',
       ylabel='Physicians per 1,000 people',
       title=f'Health-system indicators · {year} · n={len(frame)}')
ax.legend(ncol=2, fontsize=8); ax.grid(alpha=.2)
plt.tight_layout(); plt.show()
"""),
    ("markdown", "Indicators: [SH.MED.BEDS.ZS](https://data.worldbank.org/indicator/SH.MED.BEDS.ZS) and [SH.MED.PHYS.ZS](https://data.worldbank.org/indicator/SH.MED.PHYS.ZS). Check the `source_organization` field in `data/countries.json` for each indicator.\n")])

book("08_world_health_map.ipynb", "08 · Interactive world health map",
     "A country-level choropleth of life expectancy. Each country uses its **latest available** year; hover to see that year. Blank countries lack an observation. The public-domain Natural Earth tour outlines are cartographic, not a statement on sovereignty.", [
    ("code", """try:
    import plotly.express as px
except ModuleNotFoundError:
    import piplite  # Available in JupyterLite's Pyodide kernel.
    await piplite.install('plotly')
    import plotly.express as px
from atlas_helpers import latest, boundaries

frame = latest('SP.DYN.LE00.IN')
geo = boundaries('tour.geojson')
assert len(geo['features']) == 249 and len(frame) > 200
fig = px.choropleth(frame, geojson=geo, locations='iso3', featureidkey='properties.iso3',
                    color='value', hover_name='country', hover_data={'year': True, 'iso3': True, 'value': ':.1f'},
                    color_continuous_scale='Viridis', labels={'value': 'Years'})
fig.update_geos(fitbounds='locations', visible=False, projection_type='natural earth')
fig.update_layout(title='Life expectancy at birth · latest available observation by country',
                  margin=dict(l=0, r=0, t=55, b=0), height=550)
fig.show()
"""),
    ("markdown", "Indicator: [SP.DYN.LE00.IN](https://data.worldbank.org/indicator/SP.DYN.LE00.IN). Map: [Natural Earth 1:10m map units](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_10m_admin_0_map_units.geojson), simplified in this atlas. A choropleth colors entire areas uniformly and hides within-country variation.\n")])

book("09_country_outline.ipynb", "09 · Country-focused map",
     "Explore the ISO-coded Natural Earth geometry used in the StoryMap. Change `iso3` to another country or territory. This figure displays an outline only; it does not plot health facilities.", [
    ("code", """try:
    import plotly.graph_objects as go
except ModuleNotFoundError:
    import piplite
    await piplite.install('plotly')
    import plotly.graph_objects as go
from atlas_helpers import boundaries, countries

iso3 = 'KEN'
features = [f for f in boundaries('tour.geojson')['features'] if f['properties']['iso3'] == iso3]
assert len(features) == 1
name = countries().set_index('iso3').loc[iso3, 'name']
fig = go.Figure(go.Choropleth(geojson={'type': 'FeatureCollection', 'features': features},
                              locations=[iso3], z=[1], featureidkey='properties.iso3',
                              colorscale=[[0, '#16889a'], [1, '#16889a']], showscale=False,
                              hovertext=[name], hoverinfo='text'))
fig.update_geos(fitbounds='locations', visible=False)
fig.update_layout(title=f'{name} ({iso3}) · country-focused outline',
                  height=520, margin=dict(l=0, r=0, t=55, b=0))
fig.show()
"""),
    ("markdown", "Geometry: [Natural Earth 1:10m map units](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_10m_admin_0_map_units.geojson), public domain. The StoryMap's live [Healthsites](https://healthsites.io/) facility view is linked separately; no facility records are bundled in this Lab.\n")])

book("10_population_treemap.ipynb", "10 · Population treemap",
     "Treemap area represents **population counts** for one exact year. Region boxes group the displayed countries. This view is illustrative: the 249 ISO entries include territories, and missing observations mean the displayed total is not a world population estimate.", [
    ("code", """try:
    import plotly.express as px
except ModuleNotFoundError:
    import piplite
    await piplite.install('plotly')
    import plotly.express as px
from atlas_helpers import at_year

year = 2024
frame = at_year('SP.POP.TOTL', year)
frame = frame[frame.value > 0].copy()
assert frame.year.eq(year).all() and len(frame) > 150
fig = px.treemap(frame, path=['region', 'country'], values='value',
                 color='region', hover_data=['iso3'],
                 title=f'Population by ISO entry and region · {year} · {len(frame)} entries')
fig.update_layout(height=650, margin=dict(t=55, l=5, r=5, b=5))
fig.show()
"""),
    ("markdown", "Indicator: [SP.POP.TOTL](https://data.worldbank.org/indicator/SP.POP.TOTL). Treemap area is proportional to counts; rates and percentages should not be summed into treemap areas.\n")])

book("11_sanitation_urban.ipynb", "11 · Sanitation and urbanization",
     "Compare the share using at least basic sanitation services with the urban population share in the same year. These percentages have different definitions and denominators; the plot shows a cross-country pattern, not household-level association.", [
    ("code", """from atlas_helpers import paired
import matplotlib.pyplot as plt

year = 2022
frame = paired('SP.URB.TOTL.IN.ZS', 'SH.STA.BASS.ZS', year)
assert frame.year.eq(year).all() and len(frame) > 100
fig, ax = plt.subplots(figsize=(8, 6))
for region, group in frame.groupby('region'):
    ax.scatter(group.x, group.y, s=24, alpha=.7, label=region)
ax.set(xlabel='Urban population (% of total)',
       ylabel='People using at least basic sanitation (% of population)',
       xlim=(0, 105), ylim=(0, 105),
       title=f'Exact-year country pairs · {year} · n={len(frame)}')
ax.legend(ncol=2, fontsize=8); ax.grid(alpha=.2)
plt.tight_layout(); plt.show()
"""),
    ("markdown", "Indicators: [SP.URB.TOTL.IN.ZS](https://data.worldbank.org/indicator/SP.URB.TOTL.IN.ZS) and [SH.STA.BASS.ZS](https://data.worldbank.org/indicator/SH.STA.BASS.ZS). Sanitation source: [WHO/UNICEF JMP](https://washdata.org/).\n")])

book("12_missingness.ipynb", "12 · Data availability by region",
     "A heatmap shows what share of ISO entries in each region have at least one observation for each indicator. Coverage is about the **bundled snapshot**, not necessarily the source agency's full database.", [
    ("code", """from atlas_helpers import atlas
import pandas as pd
import matplotlib.pyplot as plt

data = atlas()
rows = []
for country in data['countries']:
    for code, meta in data['indicators'].items():
        rows.append({'region': country['region'], 'indicator': meta['label'],
                     'available': int(bool(country['indicators'].get(code)))})
coverage = pd.DataFrame(rows).pivot_table(index='indicator', columns='region',
                                           values='available', aggfunc='mean') * 100
fig, ax = plt.subplots(figsize=(11, 7))
image = ax.imshow(coverage, vmin=0, vmax=100, cmap='YlGnBu', aspect='auto')
ax.set_xticks(range(len(coverage.columns)), coverage.columns, rotation=35, ha='right')
ax.set_yticks(range(len(coverage.index)), coverage.index)
fig.colorbar(image, ax=ax, label='ISO entries with data (%)')
ax.set_title('Indicator availability by region')
plt.tight_layout(); plt.show()
display(coverage.round(1))
""")])

book("13_country_sources.ipynb", "13 · Country source directory",
     "Find country-specific research portals by ISO code. These are **links to external sources**, not data imported into the WDI CSVs. Check each source's dataset-level license, terms, methods, and citation before downloading or reusing its materials.", [
    ("code", """from atlas_helpers import source_links, countries, atlas
import pandas as pd
from IPython.display import Markdown

iso3 = 'KEN'  # Choose another ISO-3 code.
directory = source_links()
country = countries().set_index('iso3').loc[iso3]
links = directory['countries'][iso3]
print(f"{country['name']} ({country['iso2']}/{iso3}, numeric {country['numeric']})")
for portal, entry in links.items():
    url = entry.get('url') if isinstance(entry, dict) else entry
    agency = f" — {entry.get('agency', '')}" if isinstance(entry, dict) else ''
    display(Markdown(f"- **{portal.upper()}{agency}:** " +
                     (f"[Open country page]({url})" if url else "No matched country page")))
"""),
    ("code", """# WDI's originating agencies are recorded per indicator in the local snapshot.
catalog = atlas()['indicators']
display(pd.DataFrame([{'code': code, 'indicator': meta['label'],
                       'originating organizations': meta['source_organization']}
                      for code, meta in catalog.items()]))
"""),
    ("markdown", "Other leads in the repository [README](https://github.com/jltobias/JupyterLite-Country-Profiles#data-sources-and-attribution) include WHO GHO, UNAIDS, WorldPop, Healthsites, UN Statistics, and national statistics offices. The [GeoNames](https://www.geonames.org/export/) place layer is CC BY 4.0 and downloadable by ISO code from the StoryMap. For HIV program context, see [PEPFAR public data](https://data.pepfar.gov/) and [amfAR MER](https://mer.amfar.org/). For TB, see [WHO country profiles](https://www.who.int/teams/global-tuberculosis-programme/data/), the [2026 Global Tuberculosis Report](https://www.who.int/teams/global-programme-on-tuberculosis-and-lung-health/tb-reports/global-tuberculosis-report-2026), and [Stop TB country dashboards](https://dashboards.stoptb.org/country-profile.html). For a global statistical reference, see [WHO World Health Statistics 2026](https://www.who.int/data/gho/publications/world-health-statistics). The [Nature Index 2025 health-sciences table](https://www.nature.com/nature-index/research-leaders/2025/country/health-sciences/global) is a research-output reference with limited journal coverage. These external program, report and ranking values are not imported into the WDI charts. The repo documents restrictions on IHME/GBD, Our World in Data's third-party datasets, and City Population.\n")])

book("14_geonames_places.ipynb", "14 · GeoNames place map",
     "Map selected settlement points from the same ISO-coded GeoJSON file used by the StoryMap's GeoNames toggle. Edit `iso3` to inspect another country or territory. These are gazetteer points, **not health facilities**; the extract retains at most 80 places per entry and is not a complete settlement inventory.", [
    ("code", """try:
    import plotly.graph_objects as go
except ModuleNotFoundError:
    import piplite
    await piplite.install('plotly')
    import plotly.graph_objects as go
from atlas_helpers import geonames_places, boundaries, countries
import pandas as pd

iso3 = 'KEN'
data = geonames_places(iso3)
features = data['features']
outline = [f for f in boundaries('tour.geojson')['features'] if f['properties']['iso3'] == iso3]
assert len(outline) == 1 and len(features) <= 80
name = countries().set_index('iso3').loc[iso3, 'name']
fig = go.Figure(go.Choropleth(geojson={'type': 'FeatureCollection', 'features': outline},
                              locations=[iso3], z=[1], featureidkey='properties.iso3',
                              colorscale=[[0, '#d8eee8'], [1, '#d8eee8']], showscale=False,
                              hoverinfo='skip'))
fig.add_trace(go.Scattergeo(lon=[f['geometry']['coordinates'][0] for f in features],
                            lat=[f['geometry']['coordinates'][1] for f in features],
                            text=[f['properties']['name'] for f in features],
                            mode='markers', marker=dict(size=7, color='#16889a', line=dict(color='white', width=1)),
                            name='Selected places', hovertemplate='%{text}<extra>GeoNames</extra>'))
fig.update_geos(fitbounds='locations', visible=False)
fig.update_layout(title=f'{name} ({iso3}) · {len(features)} selected GeoNames places',
                  height=550, margin=dict(l=0, r=0, t=55, b=0))
fig.show()
display(pd.DataFrame([{'place': f['properties']['name'], 'GeoNames ID': f['properties']['geonameid'],
                       'feature code': f['properties']['feature_code']} for f in features]).head(15))
"""),
    ("markdown", "Place data: [GeoNames cities1000 extract](https://download.geonames.org/export/dump/cities1000.zip), downloaded 7 December 2026, [CC BY 4.0](https://download.geonames.org/export/dump/readme.txt). **Attribution: GeoNames (geonames.org).** The [selection script](https://github.com/jltobias/JupyterLite-Country-Profiles/blob/main/scripts/build_geonames.py) prioritizes the capital and then the largest places by GeoNames' population field, capped at 80 per ISO entry. Names, coordinates and population fields may be incomplete or outdated. Outlines: Natural Earth, public domain.\n")])

book("15_unaids_hiv.ipynb", "15 · UNAIDS HIV country statistics",
     "Explore the small, cited UNAIDS AIDSinfo 2026 country extract. Select any ISO-3 code listed in the manifest; absent entries have no numerical value in this selected extract.", [
    ("code", """import json
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

root = Path('data')
manifest = json.loads((root / 'unaids_manifest.json').read_text(encoding='utf-8'))
print(f"Countries with selected UNAIDS estimates: {len(manifest['countries'])}")
print(f"Selected values: {manifest['selected_values']:,} of {manifest['source_rows']:,} source rows")
iso3 = 'KEN'  # Pick a code from manifest['countries'].
profile = json.loads((root / 'unaids' / f'{iso3}.json').read_text(encoding='utf-8'))
print(f"{profile['name']} ({iso3}) · UNAIDS AIDSinfo {profile['release']}")
display(pd.DataFrame([{'indicator': i['label'], 'year': i['year'],
                       'UNAIDS display value': i['formatted'] + ('%' if i['unit']=='percent' else ''),
                       'lower estimate': i.get('lower'), 'upper estimate': i.get('upper')}
                      for i in profile['indicators']]))
"""),
    ("code", """trend = pd.DataFrame(profile['new_infections_trend'])
if len(trend) > 1:
    ax = trend.plot(x='year', y='value', kind='line', marker='o', legend=False,
                    figsize=(9, 4), color='#177c80')
    ax.set(title=f"New HIV infections · {profile['name']}", xlabel='Year', ylabel='People (estimate)')
    ax.grid(alpha=.25)
    plt.tight_layout(); plt.show()
else:
    print('No multi-year new-infections trend in this extract.')
"""),
    ("code", """rows = []
for code in manifest['countries']:
    item = json.loads((root / 'unaids' / f'{code}.json').read_text(encoding='utf-8'))
    values = {indicator['code']: indicator for indicator in item['indicators']}
    art = values.get('PERCENT_PLWH')
    viral = values.get('VIRAL_LOAD_SUPPRESSION')
    if art and viral and art['year'] == viral['year'] == 2025:
        rows.append({'iso3': code, 'country': item['name'],
                     'ART coverage (%)': art['value'], 'viral suppression (%)': viral['value']})
comparison = pd.DataFrame(rows)
ax = comparison.plot.scatter(x='ART coverage (%)', y='viral suppression (%)',
                             figsize=(7, 5), color='#177c80', alpha=.65)
ax.set(title=f"UNAIDS 2025 estimates · {len(comparison)} countries")
ax.grid(alpha=.25)
plt.tight_layout(); plt.show()
display(comparison.head(10))
""")], footer=UNAIDS_FOOTER)

print(f"Generated {len(CREATED)} notebooks:")
for name, title in CREATED:
    print(f"  {name}: {title}")
