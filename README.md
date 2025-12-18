# CN — Computer Networks (repository root)

This repository collects course materials, assignments, experiments and tools used for the Computer Networks course.
It is organized for reproducible experiments (NS-2, P4, Mininet), LaTeX reports (Persian and English), and practical assignment code (web servers, P4 examples).

This README offers a detailed, actionable guide to reproduce the main experiments, build reports, and contribute safely.

---

## Quick start (3 steps)

1. Clone the repository

```bash
git clone <repo-url> CN
cd CN
```

2. Install minimal prerequisites (Ubuntu example)

```bash
sudo apt update
sudo apt install -y python3 python3-pip git build-essential texlive-latex-recommended texlive-xetex latexmk
pip3 install --user matplotlib numpy
```

macOS (Homebrew):

```bash
brew install python git basictex
pip3 install --user matplotlib numpy
```

3. Reproduce the CA_phase1 TCP experiment (smoke)

```bash
cd 02_Assignments/CA_phase1
./run_all.sh          # convenience wrapper: smoke run + build report
# or run full pipeline manually:
cd codes
python3 run_experiments.py --runs 10 --simtime 1000
# build the report (from report/)
cd ../report && latexmk -pdf report.tex
```

Notes:

- If `ns` (ns-2) is not on your PATH, pass `--ns-path /path/to/ns` to `run_experiments.py`.
- `run_all.sh` is a convenience wrapper that runs a smoke pipeline and attempts to build the report; inspect logs under `results/`.

---

## Detailed repository layout

Top-level folders (short):

- `01_Study_Materials/` — books, slides, lecture notes
- `02_Assignments/` — coursework (Homeworks, Computer_Assignments, CA_phase1, CA_phase0)
- `03_Past_Courses/` — archived past materials and example solutions
- `scripts/` — helper utilities (LaTeX wrappers, other converters)
- `report/`, `repor/`, `results/` — report sources and generated outputs per assignment

Per-assignment READMEs

- Each assignment folder (e.g., `02_Assignments/CA_phase1`) contains its own README with specific reproduction steps — read it first.

---

## CA_phase1 — full reproduction details (TCP Tahoe / Reno / Vegas)

Location: `02_Assignments/CA_phase1`

Goal: Compare TCP variants on a dumbbell topology using NS-2, parse traces and produce a LaTeX report with plots and aggregated tables.

Important scripts and purpose:

- `codes/tcp_dumbbell.tcl` — OTcl topology and tracing (flags: `-proto`, `-run`, `-seed`, `-simtime`, `-trace`, `-summary`, `-varMin`, `-varMax`).
- `codes/run_experiments.py` — driver: iterates protocols and runs, spawns `ns` with `tcp_dumbbell.tcl`, calls analyzer, aggregates metrics and produces plots.
- `codes/analyze_trace.py` — trace parser that reads `.tr` files and `.txt` summaries to produce per-run JSON metrics (throughput_bps, recv_bytes, recv_packets, sent_packets, drops, loss_rate, srtt_seconds).
- `report/` — LaTeX sources that include generated PNG plots and `results/summary_table.tex`.
- `run_all.sh` — top-level convenience wrapper: runs smoke pipeline and builds the report (see file header for behavior).

Full reproduction (recommended):

1. Ensure prerequisites are installed (see "Prerequisites and installation").
2. From `02_Assignments/CA_phase1` run the full experiments:

```bash
cd 02_Assignments/CA_phase1/codes
python3 run_experiments.py --runs 10 --simtime 1000 --out ../results_full
```

3. After runs finish, inspect `../results_full` and regenerate the report:

```bash
cd ../report && latexmk -pdf report.tex
```

Common optional flags (run_experiments.py):

- `--ns-path PATH` — point to custom ns-2 binary
- `--runs N` — number of independent runs per protocol (default 10)
- `--simtime SECONDS` — simulation length (default 1000)
- `--out PATH` — output directory
- `--skip-sim` — skip simulation stage; parse existing traces and re-generate plots
- `--bin-size FLOAT` — throughput aggregation bin size (seconds)
- `--queue-sample FLOAT` — queue sampling interval (seconds)

Outputs and file formats

- `results/<Protocol>/runX.tr` — raw ns-2 trace (event-based)
- `results/<Protocol>/runX.txt` — human-readable summary written by OTcl script
- `results/<Protocol>/runX_metrics.json` — parsed metrics (per-run JSON)
- `results/aggregate.json` — aggregated means across runs
- `results/plots/*.png` — plots used by report (throughput, RTT, loss, CDFs, queue occupancy)
- `results/summary_table.tex` — LaTeX table inserted into the report

Example JSON schema (per-run metrics):

```json
{
  "trace": "results/Tahoe/run1.tr",
  "duration_seconds": 1000,
  "flows": {
    "1": {
      "throughput_bps": 117000,
      "recv_bytes": 14625000,
      "recv_packets": 14625,
      "sent_packets": 14700,
      "drops": 625,
      "loss_rate": 0.0426,
      "srtt_seconds": 0.450
    },
    "2": { ... }
  }
}
```

Tips for successful runs

- Prefer Linux for NS-2 simulations (ns-allinone builds easier).
- Use `--skip-sim` to debug parsing/plotting after you have traces.
- Keep `results/` per-experiment and do not commit large `results_full/` into git; package outputs separately for submission.

---

## LaTeX pipeline and Persian text handling

This repo contains helper scripts to wrap ASCII/English runs in Persian LaTeX with `\lr{...}` safely.

Scripts:

- `scripts/latex_lr_wrapper.py` — masking-based safe wrapper (preferred). Default: reads `02_Assignments/CA_phase1/report/report_per.tex` and writes `report_per_lr.tex`.
- `scripts/wrap_english_lr.py` — heuristic wrapper (fast but riskier).
- `scripts/add_lr_simple.py` — simpler wrapper used during development.
- `scripts/fix_lr_artifacts.py` — post-fix aggressive removals to prevent `\lr{}` inside command arguments and table preambles; keep backups.

Recommended flow (safe):

```bash
cp 02_Assignments/CA_phase1/report/report_per.tex 02_Assignments/CA_phase1/report/report_per.tex.bak
python3 scripts/latex_lr_wrapper.py               # produces report_per_lr.tex
# inspect report_per_lr.tex, then
python3 scripts/fix_lr_artifacts.py report_per_lr.tex
# compile with xelatex if Persian fonts required
cd 02_Assignments/CA_phase1/report
xelatex report_per_fixed.fixed.tex
# run twice to resolve references
```

If compilation fails, open the `.log` and paste the first error and surrounding lines in an issue — the wrapper/fixer can be adjusted.

---

## Prerequisites and installation pointers

Minimum software

- Python 3.8+ (matplotlib, numpy)
- LaTeX toolchain: `xelatex` (for Persian) or `latexmk`/`pdflatex` for English variants
- ns-2 (for CA_phase1) — tested with ns-2.35
- (Optional) Mininet / P4 / BMv2 for CA1 examples

Installing ns-2 (high level guidance)

- Use ns-allinone-2.35 and follow its README — building requires: gcc/g++, make, tcl/tk dev packages, perl, zlib, libx11-dev, and more.
- Prefer Ubuntu 18.04/20.04 for known compatibility. If you want, I can add a step-by-step `scripts/install_ns2_ubuntu.sh` (dry-run) and commit it.

Python dependencies

- If a `requirements.txt` exists, run `pip3 install -r requirements.txt`
- Otherwise: `pip3 install matplotlib numpy pandas` (pandas optional for CSV output)

LaTeX dependencies

- Install TeX Live or BasicTeX; for Persian support install `xepersian` and appropriate fonts (e.g., Far_Nazanin included under `report/Far_Nazanin/` if present).

---

## Troubleshooting (common errors & fixes)

1. "ns: command not found"

- Solution: install ns-2 or provide `--ns-path /path/to/ns`.

2. Matplotlib import errors

- Solution: `pip3 install matplotlib` and ensure Python3 used by scripts is same as `python3` executable.

3. LaTeX errors caused by `\lr{}` inside table preamble or macro arguments

- Solution: run `scripts/fix_lr_artifacts.py` and inspect the fixed file; revert to `.bak` if necessary.

4. Missing PNGs in report

- Ensure `results/plots/*.png` exist; re-run `run_experiments.py` with `--skip-sim` disabled or regenerate plots using `--skip-sim` if traces are present.

5. Permission denied when running scripts

- Run: `chmod +x run_all.sh` or use `python3 script.py` directly.

If you encounter a different error, paste the exact error and the few lines of context; I will update scripts or instructions accordingly.

---

## Contribution & git workflow

- Branching: `git checkout -b feature/<short-desc>` for new features
- Commit messages: be explicit about _why_ the change was made

Example commit message:

```
feat: add smoke-run helper and update README for CA_phase1

- Adds run_all.sh wrapper
- Documents reproduction steps and expected outputs
```

- Avoid committing large outputs (`results_full/`, `ns-allinone*`) — add them to `.gitignore` and create separate submission bundles containing only required artifacts.

---

## Packaging results for submission

Recommended minimal submission contents in a ZIP:

- `codes/` (scripts used to run experiments)
- `report/` (LaTeX source and compiled `report.pdf`)
- `results/plots/`, `results/aggregate.json`, `results/summary_table.tex`
- small README with reproduction steps and git commit hash

Create ZIP example:

```bash
git rev-parse --short HEAD > COMMIT_HASH
zip -r submission.zip codes report results/plots results/aggregate.json COMMIT_HASH
```

---

## Next steps I can implement for you (pick one)

- Add `scripts/install_deps.sh` (Ubuntu) to install Python, LaTeX and optional NS-2 build prerequisites
- Add `scripts/install_ns2_ubuntu.sh` (dry-run) with step-by-step ns-allinone build commands
- Translate `02_Assignments/Computer_Assignments/CA1/description/دستورالعمل نصب \... p4.pdf` into English and produce `scripts/install_p4.sh` (dry-run)
- Run the full CA_phase1 pipeline here and return the LaTeX compiler log and any missing-figure diagnostics

Tell me which of the above to implement and I'll create the scripts, run quick checks, and commit with a clear message.

---

_Last updated: Dec 2025 — maintained by course author_
