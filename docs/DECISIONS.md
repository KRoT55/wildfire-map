# Decision log

## 001 — MODIS C6.1 yearly country files
Same sensor family across 2003–2024; simple CSVs; country split keeps downloads manageable.

## 002 — Confidence ≥ 30 and type == 0
Removes low-confidence and non-vegetation detections (volcanoes, industry, offshore gas flares).

## 003 — Trend as % per decade on log counts with 95% CI
Comparable across countries of very different fire activity; CI warns when year-to-year noise dominates.
