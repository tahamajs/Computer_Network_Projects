# 📊 CA_phase1 — TCP Congestion Control Comparison

[![NS-2](https://img.shields.io/badge/NS--2-2.36-orange)](https://www.isi.edu/nsnam/ns/) [![Python](https://img.shields.io/badge/Python-3.8+-blue)](https://www.python.org/) [![LaTeX](https://img.shields.io/badge/LaTeX-Typesetting-red)](https://www.latex-project.org/)

> **🎯 Goal**: Compare TCP Tahoe, Reno, and Vegas variants on a dumbbell topology using NS-2, analyze throughput, RTT, and packet loss, and generate a comprehensive LaTeX report with plots and tables.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Technologies Used](#technologies-used)
- [Prerequisites](#prerequisites)
- [Installation/Setup](#installationsetup)
- [Usage/Run Instructions](#usagerun-instructions)
- [Repository Layout](#repository-layout)
- [Results/Outputs](#resultsoutputs)
- [Diagrams](#diagrams)
- [Authors](#authors)
- [Troubleshooting](#troubleshooting)

---

## Overview

This directory contains a reproducible NS-2 study comparing TCP Tahoe, Reno, and Vegas on a dumbbell topology. The repository includes OTcl topology scripts, Python tooling to orchestrate runs, parse traces, and plot results, LaTeX report sources, and convenience scripts to build the report and run a smoke pipeline.

The study sets up a 2-flow dumbbell topology with a 100 Kb/s bottleneck and 100 Mb/s access links, runs 10 independent 1000s simulations per TCP variant, parses NS-2 traces to compute per-flow throughput, RTT, and packet-loss, aggregates results, and generates plots + a LaTeX report.

## Technologies Used

- **NS-2**: Network simulator for running TCP simulations.
- **Python 3**: For experiment orchestration, trace analysis, and plotting (matplotlib, numpy).
- **LaTeX**: For generating the final report with embedded plots and tables.

## Prerequisites

- NS-2 (tested with ns-2.35 or ns-2.36) available as `ns` or provide `--ns-path`.
- Python 3.8+ with matplotlib and numpy.
- Unix-like shell (Linux recommended).
- LaTeX toolchain (`pdflatex` or `latexmk`).

## Installation/Setup

### NS-2 Installation

Use ns-allinone-2.35 or ns-2.36. Build requires gcc/g++, make, tcl/tk dev packages, perl, zlib, libx11-dev.

Ubuntu example:

```bash
sudo apt update
sudo apt install -y gcc g++ make tcl-dev tk-dev perl zlib1g-dev libx11-dev
# Download and extract ns-allinone-2.36.rc2.tar.gz
cd ns-allinone-2.36.rc2
./install
# Add to PATH: export PATH=$PATH:/path/to/ns-allinone-2.36.rc2/bin
```

### Python Dependencies

```bash
pip3 install matplotlib numpy
```

### LaTeX

```bash
sudo apt install texlive-latex-recommended texlive-fonts-recommended latexmk
```

## Usage/Run Instructions

### Quick Reproduction (Smoke)

From repository root:

1. Install prerequisites.
2. Run convenience wrapper:

   ```bash
   ./run_all.sh
   ```

   This runs smoke pipeline and builds the report.

### Full Experiment Pipeline

From `codes/`:

```bash
python3 run_experiments.py --runs 10 --simtime 1000
```

Flags:

- `--ns-path PATH`: Custom ns-2 binary.
- `--runs N`: Number of runs per protocol (default 10).
- `--simtime SECONDS`: Simulation length (default 1000).
- `--out PATH`: Output directory.
- `--skip-sim`: Skip simulation, re-parse traces.

### Build Report

From `report/`:

```bash
latexmk -pdf report.tex
```

## Repository Layout

| Folder/File | Description |
| ----------- | ----------- |
| `codes/` | Simulation scripts, analysis tools |
| `report/` | LaTeX sources and compiled PDF |
| `results/` | Generated plots, metrics, tables |
| `run_all.sh` | Convenience wrapper |
| `description/` | Assignment briefs |

Detailed:

- `codes/tcp_dumbbell.tcl`: NS-2 topology script.
- `codes/run_experiments.py`: Orchestrator.
- `codes/analyze_trace.py`: Trace parser.
- `report/report.tex`: Main LaTeX report.
- `results/plots/`: Generated PNG plots.
- `results/summary_table.tex`: LaTeX table.

## Results/Outputs

- **Plots**: Throughput, RTT, loss rate plots in `results/plots/`.
- **Tables**: Aggregated metrics in `results/summary_table.tex`.
- **Report PDF**: `report/report.pdf` with methodology and results.
- **Metrics JSON**: Per-run and aggregated in `results/`.

## Diagrams

**Topology Diagram**:

```mermaid
graph LR
    N0[TCP Src] --> R1[Router1]
    N1[UDP Src] --> R1
    R1 --> R2[Router2]  // Bottleneck
    R2 --> N3[TCP Sink]
    R2 --> N4[UDP Sink]
```

Dumbbell topology with bottleneck link, two TCP flows, and optional UDP cross-traffic.

## Authors

- Taha Majlesi

## Troubleshooting

- **ns not found**: Provide `--ns-path` or add ns to PATH.
- **Missing matplotlib**: `pip3 install matplotlib numpy`.
- **Plots missing**: Ensure `results/plots/` exist; re-run analysis.
- **LaTeX fails**: Check `.log` in `report/` for missing images.

---

This README provides a complete guide to the CA_phase1 project. For further assistance, refer to the main repository README.
