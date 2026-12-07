# Methods and limitations

The country index is a 249-entry ISO 3166-1 alpha-2, alpha-3 and numeric crosswalk from the open `datasets/country-codes` compilation. It includes dependent territories and special areas, so “country” in this project is shorthand for an ISO entry.

The numerical snapshot was fetched from the World Bank World Development Indicators API for 2000–2026. The build script stores each non-null observation, sorts by year, and selects the latest available observation for the statistic cards. It does not interpolate missing years or infer values for countries without data. The CSVs also contain a blank row for an indicator with no observations, making gaps explicit.

Source organizations vary by indicator: UN Population Division, UNICEF, WHO, UNAIDS and others. Each indicator's original source organization and definition are retained in `site/data/countries.json`; the indicator page linked from each statistic gives current metadata. See the [README attribution table](https://github.com/jltobias/JupyterLite-Country-Profiles#data-sources-and-attribution).

Maps use Natural Earth public-domain 1:110m country outlines. These are simplified cartographic boundaries and are not a statement on sovereignty. The presence of an ISO entry does not guarantee a separate mapped polygon or a World Bank time series.
