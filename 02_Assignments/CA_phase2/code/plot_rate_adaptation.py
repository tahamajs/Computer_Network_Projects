#!/usr/bin/env python3
"""
UDP Rate Adaptation Visualization
Beautiful Python implementation of TCP-Friendly rate control visualization
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib import rcParams
import numpy as np
import os
from pathlib import Path

# Set beautiful plotting style
plt.style.use('seaborn-v0_8-whitegrid')
rcParams['font.family'] = 'sans-serif'
rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
rcParams['font.size'] = 12
rcParams['axes.labelsize'] = 14
rcParams['axes.titlesize'] = 16
rcParams['xtick.labelsize'] = 12
rcParams['ytick.labelsize'] = 12
rcParams['legend.fontsize'] = 12

def load_rate_data():
    """Load UDP rate adaptation data from log file"""
    base_dir = Path(__file__).resolve().parent
    data_file = base_dir / 'udp_rate_log.txt'

    if not os.path.exists(data_file):
        print(f"Warning: {data_file} not found. Please run the TCP-Friendly UDP scenario first.")
        return None, None, None, None

    time_data = []
    old_rate_data = []
    new_rate_data = []
    throughput_data = []
    action_data = []

    with open(data_file, 'r') as f:
        for line in f:
            if line.strip():
                parts = line.split()
                if len(parts) >= 6:
                    time_data.append(float(parts[0]))
                    old_rate_data.append(float(parts[1]))
                    new_rate_data.append(float(parts[2]))
                    throughput_data.append(float(parts[4]))
                    action_data.append(parts[5])

    return np.array(time_data), np.array(old_rate_data), np.array(new_rate_data), np.array(throughput_data), action_data

def create_rate_adaptation_plot():
    """Create beautiful UDP rate adaptation visualization"""

    # Load data
    time_data, old_rate_data, new_rate_data, throughput_data, action_data = load_rate_data()

    if time_data is None:
        return
    base_dir = Path(__file__).resolve().parent

    # Create figure with subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True,
                                   gridspec_kw={'height_ratios': [2, 1], 'hspace': 0.1})

    # Main plot: Rate adaptation
    ax1.plot(time_data, new_rate_data, 'b-', linewidth=2.5, alpha=0.8,
             label='UDP Sending Rate', marker='o', markersize=3, markevery=10)
    ax1.plot(time_data, throughput_data, 'r-', linewidth=2, alpha=0.7,
             label='UDP Received Throughput', marker='s', markersize=3, markevery=15)

    # Highlight AIMD behavior regions
    decrease_indices = [i for i, action in enumerate(action_data) if action == 'DECREASE']
    increase_indices = [i for i, action in enumerate(action_data) if action == 'INCREASE']

    if decrease_indices:
        ax1.scatter(time_data[decrease_indices], new_rate_data[decrease_indices],
                   c='red', s=60, alpha=0.8, marker='v', label='Multiplicative Decrease',
                   edgecolors='darkred', linewidth=1.5)

    if increase_indices:
        ax1.scatter(time_data[increase_indices[:20]], new_rate_data[increase_indices[:20]],
                   c='green', s=40, alpha=0.6, marker='^', label='Additive Increase',
                   edgecolors='darkgreen', linewidth=1)

    # Styling
    ax1.set_ylabel('Rate (Mbps)', fontsize=14, fontweight='bold')
    ax1.set_title('UDP Rate Adaptation in TCP-Friendly Scenario\nDemonstrating AIMD Congestion Control Behavior',
                  fontsize=16, fontweight='bold', pad=20)
    ax1.legend(loc='upper right', framealpha=0.9, fancybox=True, shadow=True)
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(bottom=0)

    # Add background rectangles for different phases
    ax1.axvspan(1, 3, alpha=0.1, color='red', label='Initial Congestion')
    ax1.axvspan(8, 15, alpha=0.1, color='green', label='Stable Operation')
    ax1.axvspan(16, 19, alpha=0.1, color='orange', label='Final Adjustments')

    # Secondary plot: Rate change magnitude
    rate_changes = np.diff(new_rate_data)
    rate_changes = np.concatenate([[0], rate_changes])  # Add zero for first point

    colors = ['red' if x < 0 else 'green' for x in rate_changes]
    ax2.bar(time_data, rate_changes, width=0.08, color=colors, alpha=0.7, edgecolor='black', linewidth=0.5)

    ax2.set_xlabel('Time (seconds)', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Rate Change\n(Mbps)', fontsize=12, fontweight='bold')
    ax2.set_title('Rate Change Magnitude Over Time', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)

    # Add annotations
    ax1.annotate('Multiplicative Decrease\n(Rate × 0.85)', xy=(1.5, 1.2), xytext=(2.5, 1.4),
                arrowprops=dict(arrowstyle='->', color='red', linewidth=2),
                fontsize=11, ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='red', alpha=0.1))

    ax1.annotate('Additive Increase\n(Rate + 1% × Rate)', xy=(10, 0.4), xytext=(12, 0.6),
                arrowprops=dict(arrowstyle='->', color='green', linewidth=2),
                fontsize=11, ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='green', alpha=0.1))

    # Add algorithm explanation box
    algorithm_text = """
    AIMD Algorithm:
    • Upon congestion: Rate = Rate × 0.85
    • When clear: Rate = Rate + (0.01 × Rate)
    • Detection: Throughput < 90% of sent rate
    """

    props = dict(boxstyle='round,pad=0.5', facecolor='lightblue', alpha=0.8)
    ax1.text(0.02, 0.98, algorithm_text, transform=ax1.transAxes, fontsize=10,
             verticalalignment='top', bbox=props, family='monospace')

    # Tight layout and save
    plots_dir = base_dir / 'plots'
    plots_dir.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(plots_dir / 'udp_rate_adaptation.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.savefig(plots_dir / 'udp_rate_adaptation.pdf', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()

    print("✅ UDP Rate Adaptation plot saved as:")
    print("   - code/plots/udp_rate_adaptation.png (high-resolution PNG)")
    print("   - code/plots/udp_rate_adaptation.pdf (vector PDF)")

if __name__ == "__main__":
    print("🎨 Generating UDP Rate Adaptation Visualization...")
    create_rate_adaptation_plot()
    print("🎉 Visualization complete!")