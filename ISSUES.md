# wildfire-map — issues

| # | Status | Problem | Next action |
|---|---|---|---|
| 1 | blocked | No real data yet: Claude's sandbox can't reach firms.modaps.eosdis.nasa.gov, and no usable multi-year copy exists on GitHub (only single-month extracts). | On the PC: `python -m wildfire_map --download`, then `python -m wildfire_map`. |
| 2 | open | Download URL pattern (`/data/country/modis/{year}/modis_{year}_{country}.csv`) not verified from here. | Check one URL in a browser; adjust `config.URL` if FIRMS changed it. |
| 3 | open | Map has no coastlines/borders (no basemap dependency yet). | Add Natural Earth outlines (GeoPandas) or Folium tiles. |
| 4 | open | Charts checked only on synthetic data. | Review layout after the first real run (label overlaps, colour scale). |
| 5 | open | No animated cover. | Yearly animation of the density map (needs a pstyle helper for frame-by-frame maps). |
