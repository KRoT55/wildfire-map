import pandas as pd
import pytest

from wildfire_map import analysis as A
from wildfire_map import config, data, pipeline


@pytest.fixture
def df(raw_dir, monkeypatch, tmp_path):
    monkeypatch.setattr(config, "DATA_RAW", raw_dir)
    monkeypatch.setattr(config, "DATA_PROCESSED", tmp_path / "proc")
    (tmp_path / "proc").mkdir()
    return data.load(["Australia", "Canada"], range(2003, 2011))


def test_clean_filters_confidence_and_type(df):
    assert (df.confidence >= config.MIN_CONFIDENCE).all()
    assert (df.type == 0).all()
    assert set(df.country) == {"Australia", "Canada"}


def test_monthly_grid_complete(df):
    m = A.monthly(df)
    assert len(m) == 2 * 8 * 12
    assert m.groupby("country")["fires"].sum().sum() == len(df)


def test_seasons_peak_where_expected(df):
    prof = A.season_profile(A.monthly(df), split_year=2007)
    peak = prof.groupby("country").apply(lambda g: g.loc[g.fires.idxmax(), "month"], include_groups=False)
    assert peak["Australia"] in (10, 11, 12)
    assert peak["Canada"] in (6, 7, 8)


def test_trend_detects_growth(df):
    t = A.trend(A.annual(df)).set_index("country")
    assert t.loc["Australia", "pct_per_decade"] > 50          # +60 rows/yr on ~400
    assert abs(t.loc["Canada", "pct_per_decade"]) < 25


def test_pipeline_writes_figures(df, monkeypatch, tmp_path):
    monkeypatch.setattr(config, "FIGURES", tmp_path)
    monkeypatch.setattr(config, "REPORTS", tmp_path)
    monkeypatch.setattr(data, "load", lambda: df)
    pipeline.main(["--no-readme"])
    assert {"cover.png", "seasons.png", "annual.png", "trend.png"} <= {p.name for p in tmp_path.iterdir()}
