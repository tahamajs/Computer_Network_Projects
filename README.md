# CN — Computer Networks (repository root)

This repository collects course materials, assignments, experiments and tools used for the Computer Networks course.
It is organized for reproducible experiments (NS-2, P4, Mininet), LaTeX reports (Persian and English), and practical assignment code (web servers, P4 examples).

This README gives a concise quick-start, repository layout, and reproduction steps for the main experiments.

---

## Quick start (3 steps)

1. Clone:

```bash
git clone <repo-url> CN
cd CN
```

2. Install minimal prerequisites (example, Ubuntu):

```bash
sudo apt update
sudo apt install -y python3 python3-pip texlive-latex-recommended git
pip3 install matplotlib numpy
```

3. Reproduce the main TCP (CA_phase1) experiment (smoke):

```bash
cd 02_Assignments/CA_phase1
./run_all.sh        # convenience wrapper (smoke mode)
# or run the full pipeline manually:
cd codes
python3 run_experiments.py --runs 10 --simtime 1000
cd ../report && latexmk -pdf report.tex
```

Notes:

- Use `--ns-path /path/to/ns` to point to a custom ns-2 binary if `ns` is not on PATH.
- `run_all.sh` is a convenience wrapper that runs a smoke pipeline and builds the report.

---

## Top-level structure

- `01_Study_Materials/` — Books, slides, lecture notes
- `02_Assignments/` — Homeworks and computer assignments
  - `CA_phase1/` — NS-2 dumbbell simulations comparing TCP variants (Tahoe, Reno, Vegas)
  - `CA_phase0/` — Project artifacts and report for CA0
  - `Computer_Assignments/` — P4 examples, CA1 materials
  - `Homeworks/` — HW1, HW2 (web server), etc.
- `03_Past_Courses/` — Past semester materials and sample solutions
- `scripts/` — helper utilities (LaTeX wrappers, converters)
- `report/`, `results/`, `repor/` — various report sources and generated outputs (per-assignment)

Each assignment folder contains its own README with assignment-specific reproduction instructions.

---

## CA_phase1 (reproducible experiment) — quick reference

Location: `02_Assignments/CA_phase1`

Purpose: compare TCP Tahoe/Reno/Vegas on a dumbbell topology (100 Kb/s bottleneck, 100 Mb/s access links). Automation includes OTcl topology (`tcp_dumbbell.tcl`), Python orchestrator (`run_experiments.py`), trace parser (`analyze_trace.py`), and plotting.

Important files:

- `codes/tcp_dumbbell.tcl` — NS-2 topology and logging
- `codes/run_experiments.py` — orchestrates runs, calls analyzer, aggregates results
- `codes/analyze_trace.py` — trace parser → JSON/CSV metrics
- `report/report.tex` (and variants) — LaTeX report that embeds plots from `results/plots`
- `run_all.sh` (root of CA_phase1) — convenience wrapper

Outputs (default `results/`):

- `results/<Protocol>/runX.tr` — ns-2 trace per run
- `results/<Protocol>/runX_metrics.json` — parsed metrics
- `results/aggregate.json` — aggregated metrics across runs
- `results/plots/*.png` — figures used by the LaTeX report
- `results/summary_table.tex` — LaTeX table inserted into the report

Re-run analysis without re-simulating:

```bash
python3 run_experiments.py --skip-sim --out results_existing
```

---

## LaTeX hints (CA_phase1 report)

- Backup before editing: `cp report/report.tex report/report.tex.bak`
- The repository contains helper scripts to wrap English runs with `\lr{}` for Persian LaTeX. Use the masking-based wrapper (`scripts/latex_lr_wrapper.py`) and then run the fixer (`scripts/fix_lr_artifacts.py`) if needed.
- Compile with XeLaTeX for Persian fonts: `xelatex report_per_fixed.fixed.tex` or `latexmk -pdf report.tex` for the English variant.

---

## Prerequisites summary

- Python 3.8+ (matplotlib, numpy)
- ns-2 (for CA_phase1 simulations) — tested with ns-2.35
- LaTeX toolchain (xelatex / latexmk) to build PDFs
- (Optional) Mininet, P4 toolchain, BMv2 for CA1 examples

---

## Contributing & commits

- Create a feature branch `feature/<short-desc>` for non-trivial work.
- Use clear commit messages that explain _why_ the change was made.
- Keep generated artifacts (large PDFs, raw traces) out of git unless necessary; include sources and instructions instead.

If you want, I can run the full pipeline, translate Persian install guides (P4) to English, or add an automated `scripts/install_deps.sh` for Ubuntu. Tell me which task to pick next and I'll create files and commit with a clear message.

---

## Contact

For help reproducing results or fixing LaTeX issues, paste the exact error log and the few lines around the reported source location and I will update scripts or the report accordingly.

---

_Last updated: Dec 2025 — maintained by course author_
