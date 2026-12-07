# Global Health Country Profiles

![Illustrated globe with routes and data points, introducing the Global Health Country Profiles atlas](site/hero.svg)

**Explore:** [StoryMap / Map Tour](https://jltobias.github.io/JupyterLite-Country-Profiles/#tour) · [Jupyter Book](https://jltobias.github.io/JupyterLite-Country-Profiles/book/index.html) · [JupyterLite Lab](https://jltobias.github.io/JupyterLite-Country-Profiles/lite/lab/index.html) · [Globes](https://jltobias.github.io/JupyterLite-Country-Profiles/explore.html#globe) · [3D Maps](https://jltobias.github.io/JupyterLite-Country-Profiles/explore.html#globe) · [2D Maps](https://jltobias.github.io/JupyterLite-Country-Profiles/explore.html#map) · [Data visualizations](https://jltobias.github.io/JupyterLite-Country-Profiles/explore.html#visualizations) · [Videos and Media](https://jltobias.github.io/JupyterLite-Country-Profiles/explore.html#media)

An open, browser-based tour of **249 ISO 3166-1 countries and territories**. Search by name or ISO code, open a country profile, explore its statistics, maps and animated time series, and download its data as a CSV. Every statistic shows the observation year and links to its definition. The profile tabs are **Statistics, Maps, Animations, Photos & media, News, and References**. A small Unicode flag emoji accompanies each country; display varies by device.

**Live site:** The links above are published through [GitHub Pages](https://jltobias.github.io/JupyterLite-Country-Profiles/) by [the deployment workflow](.github/workflows/pages.yml). The atlas, Book, Lab, map, country page and CSV routes were verified after deployment on 7 December 2026.

## What's in the repository

- [Country tour](site/index.html) and [exploration view](site/explore.html): responsive static pages, with a searchable country list, a 2D map, a rotating globe, and a comparison chart.
- [249 country pages](site/countries/): one HTML page per ISO 3166-1 entry. For example: [United States](site/countries/USA.html), [India](site/countries/IND.html), [Nigeria](site/countries/NGA.html).
- [Country downloads](site/data/): `ISO3.csv` files with ISO-2, ISO-3, numeric code, indicator code, year, value, unit, and source. Examples: [USA.csv](site/data/USA.csv), [IND.csv](site/data/IND.csv), [NGA.csv](site/data/NGA.csv). [countries.json](site/data/countries.json) contains the complete index, time series, indicator definitions and original source organizations. [country_sources.json](site/data/country_sources.json) matches ISO codes to external country portals. [world.geojson](site/data/world.geojson) contains the map outlines.
- [Jupyter Book source](book/) and [JupyterLite notebook](lite/contents/country_data.ipynb).
- [Data refresh scripts](scripts/) and [GitHub Pages workflow](.github/workflows/pages.yml).

## Scope and interpretation

The ISO 3166-1 list includes dependent territories and special areas, not only sovereign states. All 249 entries have a profile and CSV. World Bank indicator availability is uneven: an entry may have no observations for some or all indicators. The map uses Natural Earth 1:110m geometry, which supplies separately matched outlines for **174** of these entries. Small islands and some territories are absent at that scale; their profile pages remain searchable. Boundaries are cartographic and do not imply a position on sovereignty.

The snapshot was generated **2026-12-07** from the World Bank Indicators API for **2000–2026**. Each card uses the latest *available* value, which may be older than 2026. The build does not interpolate missing years or estimate missing values. Country narratives are deliberately concise and computed only from displayed facts; a richer editorial narrative needs country-specific research and review.

The media and news tabs link to Wikimedia Commons, PubMed, WHO, ReliefWeb, Google News, and matched UNAIDS country stories. They do **not** copy third-party photographs, videos, news text, or article images. A Commons search result is not automatically cleared for reuse: inspect the individual file's Creative Commons license and creator credit before embedding it. The only image hosted in this initial version is the original [splash SVG](site/hero.svg), which is released with this repository under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No fee-based map tiles, stock media, or paid APIs are used.

## Data sources and attribution

**Country codes.** ISO alpha-2, alpha-3, numeric codes, names, and regions were extracted from [datasets/country-codes](https://github.com/datasets/country-codes/blob/main/data/country-codes.csv), whose maintainers dedicate their compilation to the public domain under [ODC-PDDL 1.0](https://github.com/datasets/country-codes/blob/main/datapackage.yml). ISO 3166-1 is maintained by the [International Organization for Standardization](https://www.iso.org/iso-3166-country-codes.html). The user-supplied [Wikipedia ISO list](https://en.wikipedia.org/wiki/List_of_ISO_3166_country_codes) was used for scope confirmation, not as a data download.

**Map boundaries.** [Natural Earth 1:110m Admin 0 country polygons](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_admin_0_countries.geojson), [public domain](https://www.naturalearthdata.com/about/terms-of-use/). This is a simplified map; inspect local detail and disputed boundaries before use in analysis.

**Numerical data.** [World Bank, World Development Indicators (WDI)](https://databank.worldbank.org/source/world-development-indicators), fetched via the [Indicators API](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392). The World Bank's [summary terms](https://data.worldbank.org/summary-terms-of-use) generally allow reuse under **CC BY 4.0 unless indicator metadata says otherwise**. WDI republishes work from the original providers below; the original source organization and definition returned by the API are preserved in `countries.json`. Please cite both WDI and the relevant underlying agency for reused data.

| Indicator | WDI code | Original source organization(s) in WDI metadata |
| --- | --- | --- |
| Population | [SP.POP.TOTL](https://data.worldbank.org/indicator/SP.POP.TOTL) | UN Population Division, national statistical offices, Eurostat, UN Statistics Division |
| Ages 0–14 | [SP.POP.0014.TO.ZS](https://data.worldbank.org/indicator/SP.POP.0014.TO.ZS) | UN Population Division, World Population Prospects |
| Ages 65+ | [SP.POP.65UP.TO.ZS](https://data.worldbank.org/indicator/SP.POP.65UP.TO.ZS) | UN Population Division, World Population Prospects |
| Urban population | [SP.URB.TOTL.IN.ZS](https://data.worldbank.org/indicator/SP.URB.TOTL.IN.ZS) | UN Population Division, World Urbanization Prospects |
| Life expectancy at birth | [SP.DYN.LE00.IN](https://data.worldbank.org/indicator/SP.DYN.LE00.IN) | UN Population Division, national statistical offices, Eurostat |
| Under-five mortality | [SH.DYN.MORT](https://data.worldbank.org/indicator/SH.DYN.MORT) | UN Inter-agency Group for Child Mortality Estimation (UNICEF, WHO, World Bank, UN Population Division) |
| Maternal mortality ratio | [SH.STA.MMRT](https://data.worldbank.org/indicator/SH.STA.MMRT) | WHO, UNICEF, UNFPA, World Bank Group, Trends in Maternal Mortality |
| Tuberculosis incidence | [SH.TBS.INCD](https://data.worldbank.org/indicator/SH.TBS.INCD) | WHO, Global Tuberculosis Report |
| New HIV infections | [SH.HIV.INCD.TL.P3](https://data.worldbank.org/indicator/SH.HIV.INCD.TL.P3) | UNAIDS estimates |
| Hospital beds | [SH.MED.BEDS.ZS](https://data.worldbank.org/indicator/SH.MED.BEDS.ZS) | WHO and country data |
| Physicians | [SH.MED.PHYS.ZS](https://data.worldbank.org/indicator/SH.MED.PHYS.ZS) | WHO Global Health Workforce Statistics, OECD, country data |
| Current health expenditure | [SH.XPD.CHEX.GD.ZS](https://data.worldbank.org/indicator/SH.XPD.CHEX.GD.ZS) | WHO Global Health Expenditure Database |
| Basic sanitation access | [SH.STA.BASS.ZS](https://data.worldbank.org/indicator/SH.STA.BASS.ZS) | WHO/UNICEF Joint Monitoring Programme for Water Supply, Sanitation and Hygiene |

**Flags.** Mini flags are Unicode regional indicator symbols generated from ISO alpha-2 codes. No flag images were copied. The user-supplied [Wikipedia flag index](https://en.wikipedia.org/wiki/List_of_national_flags_of_sovereign_states) is a visual reference, not an asset source. Some territories and special areas may show a generic glyph on certain devices.

**Additional country research portals.** [UN Statistics Division's National Statistical Offices directory](https://unstats.un.org/home/nso_sites/) is matched to **199** ISO entries; its agency URLs are discovery links and some may be outdated. [WHO Global Health Observatory](https://www.who.int/data/gho) and [WHO country overviews](https://data.who.int/countries) provide direct profile links for **194** ISO entries. [UNAIDS country pages](https://www.unaids.org/en/regionscountries/countries) provide direct links for **189** entries and include country stories. The [CDC *2025 Global Health Annual Report*](https://www.cdc.gov/global-health/media/pdfs/CDC-Global-Annual-Report-FINAL_508.pdf) is linked as global background. These sources are not copied into the downloadable WDI snapshot. Reuse terms for an NSO's own datasets must be checked at that office.

**Other data candidates and restrictions.** The [Malaria Atlas Project (MAP) open-access policy](https://malariaatlas.org/open-access-policy/) and [data platform](https://data.malariaatlas.org/about) say MAP's modeled maps and platform data are available under **CC BY 3.0** with attribution and dataset-specific citations; the original survey and routine case records it collates may have separate rights. MAP is linked for discovery, with no MAP data copied yet. [IHME's GBD tools guide](https://www.healthdata.org/sites/default/files/2024-06/IHME_GBD_2021_DATA_TOOLS_GUIDE_06262024.pdf) describes its tools as free for **non-commercial use**, and the [GBD protocol](https://www.healthdata.org/sites/default/files/files/Projects/GBD/GBD_Protocol.pdf) limits public data availability to legally permissible non-commercial use. IHME GBD estimates are therefore **not redistributed** in this unrestricted repository. [Our World in Data's burden-of-disease page](https://ourworldindata.org/burden-of-disease) is linked for context; its [reuse guidance](https://ourworldindata.org/faqs) says third-party data keep their original terms, and its [GBD chart page](https://ourworldindata.org/grapher/burden-of-disease) states the IHME-derived data cannot be redistributed there. No OWID or IHME data or charts are copied.

**Population research portals.** [WorldPop's FAQ](https://www.worldpop.org/faq/) permits commercial and non-commercial use and redistribution of its datasets under **CC BY 4.0**, with clear attribution. Its [data catalog](https://www.worldpop.org/datacatalog/) includes gridded population and age/sex estimates. When using a dataset, cite its recommended citation and DOI from the download page; for example, the [Global2 population-count listing](https://hub.worldpop.org/geodata/listing?id=135) provides DOI **10.5258/SOTON/WP00839**. The [Global2 release statement](https://data.worldpop.org/repo/prj/Global_2015_2030/R2025A/doc/Global2_Release_Statement_R2025A_v1.pdf) describes its R2025A release as an alpha product and cautions that small-area and projected estimates have uncertainty. [City Population's terms of use](https://www.citypopulation.de/en/help/termsofuse/) permit reuse of its **population tables under CC BY 3.0** with attribution to **Thomas Brinkhoff: City Population** and observance of any original-source copyright noted in table footnotes. Its maps, geospatial data, images, software, and site appearance have separate rights and are not copied here. Both sites are linked as research leads; neither dataset is included in this snapshot's CSV downloads.

**Software.** [JupyterLite](https://jupyterlite.readthedocs.io/) and [Jupyter Book](https://jupyterbook.org/) are open-source site builders used by the Pages workflow. The atlas map, globe and charts use browser APIs with no map-tile or charting service.

See [REFERENCES.md](REFERENCES.md) for full source and publication citations.

## Build and publish

```bash
python -m pip install requests beautifulsoup4
python scripts/build_data.py
python scripts/build_sources.py
python -m http.server 8000 --directory site
```

Open `http://localhost:8000` to inspect the atlas. To publish, push to `main`, enable **GitHub Pages → Source: GitHub Actions** in repository settings, and let [the workflow](.github/workflows/pages.yml) build the atlas, Jupyter Book and JupyterLite Lab. A data refresh requires rerunning the Python script and committing its generated files; the Pages build uses that committed snapshot.

## Contributing country research

Country-specific narrative, photographs, maps, publications, and news can be added after source review. Record each datum's indicator, year, original provider and URL. For every photograph or video, record the creator, file page, exact Creative Commons license URL, and any required attribution or share-alike conditions. Do not add copyrighted article text or unlicensed media.
