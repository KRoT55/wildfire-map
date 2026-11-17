import numpy as np
import pandas as pd
import pytest


def fake_firms(country, year, n, peak_month, lat, lon, seed=0):
    """FIRMS-like rows (tests only): seasonal peak, some low-confidence and non-vegetation rows."""
    rng = np.random.default_rng(seed + year)
    month = np.clip(np.round(rng.normal(peak_month, 1.5, n)), 1, 12).astype(int)
    day = rng.integers(1, 28, n)
    return pd.DataFrame({
        "latitude": rng.normal(lat, 3, n), "longitude": rng.normal(lon, 5, n),
        "brightness": 320.0, "scan": 1.0, "track": 1.0,
        "acq_date": [f"{year}-{m:02d}-{d:02d}" for m, d in zip(month, day)],
        "acq_time": 300, "satellite": "Terra", "instrument": "MODIS",
        "confidence": rng.integers(0, 101, n), "version": "6.1", "bright_t31": 290.0,
        "frp": rng.gamma(2, 15, n), "daynight": "D", "type": rng.choice([0, 0, 0, 0, 2], n)})


@pytest.fixture
def raw_dir(tmp_path):
    for y in range(2003, 2011):
        fake_firms("Australia", y, 400 + 60 * (y - 2003), 11, -20, 135).to_csv(
            tmp_path / f"modis_{y}_Australia.csv", index=False)
        fake_firms("Canada", y, 300, 7, 55, -110).to_csv(tmp_path / f"modis_{y}_Canada.csv", index=False)
    return tmp_path
