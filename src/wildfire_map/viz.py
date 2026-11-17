"""Charts through pstyle (KRoT55 Terminal style)."""
from __future__ import annotations

from pathlib import Path

import matplotlib.colors as mcolors
import numpy as np
import pandas as pd

import pstyle
from pstyle import palette as P

PROJECT = "wildfire-map"
SRC = "NASA FIRMS MODIS C6.1, confidence ≥ 30, vegetation fires"
MONTHS = "JFMAMJJASOND"


def map_png(df: pd.DataFrame, s: dict, path: Path) -> Path:
    fig, ax = pstyle.figure("Where it burns", f"MODIS fire detections {s['years']} · log density, 0.5° cells",
                            source=SRC, project=PROJECT,
                            kpis=[(f"{s['detections'] / 1e6:.1f}M", "detections"),
                                  (s["top_country"], "most fires")],
                            command="python -m wildfire_map --map",
                            rect=pstyle.plot_rect(bottom=0.03))
    cmap = mcolors.LinearSegmentedColormap.from_list("fire", ["#1b2a20", "#d28e05", "#e76624", "#eb6263", "#ffe8a3"])
    hb = ax.hexbin(df.longitude, df.latitude, gridsize=180, bins="log", cmap=cmap, mincnt=1,
                   linewidths=0, zorder=3)
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(True, alpha=0.4)
    ax.set_xlabel("longitude")
    ax.set_ylabel("latitude")
    cb = fig.colorbar(hb, ax=ax, fraction=0.02, pad=0.01)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=P.INK2, labelsize=8)
    cb.set_label("detections per cell (log)", color=P.INK2, fontsize=8)
    pstyle.save(fig, path)
    return path


def seasons_png(prof: pd.DataFrame, path: Path) -> Path:
    countries = sorted(prof.country.unique())
    periods = sorted(prof.period.unique())
    fig, _ = pstyle.figure("Fire seasons, then and now", "mean detections per month · early vs late period",
                           source=SRC, project=PROJECT, command="python -m wildfire_map --seasons")
    fig.axes[-1].remove()
    x0, w, gap = pstyle.mpl_theme.X0 + 0.035, 0.85, 0.04
    cw = (w - gap * (len(countries) - 1)) / len(countries)
    for i, c in enumerate(countries):
        ax = fig.add_axes([x0 + i * (cw + gap), 0.17, cw, pstyle.mpl_theme.PLOT_H - 0.04])
        for j, p in enumerate(periods):
            d = prof[(prof.country == c) & (prof.period == p)]
            ax.plot(d.month, d.fires / 1000, color=P.SERIES[j], lw=2.2 if j else 1.6,
                    ls="-" if j else (0, (3, 2)), label=p)
        ax.set_title(c, fontsize=10, color=P.NEON, loc="left", family=P.FONT)
        ax.set_xticks(range(1, 13), list(MONTHS))
        ax.tick_params(labelsize=8)
        if i == 0:
            ax.set_ylabel("thousand detections")
            ax.legend(loc="upper left", fontsize=8)
    pstyle.save(fig, path)
    return path


def annual_png(a: pd.DataFrame, path: Path) -> Path:
    fig, ax = pstyle.figure("Year by year", "fire detections per year", source=SRC, project=PROJECT,
                            command="python -m wildfire_map --annual")
    for c, g in a.groupby("country"):
        ax.plot(g.year, g.fires / 1000, label=c, marker="o", ms=3.5)
    ax.set_xlim(a.year.min(), a.year.max() + 4.5)
    pstyle.glow(ax)
    pstyle.label_ends(ax, fmt="{:.0f}k")
    ax.set_ylabel("thousand detections")
    pstyle.save(fig, path)
    return path


def trend_png(t: pd.DataFrame, s: dict, path: Path) -> Path:
    t = t.sort_values("pct_per_decade").reset_index(drop=True)
    fig, ax = pstyle.figure("Is it getting worse?", f"trend in yearly detections, % per decade, 95% CI · {s['years']}",
                            source=SRC, project=PROJECT, command="python -m wildfire_map --trend",
                            rect=pstyle.plot_rect(left=0.08, right=0.06, bottom=0.03))
    y = np.arange(len(t))
    colors = [P.DIVERGING[-2] if v > 0 else P.DIVERGING[1] for v in t.pct_per_decade]
    ax.axvline(0, color=P.INK2, lw=1)
    ax.hlines(y, t.lo, t.hi, colors=colors, lw=3, zorder=3)
    ax.scatter(t.pct_per_decade, y, color=colors, s=70, edgecolor=P.SURFACE, linewidth=2, zorder=4)
    for yi, r in t.iterrows():
        ax.text(r.hi + 2, yi, f"{r.pct_per_decade:+.0f}%  (peak {r.peak_year})", va="center",
                fontsize=9.5, color=P.INK, family=P.FONT, fontweight="bold")
    span = t.hi.max() - min(t.lo.min(), 0)
    ax.set_xlim(min(t.lo.min(), 0) - span * 0.05, t.hi.max() + span * 0.35)
    ax.set_yticks(y, t.country)
    ax.set_ylim(-0.6, len(t) - 0.4)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("% change per decade")
    pstyle.save(fig, path)
    return path
