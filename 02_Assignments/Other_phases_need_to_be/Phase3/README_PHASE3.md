Phase3 — Project structure and commands

Overview
This folder contains code, report and helper scripts for Phase 3 experiments (AODV & DV).

Layout

- code/ C++ DV simulator, sample topology, traces/ (generated)
- report/ Python analysis scripts, LaTeX report, results
- scripts/ helper scripts (organize.sh)
- Makefile entry points for running pipeline
- requirements.txt Python packages for full analysis (optional)

Quick commands (from Phase3/):

- make all # run full pipeline (will fallback if heavy deps missing)
- make traces # generate synthetic traces
- make parse # parse traces to results.csv
- make plots # generate plots (tries advanced, falls back)
- make ml # run ML analysis (tries full, falls back)
- make dv # build & run DV simulator
- make clean # remove generated artifacts
- bash scripts/organize.sh # organize files into directories

Notes

- For full ML analysis, create a venv and install requirements.txt
- To produce PDF from LaTeX, install a TeX distribution (pdflatex)

Contact
If you want me to commit and push these organized changes to git, say 'commit and push' and provide the commit message.
















