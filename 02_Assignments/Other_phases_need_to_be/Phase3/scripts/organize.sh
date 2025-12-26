#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
CODE_DIR="$ROOT_DIR/code"
REPORT_DIR="$ROOT_DIR/report"
TRACES_DIR="$CODE_DIR/traces"
PLOTS_DIR="$REPORT_DIR/plots"

mkdir -p "$TRACES_DIR" "$PLOTS_DIR" "$ROOT_DIR/scripts" "$ROOT_DIR/bin"

# Move traces to code/traces
mv -v "$REPORT_DIR"/*.tr "$TRACES_DIR" 2>/dev/null || true

# Move plots into report/plots
mv -v "$ROOT_DIR"/*.png "$PLOTS_DIR" 2>/dev/null || true
mv -v "$REPORT_DIR"/*.png "$PLOTS_DIR" 2>/dev/null || true

# Move dv_results into code
mv -v "$ROOT_DIR"/code/dv_results.json "$CODE_DIR" 2>/dev/null || true

# Ensure executable for dv
if [ -f "$CODE_DIR/distance_vector" ]; then
  chmod +x "$CODE_DIR/distance_vector"
fi

echo "Repository organized under $(pwd)"















