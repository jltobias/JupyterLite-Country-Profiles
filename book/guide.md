# Using the atlas

1. Open the [map tour](https://jltobias.github.io/JupyterLite-Country-Profiles/countries/AFG.html) and use Previous/Next at the top of the story pane to move through the 249 stops. The [country index](https://jltobias.github.io/JupyterLite-Country-Profiles/#tour) lets you jump by name, ISO-2, or ISO-3 code.
2. Read the country narrative in the left pane beside its focused map. The flag beside the name is a CC BY 4.0 Twemoji SVG selected by its ISO-2 code.
3. Read the Statistics tab. Every observation has its own year and indicator definition link. Where available, the UNAIDS tab shows selected HIV estimates and a new-infections trend from AIDSinfo. The IHME GBD tab shows IHME's live country visualization where a matched profile exists, and links to GBD Compare for treemaps and other views; the latter currently requires a free account. No IHME estimates are copied into this atlas.
4. Use Maps and Animations to explore location and time trends. The Context tab links to Healthsites, Commonwealth Fund health system profiles, WFP, UNHCR, ICRC, Doctors Without Borders, UNODC, local mapping groups, NGO directories, and external trade views. These are research leads rather than health statistics in the CSV.
5. Download the country CSV to inspect all available annual observations since 2000.

For reproducible Python examples, open the [JupyterLite Lab](https://jltobias.github.io/JupyterLite-Country-Profiles/lite/lab/index.html) and its `README.md`. Fifteen notebooks use the bundled data for trend lines, age shares, exact-year scatter plots, health-system comparisons, coverage checks, country maps, a world choropleth, a population treemap, a GeoNames place map, and UNAIDS HIV statistics. The interactive notebooks install Plotly on first use.

Every country-tour stop has a simplified Natural Earth 1:10m outline on an OpenStreetMap basemap. The map switcher opens an embedded RustGIS view using that country's ISO-coded GeoJSON file. Where Healthsites lists a country view, the **Healthsites facilities** button opens its live facility map in the same map frame; its coverage varies and no records are bundled here. The separate global 2D map is a navigation aid at 1:110m scale, where small islands and some territories are absent.

On the OpenStreetMap view, the **GeoNames places** checkbox toggles a local CC BY 4.0 place layer. The Maps tab offers an ISO-3 GeoJSON download. These selected gazetteer points show settlements, not health facilities; the GeoNames extract is capped at 80 places per entry and may omit smaller settlements.
