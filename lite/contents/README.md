# Global Health Country Profiles · Python Lab

Open a notebook below in **JupyterLite Lab** and run its cells from top to bottom. All 249 ISO-coded country CSVs, GeoNames place layers, 144 selected UNAIDS country extracts, the atlas indicator catalog, source directory, ISO-keyed IHME profile links, and Natural Earth outlines are bundled in `data/` by the Pages build. The browser executes Python locally with Pyodide; the interactive map and treemap notebooks install the free Plotly package on first use and need an internet connection for that package. Edit the ISO-3 codes in examples to explore another country.

| Notebook | What it shows |
| --- | --- |
| [01_inventory.ipynb](01_inventory.ipynb) | Snapshot inventory and indicator coverage bars |
| [02_population_trends.ipynb](02_population_trends.ipynb) | Population trend lines |
| [03_age_structure.ipynb](03_age_structure.ipynb) | Broad age-share stacked area |
| [04_child_mortality.ipynb](04_child_mortality.ipynb) | Under-five mortality trends |
| [05_burden_panels.ipynb](05_burden_panels.ipynb) | Maternal mortality and tuberculosis panels |
| [06_spending_scatter.ipynb](06_spending_scatter.ipynb) | Health spending and life expectancy scatter |
| [07_health_systems.ipynb](07_health_systems.ipynb) | Beds and physicians scatter |
| [08_world_health_map.ipynb](08_world_health_map.ipynb) | Interactive world health choropleth |
| [09_country_outline.ipynb](09_country_outline.ipynb) | Interactive country-focused outline |
| [10_population_treemap.ipynb](10_population_treemap.ipynb) | Population treemap |
| [11_sanitation_urban.ipynb](11_sanitation_urban.ipynb) | Sanitation and urbanization scatter |
| [12_missingness.ipynb](12_missingness.ipynb) | Regional data-availability heatmap |
| [13_country_sources.ipynb](13_country_sources.ipynb) | Country portals and originating agencies |
| [14_geonames_places.ipynb](14_geonames_places.ipynb) | Selected GeoNames places on a country map |
| [15_unaids_hiv.ipynb](15_unaids_hiv.ipynb) | UNAIDS HIV country cards, infection trend, and 2025 comparison |
| [country_data.ipynb](country_data.ipynb) | Original CSV starter example |

Notebooks 01–14 use the **7 December 2026 World Bank World Development Indicators snapshot** and the cited GeoNames extract where indicated. Notebook 15 uses the selected **UNAIDS AIDSinfo 2026 estimates** downloaded 8 December 2026. Country coverage and observation years vary. Some notebooks compare an exact year; the world map labels each country's latest available year. Trend lines connect published annual points and do not fill gaps. A chart does not establish causality. The source directory and `data/ihme_profiles.json` list other research portals without importing their datasets; IHME estimates and graphics are not bundled.

**Attribution:** [World Bank WDI](https://databank.worldbank.org/source/world-development-indicators), with the originating agency for each indicator in `data/countries.json`; [datasets/country-codes](https://github.com/datasets/country-codes) (ODC-PDDL); [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) (public domain) for maps; [GeoNames](https://www.geonames.org/export/) (CC BY 4.0) for selected place points; [UNAIDS AIDSinfo](https://aidsinfo.unaids.org/dataset) for the selected 2026 HIV estimates. See the repository [README](https://github.com/jltobias/JupyterLite-Country-Profiles#data-sources-and-attribution) and [REFERENCES.md](https://github.com/jltobias/JupyterLite-Country-Profiles/blob/main/REFERENCES.md) for full citations, limitations, and external-source reuse terms.
