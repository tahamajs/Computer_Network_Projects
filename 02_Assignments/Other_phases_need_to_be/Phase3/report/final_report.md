# Phase 3 — Final Report

## Executive Summary

This report summarizes the Phase 3 experiments (AODV mobility sweep and Distance-Vector analysis) using synthetic traces, lightweight parsing, plotting and a simple ML summary. Key findings:

- Packet Delivery Ratio (PDR) degrades as node speed increases (≈96% @0 m/s → ≈48% @20 m/s).
- Regression on mean PDR vs speed (quadratic) yields R² ≈ 0.986.
- No statistical anomalies detected in the sample (0 anomalies over 12 samples).

## Methods

- Synthetic traces generated for speeds [0, 5, 10, 20] and seeds [1,2,3].
- Traces parsed to `results.csv` with per-trace metrics.
- Simple matplotlib plots created: `pdr_vs_speed.png`, `delay_vs_speed.png`.
- Lightweight ML analysis created `ml_analysis_summary.json` with per-speed aggregates and a quadratic fit.

## Results

### Aggregate metrics by speed (mean ± std)

| Speed (m/s) | Mean PDR | Std PDR | Mean Delay (ms) | Std Delay (ms) |
| ----------: | -------: | ------: | --------------: | -------------: |
|           0 |   0.9602 |  0.0032 |          0.1045 |         0.0007 |
|           5 |   0.8960 |  0.0100 |          0.1037 |         0.0012 |
|          10 |   0.7179 |  0.0167 |          0.1035 |         0.0023 |
|          20 |   0.4791 |  0.0146 |          0.1052 |         0.0012 |

(Results taken from `ml_analysis_summary.json`.)

### Regression

Quadratic fit coefficients (highest → constant):

```
coeffs = [-0.0001909, -0.0210721, 0.9727434]
R² = 0.9862
```

Interpretation: strong fit showing PDR decreases with speed.

### Plots

- PDR vs speed: `pdr_vs_speed.png`
- Delay vs speed: `delay_vs_speed.png`

(Images saved in repository root.)

## Files produced

- Synthetic traces: `Phase3/code/traces/phase3_aodv_<speed>_<seed>.tr`
- Parsed CSV: `Phase3/report/results.csv`
- Plots: `pdr_vs_speed.png`, `delay_vs_speed.png` (repo root)
- ML summary: `ml_analysis_summary.json`
- This final report: `Phase3/report/final_report.md`

## Reproducibility

To reproduce locally (recommended in a virtualenv):

1. Install deps: `pip install -r requirements.txt` (or at least numpy, matplotlib, scipy)
2. Run full pipeline: `python3 report/run_full_pipeline.py --output-dir report/automated_output`
3. Open `report/final_report.md` or convert to PDF with pandoc:
   `pandoc report/final_report.md -o report/final_report.pdf`

## Limitations

- Advanced plotting and ML used lightweight fallbacks due to missing packages (seaborn, scikit-learn, statsmodels). For full analysis, install those packages and re-run ML pipeline.
- Synthetic trace model is simplified — replace with NS-2 actual traces for real experiments.

## Next steps (recommended)

1. Install full Python deps and re-run ML pipeline for richer models.
2. Increase simulation duration / seeds to stabilize statistics.
3. Run DV simulator variants and include convergence JSON outputs in the report.

---

Report generated automatically. If you want a PDF version, I can attempt to convert it here (pandoc may not be available) or give conversion instructions.

