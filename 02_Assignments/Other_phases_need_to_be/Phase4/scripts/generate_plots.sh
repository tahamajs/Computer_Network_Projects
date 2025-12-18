#!/bin/bash
# generate_plots.sh - Generate analysis plots from logs and traces

set -e

echo "Generating Phase4 Analysis Plots"
echo "================================"

# Check if Python and matplotlib are available
if ! python3 -c "import matplotlib" &> /dev/null; then
    echo "matplotlib not available. Please install with: pip install matplotlib"
    echo "Skipping plot generation..."
    exit 0
fi

# Create figures directory
mkdir -p results/figures

# Generate convergence comparison plots
echo "Generating convergence comparison plots..."
if [ -f "results/dv_holddown.log" ] && [ -f "results/ls_flooding.log" ]; then
    python3 tools/plot_convergence.py --dv results/dv_holddown.log --ls results/ls_flooding.log
    mv convergence_comparison.png results/figures/ 2>/dev/null || true
    mv messages_comparison.png results/figures/ 2>/dev/null || true
    echo "  Convergence plots saved to results/figures/"
else
    echo "  Warning: Missing DV or LS log files for convergence plots"
fi

# Generate trace analysis plots (if traces exist)
echo "Generating trace analysis plots..."
if [ -f "results/trace_newreno.tr" ] && [ -f "results/trace_westwood.tr" ]; then
    python3 tools/plot_traces.py results/trace_newreno.tr results/trace_westwood.tr
    mv cwnd_overlay.png results/figures/ 2>/dev/null || true
    mv throughput_overlay.png results/figures/ 2>/dev/null || true
    echo "  Trace analysis plots saved to results/figures/"
elif [ -f "results/trace_newreno.tr" ]; then
    python3 tools/plot_traces.py results/trace_newreno.tr
    mv *.png results/figures/ 2>/dev/null || true
    echo "  Single trace plots saved to results/figures/"
else
    echo "  Warning: No trace files found for analysis plots"
fi

# Generate energy analysis (if energy trace exists)
echo "Checking for energy analysis..."
if [ -f "results/trace_energy.tr" ]; then
    python3 tools/parse_energy.py results/trace_energy.tr > results/energy_analysis.txt
    echo "  Energy analysis saved to results/energy_analysis.txt"
else
    echo "  Warning: No energy trace found"
fi

echo "Plot generation completed!"
echo "Figures are in results/figures/ directory:"
ls -la results/figures/ 2>/dev/null || echo "  No figures generated"

