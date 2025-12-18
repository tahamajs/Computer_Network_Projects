# Phase 3 — Complete Report

## Executive Summary

This complete report collects the synthetic AODV experiments, Distance-Vector simulator results, visualizations and a basic ML summary produced by the analysis pipeline. Main findings:

- Packet Delivery Ratio (PDR) decreases as mobility increases: mean PDR ≈ 0.96 @ 0 m/s → 0.48 @ 20 m/s.
- Quadratic regression of mean PDR vs speed has R² ≈ 0.986, indicating a strong mobility–PDR relationship.
- The Distance-Vector simulator converged in 3 iterations on the sample topology; DV results are saved to `code/dv_results.json`.

---

## Methods

- Synthetic traces were generated (speeds 0,5,10,20; seeds 1,2,3) using the provided generator.
- Traces were parsed to `report/results.csv`.
- Visualizations created (matplotlib fallback): PDR vs speed and Delay vs speed.
- Lightweight ML analysis computed per-speed averages and a quadratic fit (saved as `ml_analysis_summary.json`).
- The C++ Distance-Vector simulator (`code/distance_vector`) was compiled and run on `code/sample_topo.txt`; output saved to `code/dv_results.json`.

---

## Parsed Results (per-speed aggregates)

| Speed (m/s) | N samples | Mean PDR | Std PDR | Mean Delay (ms) | Std Delay (ms) |
| ----------: | --------: | -------: | ------: | --------------: | -------------: |
|           0 |         3 |   0.9602 |  0.0032 |          0.1045 |         0.0007 |
|           5 |         3 |   0.8960 |  0.0100 |          0.1037 |         0.0012 |
|          10 |         3 |   0.7179 |  0.0167 |          0.1035 |         0.0023 |
|          20 |         3 |   0.4791 |  0.0146 |          0.1052 |         0.0012 |

(Data from `ml_analysis_summary.json` produced by the lightweight analysis.)

---

## Regression (PDR vs speed)

Quadratic regression coefficients (highest → constant):

```
coeffs = [-0.00019090909090909095, -0.021072121212121212, 0.9727434343434346]
R² = 0.9862
```

Interpretation: strong downward trend in PDR with speed.

---

## Visualizations

- PDR vs speed: see `pdr_vs_speed.png`
- Delay vs speed: see `delay_vs_speed.png`

(Images are saved in the repository root; open them in your viewer.)

---

## Distance-Vector Simulator Results

DV simulation (sample_topo.txt) summary (from `code/dv_results.json`):

- Topology: 4 nodes, 5 edges
- Configuration: synchronous updates (default), poison_reverse disabled
- Converged in 3 iterations
- Total messages exchanged: 30
- Total route changes: 9

Final routing tables (per-node):

- Node 0: routes to 0(0 via 0), 1(1 via 1), 2(2 via 1), 3(3 via 1)
- Node 1: routes to 0(1 via 0), 1(0 via 1), 2(1 via 2), 3(2 via 2)
- Node 2: routes to 0(2 via 1), 1(1 via 1), 2(0 via 2), 3(1 via 3)
- Node 3: routes to 0(3 via 2), 1(2 via 2), 2(1 via 2), 3(0 via 3)

Full JSON: `code/dv_results.json`.

---

## ML Summary (lightweight)

A small summary (`ml_analysis_summary.json`) contains per-speed means and the regression above; anomaly count = 0 in the sample.

---

## Files produced by the run

- Synthetic traces: `code/traces/phase3_aodv_<speed>_<seed>.tr` (12 files)
- Trace metadata: `code/traces/generation_metadata.json`
- Parsed CSV: `report/results.csv`
- Plots: `pdr_vs_speed.png`, `delay_vs_speed.png` (repo root)
- Lightweight ML summary: `ml_analysis_summary.json` (repo root)
- DV simulator binary & results: `code/distance_vector`, `code/dv_results.json`
- Final report (this file): `report/final_report_complete.md`

---

## Reproducibility and next steps

1. For full ML analysis and richer plots, install the Python packages: seaborn, scikit-learn, statsmodels, plotly; then run `report/ml_performance_analyzer.py`.
2. To convert this Markdown to PDF, install a TeX engine (pdflatex) and run `pandoc` or `pdflatex` on the .tex produced by pandoc.
3. To improve statistics, increase simulation time and number of seeds.

---

Report generated automatically by the analysis pipeline. If you want, I will also create an HTML version that embeds the images and the DV/ML tables for easy viewing — say "make HTML" and I'll add it.
