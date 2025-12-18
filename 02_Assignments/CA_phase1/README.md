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















