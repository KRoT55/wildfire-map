"""Download yearly FIRMS country files and build one clean table."""
from __future__ import annotations

import time

import pandas as pd
import requests

from . import config as cfg

KEEP = ["latitude", "longitude", "acq_date", "acq_time", "confidence", "frp", "daynight", "type"]


def raw_path(country: str, year: int):
    return cfg.DATA_RAW / f"modis_{year}_{country}.csv"


def download(countries=cfg.COUNTRIES, years=cfg.YEARS, force: bool = False) -> list[str]:
    """Returns the list of files that could not be downloaded (kept going on errors)."""
    missing = []
    for c in countries:
        for y in years:
            p = raw_path(c, y)
            if p.exists() and not force:
                continue
            try:
                r = requests.get(cfg.URL.format(year=y, country=c), timeout=180)
                r.raise_for_status()
                p.write_bytes(r.content)
                time.sleep(0.5)
            except requests.RequestException:
                missing.append(f"{c} {y}")
    return missing


def clean(df: pd.DataFrame, country: str) -> pd.DataFrame:
    d = df[[c for c in KEEP if c in df.columns]].copy()
    d["confidence"] = pd.to_numeric(d["confidence"], errors="coerce")
    d = d[(d["confidence"] >= cfg.MIN_CONFIDENCE)]
    if "type" in d:
        d = d[d["type"] == cfg.FIRE_TYPE]
    d["date"] = pd.to_datetime(d["acq_date"])
    d["year"], d["month"] = d["date"].dt.year, d["date"].dt.month
    d["country"] = country.replace("_", " ")
    return d.drop(columns=["acq_date"]).reset_index(drop=True)


def load(countries=cfg.COUNTRIES, years=cfg.YEARS) -> pd.DataFrame:
    cache = cfg.DATA_PROCESSED / "fires.csv.gz"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["date"])
    parts = []
    for c in countries:
        for y in years:
            p = raw_path(c, y)
            if p.exists():
                parts.append(clean(pd.read_csv(p), c))
    if not parts:
        raise FileNotFoundError("No FIRMS files in data/raw — run `python -m wildfire_map --download`.")
    out = pd.concat(parts, ignore_index=True)
    out.to_csv(cache, index=False)
    return out
