from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
REPORTS = ROOT / "reports"

# NASA FIRMS yearly country files, MODIS Collection 6.1 (same sensor family since 2000/2002,
# so years are comparable — VIIRS starts in 2012 and sees many more small fires).
URL = "https://firms.modaps.eosdis.nasa.gov/data/country/modis/{year}/modis_{year}_{country}.csv"
COUNTRIES = ["Australia", "Canada", "Brazil", "United_States"]
YEARS = list(range(2003, 2025))      # full years of Terra + Aqua
MIN_CONFIDENCE = 30                  # MODIS confidence 0–100; < 30 = low, often false alarms
FIRE_TYPE = 0                        # 0 = presumed vegetation fire (drop volcanoes, industry, offshore)
GRID_DEG = 1.0                       # hotspot grid cell size

for p in (DATA_RAW, DATA_PROCESSED, FIGURES):
    p.mkdir(parents=True, exist_ok=True)
