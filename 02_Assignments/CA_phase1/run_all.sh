#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

OUT_DIR="results_smoke"
RUNS="${RUNS:-10}"
SIMTIME="${SIMTIME:-1000}"
BIN_SIZE="${BIN_SIZE:-1.0}"
QUEUE_SAMPLE="${QUEUE_SAMPLE:-0.1}"
NS_PATH="${NS_PATH:-ns}"

echo "Running simulations and analysis..."
python3 codes/run_experiments.py --out "$OUT_DIR" ${SKIP_SIM:+--skip-sim} --is-smoke --skip-sim
echo "Building LaTeX report..."
pushd report >/dev/null
pdflatex -interaction=nonstopmode report.tex >/dev/null || true
pdflatex -interaction=nonstopmode report.tex >/dev/null || true
popd >/dev/null

echo "Done. Results under '$OUT_DIR' and PDF at report/report.pdf"


































