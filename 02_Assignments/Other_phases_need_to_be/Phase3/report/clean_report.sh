#!/usr/bin/env bash
set -euo pipefail
REPOROOT=$(cd "$(dirname "$0")" && pwd)
PLOTS="$REPOROOT/plots"
mkdir -p "$PLOTS"

# Move pdr/delay plots into plots/
if [ -f "$REPOROOT/pdr_vs_speed.png" ]; then
  mv -v "$REPOROOT/pdr_vs_speed.png" "$PLOTS/" || true
fi
if [ -f "$REPOROOT/delay_vs_speed.png" ]; then
  mv -v "$REPOROOT/delay_vs_speed.png" "$PLOTS/" || true
fi

# Ensure results.csv exists
if [ ! -f "$REPOROOT/results.csv" ]; then
  echo "Warning: results.csv not found in $REPOROOT"
fi

# Remove editor backup files
rm -f "$REPOROOT"/*~ "$REPOROOT"/*.bak_auto 2>/dev/null || true

echo "Report folder cleaned and organized. Plots -> $PLOTS"
















