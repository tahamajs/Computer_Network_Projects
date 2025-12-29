#!/usr/bin/env python3
\"\"\"UDP Rate Adaptation Visualization

This script reads the `udp_rate_log.txt` file produced by the TCL simulation and
visualizes the UDP sending rate, received throughput, and rate-change events.
It writes high-resolution PNG and PDF files to the project's `code/plots/` folder.

The script is intentionally defensive about file locations: it looks under
the project `logs/` folder and a few fallback locations to find the expected log.
\"\"\"
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib import rcParams
import numpy as np
import os

plt.style.use('seaborn-v0_8-whitegrid')
rcParams['font.family'] = 'sans-serif'
rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
rcParams['font.size'] = 12

def find_file(filename):
    # Search for a filename under common candidate directories:
    # 1) project_root/logs/, 2) project_root/, 3) literal path given by caller
    base = Path(__file__).resolve().parent.parent
    candidates = [base / 'logs' / filename, base / filename, Path(filename)]
    for p in candidates:
        if p.exists():
            return p
    return None

def load_rate_data():
    data_file = find_file('udp_rate_log.txt')
    if data_file is None:
        print(f"Warning: udp_rate_log.txt not found (checked ../logs/ and ../).")
        return None, None, None, None, None
    time_data = []; old_rate = []; new_rate = []; throughput = []; actions = []
    with open(data_file, 'r') as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 6:
                time_data.append(float(parts[0]))
                old_rate.append(float(parts[1]))
                new_rate.append(float(parts[2]))
                throughput.append(float(parts[4]))
                actions.append(parts[5])
    return np.array(time_data), np.array(old_rate), np.array(new_rate), np.array(throughput), actions

def create_rate_adaptation_plot():
    time_data, old_rate, new_rate, throughput, actions = load_rate_data()
    if time_data is None:
        return
    # Convert to Mbps for plotting (logically easier for readers)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14,10), sharex=True,
                                   gridspec_kw={'height_ratios':[2,1], 'hspace':0.1})
    ax1.plot(time_data, new_rate/1e6, 'b-', linewidth=2.5, label='UDP Sending Rate')
    ax1.plot(time_data, throughput/1e6, 'r-', linewidth=2, label='UDP Received Throughput')
    decrease_idx = [i for i,a in enumerate(actions) if a=='DECREASE']
    inc_idx = [i for i,a in enumerate(actions) if a=='INCREASE']
    if decrease_idx:
        ax1.scatter(time_data[decrease_idx], (new_rate/1e6)[decrease_idx], c='red', marker='v', s=60, label='Multiplicative Decrease')
    if inc_idx:
        ax1.scatter(time_data[inc_idx], (new_rate/1e6)[inc_idx], c='green', marker='^', s=40, label='Additive Increase')
    ax1.set_ylabel('Rate (Mbps)')
    ax1.legend(loc='upper right')
    rate_changes = np.diff(new_rate/1e6); rate_changes = np.concatenate([[0], rate_changes])
    colors = ['red' if x<0 else 'green' for x in rate_changes]
    ax2.bar(time_data, rate_changes, width=0.08, color=colors, edgecolor='black')
    ax2.set_xlabel('Time (s)'); ax2.set_ylabel('Rate Change (Mbps)')
    plots_dir = Path(__file__).resolve().parent.parent / 'plots'
    plots_dir.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(plots_dir / 'udp_rate_adaptation.png', dpi=300, bbox_inches='tight')
    plt.savefig(plots_dir / 'udp_rate_adaptation.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved:", plots_dir / 'udp_rate_adaptation.png')

if __name__ == '__main__':
    create_rate_adaptation_plot()

