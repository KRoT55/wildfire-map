<p align="center"><img src="reports/figures/cover.png" width="100%" alt="wildfire-map cover: fire detection density"></p>

# wildfire-map

> Where does the planet burn, when, and is it getting worse?
> Two decades of NASA satellite fire detections for four fire-prone countries.

![python](https://img.shields.io/badge/python-3.10+-0aac23?style=flat-square&labelColor=07110a) ![tests](https://img.shields.io/badge/tests-5_passing-0aac23?style=flat-square&labelColor=07110a) ![status](https://img.shields.io/badge/real_data-pending-d28e05?style=flat-square&labelColor=07110a) ![portfolio](https://img.shields.io/badge/%3EK55-portfolio-39ff88?style=flat-square&labelColor=07110a)

**Part of:** [KRoT55 portfolio](https://github.com/KRoT55) · **Known issues:** [ISSUES.md](ISSUES.md)

---

## 🎯 Goal
Headlines say fire seasons are getting longer and worse. Satellite data lets us check that, country by
country, with the same instrument for 20+ years: where fires cluster, which months they peak in,
whether the season has shifted, and whether yearly totals trend up.

## 🧩 Task
- **Input:** NASA FIRMS yearly country files (MODIS), Australia, Canada, Brazil, United States, 2003–2024.
- **Output:** density map, seasonal profiles (early vs late decade), yearly totals and a trend estimate
  with confidence intervals, top hotspot cells.
- **Success metric:** reproducible from the raw yearly files in one command; analysis logic tested on
  synthetic data with known seasons and trends.

## 📦 Data
| Source | What | License |
|---|---|---|
| [NASA FIRMS country yearly files](https://firms.modaps.eosdis.nasa.gov/country/) | MODIS C6.1 active-fire detections: location, time, confidence, fire radiative power | NASA open data |

Cleaning: confidence ≥ 30 (low-confidence detections are often false alarms); `type == 0` keeps
presumed vegetation fires (drops volcanoes, industrial heat, offshore flares).
**MODIS only**: VIIRS (2012+) sees many more small fires, so mixing sensors would fake a trend.

## 🛠 Implementation
```
FIRMS yearly CSVs ─► clean (confidence, type) ─► monthly grid (zeros filled)
                                                   │
        density map · seasons early vs late · yearly totals · log-linear trend ± CI · hotspot cells
```

## 🤔 Why this way
| Decision | Alternatives | Why |
|---|---|---|
| MODIS only, 2003–2024 | VIIRS or both | one sensor family = comparable years; 2003 = first full year with both Terra and Aqua |
| Detections, not burned area | MCD64 burned area | detections are in the same easy CSVs; burned area needs raster processing (next step) |
| Trend on log(count) | linear count | fire years vary by orders of magnitude; % per decade compares countries fairly |
| Hexbin density | point scatter | millions of points; density shows structure without overplotting |

## 📊 Results
<!-- results:start -->
_Pending a real-data run on the PC — see ISSUES #1._
<!-- results:end -->

## 🚀 Run it
```bash
git clone https://github.com/KRoT55/wildfire-map && cd wildfire-map
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
python -m wildfire_map --download     # ~88 yearly files, a few hundred MB, cached in data/raw
python -m wildfire_map
pytest -q
```

## 🔭 Next steps
- Interactive Folium map with yearly slider.
- Burned area (MCD64A1) vs detections.
- Link to temperature / drought anomalies (ERA5) to explain bad years.

---
<sub>Charts styled with [pstyle](https://github.com/KRoT55/pstyle) · data: NASA FIRMS · built by <a href="https://github.com/KRoT55">KRoT55</a></sub>
