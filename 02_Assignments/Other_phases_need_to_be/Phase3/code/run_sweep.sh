#!/usr/bin/env bash
set -euo pipefail

# Run NS-2 sweep for speeds and seeds. Requires 'ns' and 'setdest' present.
# Usage: ./run_sweep.sh

SPEEDS=(0 5 10 20)
SEEDS=(1 2 3)
SIMTIME=200
OUTDIR=traces
mkdir -p $OUTDIR

for speed in "${SPEEDS[@]}"; do
  for seed in "${SEEDS[@]}"; do
    echo "Running speed=$speed seed=$seed"
    ns phase3_aodv.tcl $speed $seed $SIMTIME
    mv phase3_aodv_${speed}_${seed}.tr $OUTDIR/
    mv phase3_aodv_${speed}_${seed}.nam $OUTDIR/ || true
  done
done

# After runs, parse traces and plot results
python3 ../report/parse_traces.py $OUTDIR $SIMTIME
python3 ../report/plot_results.py results.csv ../report

echo "Sweep completed. Results in results.csv and report figures."


















