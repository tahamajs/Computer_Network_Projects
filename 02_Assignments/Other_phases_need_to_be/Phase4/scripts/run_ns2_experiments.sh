#!/bin/bash
# run_ns2_experiments.sh - Run NS-2 wireless experiments

set -e

echo "Running Phase4 NS-2 Wireless Experiments"
echo "========================================"

# Check if NS-2 is available
if ! command -v ns &> /dev/null; then
    echo "NS-2 not found in PATH. Please install NS-2 or add it to your PATH."
    echo "Skipping NS-2 experiments..."
    exit 0
fi

# Create results directory
mkdir -p results

# Run Hidden Terminal Experiments
echo "Running Hidden Terminal Experiments..."

echo "  RTS/CTS Enabled (threshold=0)..."
RTSTHRESH=0 ns src/wireless/ns2_scripts/wireless_hidden_terminal.tcl > results/hidden_terminal_rts_on.log 2>&1
echo "  RTS/CTS enabled log saved"

echo "  RTS/CTS Disabled (threshold=3000)..."
RTSTHRESH=3000 ns src/wireless/ns2_scripts/wireless_hidden_terminal.tcl > results/hidden_terminal_rts_off.log 2>&1
echo "  RTS/CTS disabled log saved"

# Run Energy-Aware Experiments
echo "Running Energy-Aware AODV Experiments..."
ns src/wireless/ns2_scripts/energy_aware_aodv.tcl > results/energy_aodv_simulation.log 2>&1
echo "  Energy simulation log saved"

# Run MANET Experiments
echo "Running MANET TCP Performance Experiments..."

echo "  TCP NewReno..."
ns src/wireless/ns2_scripts/wireless_mobility.tcl manet NewReno results/trace_newreno.tr > results/manet_newreno.log 2>&1
echo "  NewReno trace saved"

echo "  TCP Westwood..."
ns src/wireless/ns2_scripts/wireless_mobility.tcl manet Westwood results/trace_westwood.tr > results/manet_westwood.log 2>&1
echo "  Westwood trace saved"

echo "NS-2 experiments completed!"
echo "Trace files and logs are in results/ directory:"
ls -la results/*.tr results/*.log 2>/dev/null || true

