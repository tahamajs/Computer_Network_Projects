#!/usr/bin/env bash
set -euo pipefail

# Top-level runner for CA_phase2: runs simulations, generates plots, and attempts to build the report.
# Usage: ./run_all.sh

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
CONFIG="$BASE_DIR/config.json"

if [ ! -f "$CONFIG" ]; then
  echo "Missing config.json at $CONFIG"
  exit 1
fi

ns_path=$(python3 -c "import json,sys; print(json.load(open('$CONFIG'))['ns_path'])")
code_dir="$BASE_DIR/$(python3 -c \"import json; print(json.load(open('$CONFIG'))['code_dir'])\")"
report_dir="$BASE_DIR/$(python3 -c \"import json; print(json.load(open('$CONFIG'))['report_dir'])\")"

echo "Base: $BASE_DIR"
echo "Code dir: $code_dir"
echo "Report dir: $report_dir"
echo "NS-2 path (from config): $ns_path"

# 1) Run simulations & analysis via existing script
if [ -x "$code_dir/run_complete_analysis.sh" ]; then
  echo "Running complete analysis (simulations + plots)..."
  (cd "$code_dir" && bash run_complete_analysis.sh)
else
  echo "run_complete_analysis.sh not found or not executable in $code_dir"
fi

# 2) Try building the LaTeX report (best-effort; may require pdflatex/bibtex installed)
if command -v pdflatex >/dev/null 2>&1; then
  echo "Compiling LaTeX report..."
  (cd "$report_dir" && pdflatex -interaction=nonstopmode report.tex || true)
  if command -v bibtex >/dev/null 2>&1; then
    (cd "$report_dir" && bibtex report || true)
    (cd "$report_dir" && pdflatex -interaction=nonstopmode report.tex || true)
    (cd "$report_dir" && pdflatex -interaction=nonstopmode report.tex || true)
  else
    echo "bibtex not found; run bibtex report in $report_dir if needed."
  fi
else
  echo "pdflatex not found; skip report compilation. Install TeX Live or MacTeX and re-run to build PDF."
fi

echo "All done. Check $code_dir/logs, $code_dir/plots, $code_dir/results, and $report_dir for outputs."

