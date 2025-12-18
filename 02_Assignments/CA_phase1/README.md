# CA_phase1 — TCP experiments with NS-2 (Tahoe / Reno / Vegas)

## Overview

This directory contains a reproducible NS-2 study comparing TCP Tahoe, Reno and Vegas on a dumbbell topology. The repository includes:
- OTcl topology (`tcp_dumbbell.tcl`) and simulation scripts
- Python tooling to orchestrate runs, parse traces and plot results
- LaTeX report sources and a compiled report
- Convenience scripts to build the report and run a smoke pipeline

Purpose of this README:
- Explain the project goals, required software and how to reproduce the experiments and report
- Describe repo layout and important scripts/outputs
- Give quick troubleshooting notes and recommended next steps

## Authors

- Taha Majlesi

## What this study does (short)

- Sets up a 2-flow dumbbell topology with a 100 Kb/s bottleneck and 100 Mb/s access links (with randomized access delays on one side).
- Runs 10 independent 1000 s simulations per TCP variant (Tahoe, Reno, Vegas).
- Parses NS-2 traces to compute per-flow throughput, RTT and packet-loss, aggregates results, and generates plots + a LaTeX report.

## Repo layout (important files)

- `codes/` — simulation and analysis code:
  - `tcp_dumbbell.tcl` — NS-2 topology and trace/summary generation
  - `run_experiments.py` — orchestrates multi-run simulations, calls analyzer, aggregates results
  - `analyze_trace.py` — trace parser that produces per-run JSON/CSV metrics
- `report/` — LaTeX sources and helper scripts:
  - `report.tex`, `report_clean.tex`, `report_per.tex` — report sources (English / Persian variants)
  - `convert.py` — helper invoked by the report pipeline
  - `NNN.pdf`, `Sample_report.pdf`, ... — example/reference PDFs
- `run_all.sh` (project root) — convenience wrapper that runs experiments (smoke mode) and builds the LaTeX report
- `results/` — generated at runtime: per-protocol/run traces, metrics JSON, plots, aggregated JSON and LaTeX summary table
- `description/` — assignment brief(s) and supporting documents

## Requirements (minimum)

- NS-2 (tested with ns-2.35) available as `ns` or provide `--ns-path`
- Python 3.8+ with: matplotlib, numpy (install via pip)
- Unix-like shell (Linux recommended if you plan to build anything OS-level)
- LaTeX toolchain (`pdflatex` or `latexmk`) to build the PDF report

If you plan to extend to P4/BMv2 experiments, see other folders; this study uses NS-2 only.

## Quick reproduction (smoke)

From the repository root (02_Assignments/CA_phase1):

1. Install prerequisites (example, Ubuntu):
   sudo apt update && sudo apt install -y build-essential python3-pip texlive-latex-recommended texlive-fonts-recommended
   pip3 install -r requirements.txt  # if a requirements file exists; otherwise pip3 install matplotlib numpy

2. Run the convenience wrapper (smoke pre-configured):
   ./run_all.sh

   - The wrapper runs the Python orchestrator in smoke mode (`--is-smoke` / `--skip-sim` by default in the convenience script) and then builds the LaTeX report in `report/`.

3. Or run the full experiment pipeline manually:
   cd codes
   python3 run_experiments.py --runs 10 --simtime 1000

   Useful flags:
   --ns-path /path/to/ns         # custom ns binary
   --out results_custom          # output directory
   --skip-sim                    # skip simulation and re-run analysis/plots only
   --bin-size <seconds>          # aggregation bin size for throughput plots
   --queue-sample <seconds>      # queue sampling interval

4. Outputs will appear under `results/`:
   - `results/<Protocol>/runX.tr` — raw ns-2 trace per run
   - `results/<Protocol>/runX_metrics.json` — parsed metrics per run
   - `results/aggregate.json` — aggregated means across runs
   - `results/plots/*.png` — plots used by the LaTeX report
   - `results/summary_table.tex` — LaTeX table inserted in the report

## How the automation works

- `run_experiments.py` iterates protocols and runs, invokes the OTcl script to produce `.tr` and `.txt` summary files, calls `analyze_trace.py` to turn traces into JSON/CSV metrics, and aggregates results into `aggregate.json` and plot images.
- The LaTeX report reads `results/plots/` and `results/summary_table.tex` to embed figures and tables. If figures are missing the report uses placeholder boxes so compilation does not fail.
- `run_all.sh` is a convenience wrapper that runs the orchestrator (smoke) and then compiles the LaTeX report.

## Recommended workflow for reproducible results

1. Backup LaTeX sources before edits:
   cp report/report.tex report/report.tex.bak
2. Run full experiments (or `--skip-sim` if you already have `results/`)
3. Inspect `results/aggregate.json` for aggregated numbers
4. Rebuild the LaTeX PDF (in `report/`) to embed fresh plots:
   cd report && latexmk -pdf report.tex

## Troubleshooting

- "ns not found": provide `--ns-path` to `run_experiments.py` or install ns-2 and add to PATH
- "matplotlib missing": pip3 install matplotlib
- "plots missing in report": ensure `results/plots/*.png` exist (re-run analysis or run with `--skip-sim` disabled)
- If LaTeX compilation fails, inspect the `.log` produced in `report/` and confirm image files exist with the expected names

## Notes, assumptions and limitations

- The simulation models only two long-lived FTP flows; it does not include bursty short flows or heterogeneous cross-traffic.
- Link losses are only from DropTail queue drops at the bottleneck; no random link loss is modeled.
- RTT samples are the smoothed estimator reported by TCP agents (`srtt`) sampled every 0.5 s — not per-packet RTT.
- Results are primarily for ns-2.35; different ns versions may change some defaults.

## Next steps I can implement for you

- Add a `scripts/install_deps.sh` (Ubuntu) to install Python and LaTeX deps
- Provide `run_all.sh` enhancements (explicit full-run mode, `--force-rebuild` flags)
- Extract experiment parameters into `experiment_parameters.md` or a small YAML for easier reproducibility
- Add a `--smoke` preset in `run_experiments.py` for CI-friendly quick checks

---
README added/updated by assistant. Tell me which next step above you'd like me to implement and I'll create the files and commit them.

CA Phase1 — TCP Comparison (ns-2)
=================================

This folder contains the NS-2 experiment scripts, analysis tooling, and curated results for the CA Phase1 assignment (TCP Reno, Tahoe, Vegas comparison on a dumbbell topology).

Contents
--------
- `codes/` — orchestration and OTcl topology scripts:
  - `run_experiments.py` — runs simulations (or re-parses existing traces), aggregates and plots results.
  - `tcp_dumbbell.tcl` — NS-2 simulation script (protocol choice via `-proto` flag).

- `results/` — curated deliverables (plots, compact CSVs, aggregate JSON, LaTeX table). This is what you should submit.

- `report/` — LaTeX report (`report.tex`) describing the experiment, methodology, and interpretation of results.

Quick start (smoke test)
------------------------
1. Build or locate an `ns` binary (ns-2). Point `--ns-path` to it.
2. From the `codes/` folder run a quick smoke test:

```bash
python3 run_experiments.py --runs 1 --simtime 2 --ns-path ../ns-allinone-2.36.rc2/ns-2.36/ns --out ../results_smoke
```

Full experiment (10 runs × 1000s)
--------------------------------
From the `codes/` folder:

```bash
python3 run_experiments.py --runs 10 --simtime 1000 --ns-path ../ns-allinone-2.36.rc2/ns-2.36/ns --out ../results_full
```

This runs three protocols (Tahoe/Reno/Vegas) and stores per-run traces, per-run JSON metrics, aggregated CSVs, and plots under the output directory.

Re-aggregate without re-running simulations
------------------------------------------
If you already have traces in `results_full/`, skip simulations and re-generate plots/CSV with:

```bash
python3 run_experiments.py --skip-sim --runs 10 --simtime 1000 --out ../results_full
```

Report compilation
------------------
From the `report/` directory run:

```bash
pdflatex report.tex
pdflatex report.tex
```

Files to submit
---------------
- `report/report.pdf` (compiled from `report.tex`)
- `codes/` scripts used to run experiments
- `results/` (curated: `plots/`, `csv/`, `aggregate.json`, `summary_table.tex`)

Notes & Reproducibility
-----------------------
- The `.gitignore` keeps the heavy `ns-allinone` trees and raw traces out of version control. Include `results/` when creating the submission bundle.
- For auditability, include the git commit hash and the `results/` directory.

If you want, I can:
- Compile `report.tex` to PDF for you now
- Create a submission ZIP containing only the necessary files
- Push a branch or create a commit with the final message















