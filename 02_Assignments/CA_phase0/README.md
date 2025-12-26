# CA_phase0 — Computer Networks Project (CA0)

## Overview

This directory contains the course project deliverables for CA_phase0 (Computer Networks). The project implements the assignment described in `description/CN_Fall04_P1.pdf` and documents the design, experiments and results in `repor/`. The repository includes the original assignment, a P4 switch installation guide (Persian), LaTeX source for the report, figures, and packaged artifacts.

Purpose of this README:
- Provide a complete, self-contained explanation of the project and its contents
- List exact prerequisites and step-by-step reproduction/build instructions
- Point to the assignment and installation guides and explain how to proceed

## Authors

- Taha Majlesi
- Kiarash Khorasani

## Project summary (short)

The assignment asks to design and evaluate a network/topology and analyze behavior under specific traffic scenarios. The work in this folder includes:
- LaTeX report source and figures used to describe the design and results
- Final compiled report (PDF)
- P4 switch installation instructions used when the exercise required programmable-switch experiments

Read `description/CN_Fall04_P1.pdf` to see the assignment statement and required deliverables.

## Repository layout (what's inside)

- `description/`
  - `CN_Fall04_P1.pdf` — original assignment description (specifications, metrics to collect).
  - `دستورالعمل نصب نرم افزار سوئیچ p4.pdf` — step-by-step P4 switch installation instructions (Persian). Use this to set up BMv2/P4 targets used in experiments.
- `repor/`
  - `CN_Proj_CA0/` — LaTeX source for the report and figures (`main.tex`, images).
  - `CN_Proj_CA0.pdf` — compiled final report (read this first for methodology and results).
  - `CN_Proj_CA0.zip`, `CN_CA1_TahaMajlesi_KiarashKhorasani.zip` — packaged project files (archives).
- `README.md` — this file.

## Prerequisites (software & environment)

Minimum environment:
- Unix-like OS (Linux recommended for P4; macOS can work for LaTeX and some tools).
- LaTeX toolchain: `pdflatex` or `latexmk` for building the report.
- If running programmable-switch experiments (P4/BMv2):
  - Python 3
  - Build tools: `gcc`, `g++`, `make`, `cmake`
  - Libraries: `libboost-dev`, `libpcap-dev`, `libprotobuf-dev`, `protobuf-compiler`
  - Thrift (required by BMv2 control tools)
  - pkg-config, bison, flex, libtool, automake, autoconf
  - `p4c` compiler and BMv2 (behavioral-model) / simple_switch or v1model targets
  - (Optional) Mininet for topology emulation

Note: Exact package names depend on your distribution. The Persian PDF in `description/` provides an installation recipe; if you want an English translation or a script, I can add one.

## How to build the report (step-by-step)

1. Create a backup of the LaTeX source before editing:
   cp repor/CN_Proj_CA0/main.tex repor/CN_Proj_CA0/main.tex.bak
2. Change to the LaTeX source folder:
   cd repor/CN_Proj_CA0
3. Build the PDF:
   pdflatex main.tex && pdflatex main.tex
   or (preferred) use latexmk:
   latexmk -pdf main.tex
4. Output:
   The final PDF will be `CN_Proj_CA0.pdf` (or `main.pdf` depending on the tex configuration). Check the `repor/` root for the compiled PDF.

If building fails, inspect the `.log` file produced by LaTeX and restore from the `.bak` if needed.

## P4 / BMv2 installation (summary + pointers)

The repository includes a Persian installation guide for the P4 switch. High-level steps below — follow the PDF for exact commands and versions:

1. Install system packages required for building BMv2 and p4c (compiler toolchain, protobuf, thrift, gflags, glog, libboost, libpcap).
2. Install or build `p4c` (P4 compiler) and dependencies.
3. Build and install behavioral-model (BMv2) and its control-plane utilities (simple_switch, simple_switch_grpc if needed).
4. Install Mininet if you want to emulate topologies locally.
5. Verify by running a sample P4 program with BMv2 and a control-plane script.

If you want, I will convert the Persian guide to an English step-by-step script and add `scripts/install_p4.sh` (dry-run by default) that automates common steps for Ubuntu 20.04/22.04.

## Reproducing experiments (recommended workflow)

1. Read `description/CN_Fall04_P1.pdf` to understand the required topology, parameters to vary, and metrics to collect.
2. Open `repor/CN_Proj_CA0.pdf` to see the implementation details used by the authors (topology diagrams, parameters, traffic patterns).
3. If the experiments require a P4 switch:
   - Set up BMv2/P4 toolchain following the Persian PDF or request an English script.
   - Start the switch(s) and run any control-plane scripts (not included here).
4. If experiments used NS-2/other simulators:
   - Look for simulation scripts (none are present by default). If you want, I can add runnable simulation scripts or wrappers.
5. Collect the same metrics (throughput, packet loss, delay, fairness, etc.) and compare to the report figures.

If you want a reproducible pipeline, I can add:
- `run_all.sh` to perform environment checks, build P4 artifacts (if any), run experiments in smoke mode, and collect results
- `scripts/analyze_results.py` to parse traces and regenerate plots used in the report

## Files you will likely inspect first

- `description/CN_Fall04_P1.pdf` — assignment specification
- `description/دستورالعمل نصب نرم افزار سوئیچ p4.pdf` — P4 install instructions
- `repor/CN_Proj_CA0/main.tex` — LaTeX source (contains methodology and parameters)
- `repor/CN_Proj_CA0.pdf` — final report with figures and results

## Contribution & editing guidelines

- When editing LaTeX sources, always create a `.bak` copy before mass automated edits.
- Do not commit large generated binaries or PDFs unless necessary; prefer to commit sources and include build instructions.
- If you add experiment code, include a `--smoke` or `--limit` flag for quick validation.
- Follow the root CLAUDE.md for git workflow and commit conventions.

## Common tasks / example commands

- Build report:
  cd repor/CN_Proj_CA0 && latexmk -pdf main.tex
- Backup LaTeX:
  cp repor/CN_Proj_CA0/main.tex repor/CN_Proj_CA0/main.tex.bak
- (Ubuntu) Quick apt-get list of common dependencies (example only; adjust versions):
  sudo apt update && sudo apt install -y build-essential cmake git python3 python3-pip libpcap-dev libboost-dev protobuf-compiler libprotobuf-dev automake libtool libffi-dev pkg-config bison flex

## Next steps I can help with (tell me which you want)

- Add an English translation / automated installer for the P4 guide
- Create `run_all.sh` and smoke-run wrappers for experiments
- Add example simulation scripts (NS-2 or Mininet) to reproduce the report figures
- Extract key parameter values from the LaTeX source into a single `experiment_parameters.md`

---

This README was expanded to be self-contained and reproducible. If you want any of the "Next steps" implemented, tell me which one and I will:
- create the files,
- run local checks,
- and commit the changes with a focused commit message describing why the change was made.



















