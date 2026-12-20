"""python -m wildfire_map [--download]  -> figures, tables, summary.json, README results."""
from __future__ import annotations

import argparse
import json
import sys

from . import analysis as A
from . import config as cfg
from . import data, viz


def update_readme(s: dict, t) -> None:
    readme = cfg.ROOT / "README.md"
    start, end = "<!-- results:start -->", "<!-- results:end -->"
    text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    if start not in text:
        return
    rows = ["| Country | Trend per decade (95% CI) | Peak year | Peak detections |", "|---|---:|---:|---:|"]
    for _, r in t.sort_values("pct_per_decade").iterrows():
        rows.append(f"| {r.country} | **{r.pct_per_decade:+.0f}%** ({r.lo:+.0f}…{r.hi:+.0f}) | "
                    f"{r.peak_year} | {r.peak_fires:,} |")
    block = "\n".join([start, f"*{s['detections']:,} detections, {s['years']}, {len(t)} countries.*", "",
                       *rows, "", "![seasons](reports/figures/seasons.png)",
                       "![annual](reports/figures/annual.png)", "![trend](reports/figures/trend.png)", end])
    a, b = text.index(start), text.index(end) + len(end)
    readme.write_text(text[:a] + block + text[b:], encoding="utf-8")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="wildfire_map")
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--no-readme", action="store_true")
    a = ap.parse_args(argv)
    print("wildfire-map · made by KRoT55 · github.com/KRoT55", file=sys.stderr)
    if a.download:
        missing = data.download()
        if missing:
            print("could not download:", ", ".join(missing))
    df = data.load()
    m = A.monthly(df)
    an = A.annual(df)
    t = A.trend(an)
    s = {"detections": int(len(df)), "years": f"{df.year.min()}–{df.year.max()}",
         "top_country": df.country.value_counts().idxmax(),
         "hotspots": A.hotspots(df).to_dict("records")}
    f = cfg.FIGURES
    viz.map_png(df, s, f / "cover.png")
    viz.seasons_png(A.season_profile(m), f / "seasons.png")
    viz.annual_png(an, f / "annual.png")
    viz.trend_png(t, s, f / "trend.png")
    an.to_csv(cfg.REPORTS / "annual.csv", index=False)
    t.round(2).to_csv(cfg.REPORTS / "trend.csv", index=False)
    (cfg.REPORTS / "summary.json").write_text(json.dumps(s, indent=2, default=float), encoding="utf-8")
    if not a.no_readme:
        update_readme(s, t)
    print(t.round(1).to_string())


if __name__ == "__main__":
    main()
