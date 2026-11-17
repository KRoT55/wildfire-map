"""Seasons, trends and hotspots."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as cfg


def monthly(df: pd.DataFrame) -> pd.DataFrame:
    """Fire detections per country × year × month (complete grid, zeros filled)."""
    m = df.groupby(["country", "year", "month"]).size().rename("fires")
    idx = pd.MultiIndex.from_product([df.country.unique(), sorted(df.year.unique()), range(1, 13)],
                                     names=["country", "year", "month"])
    return m.reindex(idx, fill_value=0).reset_index()


def season_profile(m: pd.DataFrame, split_year: int = 2014) -> pd.DataFrame:
    """Average monthly detections, early vs late period, per country."""
    m = m.assign(period=np.where(m.year < split_year, f"{m.year.min()}–{split_year - 1}",
                                 f"{split_year}–{m.year.max()}"))
    return m.groupby(["country", "period", "month"])["fires"].mean().reset_index()


def annual(df: pd.DataFrame) -> pd.DataFrame:
    a = df.groupby(["country", "year"]).agg(fires=("frp", "size"), frp_total=("frp", "sum"),
                                            frp_p95=("frp", lambda s: s.quantile(.95)))
    return a.reset_index()


def trend(a: pd.DataFrame) -> pd.DataFrame:
    """Linear trend of log(fires) per year → % change per decade, with a rough 95% CI."""
    rows = []
    for c, g in a.groupby("country"):
        x, y = g["year"].to_numpy(float), np.log(g["fires"].clip(lower=1).to_numpy(float))
        X = np.column_stack([np.ones_like(x), x - x.mean()])
        beta, res, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ beta
        se = np.sqrt(resid @ resid / (len(x) - 2) / ((x - x.mean()) ** 2).sum())
        to_pct = lambda b: (np.exp(b * 10) - 1) * 100
        rows.append({"country": c, "pct_per_decade": to_pct(beta[1]),
                     "lo": to_pct(beta[1] - 1.96 * se), "hi": to_pct(beta[1] + 1.96 * se),
                     "peak_year": int(g.loc[g["fires"].idxmax(), "year"]),
                     "peak_fires": int(g["fires"].max())})
    return pd.DataFrame(rows)


def hotspots(df: pd.DataFrame, top: int = 10, deg: float = cfg.GRID_DEG) -> pd.DataFrame:
    g = df.assign(lat=(df.latitude // deg) * deg + deg / 2, lon=(df.longitude // deg) * deg + deg / 2)
    h = g.groupby(["country", "lat", "lon"]).size().rename("fires").reset_index()
    h["per_year"] = h["fires"] / df["year"].nunique()
    return h.sort_values("fires", ascending=False).head(top)
