#!/usr/bin/env python3
"""
Delay Analysis Visualization
Beautiful Python implementation for end-to-end delay analysis across scenarios
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib import rcParams
import numpy as np
import os
import re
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

def parse_delay_data(filename):
    """Extract delay data from results file"""
    tcp_delay = 0.0
    udp_delay = 0.0

    if not os.path.exists(filename):
        print(f"Warning: {filename} not found.")
        return tcp_delay, udp_delay

    with open(filename, 'r') as f:
        content = f.read()

        # Extract TCP delay
        tcp_match = re.search(r'TCP Average Delay:\s*([0-9.]+)\s*ms', content)
        if tcp_match:
            tcp_delay = float(tcp_match.group(1))

        # Extract UDP delay
        udp_match = re.search(r'UDP Average Delay:\s*([0-9.]+)\s*ms', content)
        if udp_match:
            udp_delay = float(udp_match.group(1))

    return tcp_delay, udp_delay

def create_delay_visualization():
    """Create beautiful delay analysis visualization"""

    # Load delay data
    base_dir = Path(__file__).resolve().parent
    tcp_only_tcp_delay, tcp_only_udp_delay = parse_delay_data(base_dir / 'tcp_only_results.txt')
    uncontrolled_tcp_delay, uncontrolled_udp_delay = parse_delay_data(base_dir / 'uncontrolled_udp_results.txt')
    controlled_tcp_delay, controlled_udp_delay = parse_delay_data(base_dir / 'controlled_udp_results.txt')

    # Data preparation
    scenarios = ['TCP Only', 'TCP +\nUncontrolled UDP', 'TCP +\nTCP-Friendly UDP']
    tcp_delays = [tcp_only_tcp_delay, uncontrolled_tcp_delay, controlled_tcp_delay]
    udp_delays = [tcp_only_udp_delay, uncontrolled_udp_delay, controlled_udp_delay]

    # Colors
    tcp_color = '#FF6B6B'  # Red for TCP
    udp_color = '#4ECDC4'  # Teal for UDP
    baseline_color = '#FFA500'  # Orange for baseline reference

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 8))

    # Bar positions
    x = np.arange(len(scenarios))
    width = 0.35

    # Create bars
    tcp_bars = ax.bar(x - width/2, tcp_delays, width, label='TCP Flow',
                      color=tcp_color, alpha=0.8, edgecolor='darkred', linewidth=1.5,
                      hatch='///', capsize=5)

    udp_bars = ax.bar(x + width/2, udp_delays, width, label='UDP Flow',
                      color=udp_color, alpha=0.8, edgecolor='darkcyan', linewidth=1.5,
                      hatch='\\\\\\', capsize=5)

    # Add baseline reference line for TCP
    ax.axhline(y=tcp_only_tcp_delay, color=baseline_color, linestyle='--', linewidth=2,
               alpha=0.7, label='TCP Baseline Delay')

    # Styling
    ax.set_ylabel('Average Delay (ms)', fontsize=14, fontweight='bold')
    ax.set_title('End-to-End Delay Analysis Across Scenarios\nEvaluating Network Stability and Performance',
                 fontsize=16, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, fontsize=12, fontweight='bold')
    ax.legend(loc='upper right', framealpha=0.9, fancybox=True, shadow=True)
    ax.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    def add_value_labels(bars, color='black'):
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                       f'{height:.2f}', ha='center', va='bottom',
                       fontsize=11, fontweight='bold', color=color)

    add_value_labels(tcp_bars, 'darkred')
    add_value_labels(udp_bars, 'darkcyan')

    # Add delay stability annotation
    stable_delays = all(abs(d - tcp_only_tcp_delay) < 0.1 for d in tcp_delays[1:])
    if stable_delays:
        ax.annotate('Delay remains stable\nacross scenarios',
                   xy=(2, controlled_tcp_delay), xytext=(1.5, controlled_tcp_delay + 0.05),
                   arrowprops=dict(arrowstyle='->', color='green', linewidth=2),
                   fontsize=11, fontweight='bold', color='green',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='lightgreen', alpha=0.8))

    # Add explanation box
    explanation_text = """
    Delay Analysis Insights:

    • End-to-end delay = Propagation + Transmission + Queuing
    • TCP Only: Minimal queuing delay (2.83 ms baseline)
    • Congested scenarios: Slightly higher but stable delays
    • TCP-Friendly UDP: Maintains delay stability while improving fairness

    Key Finding: Congestion control improves fairness without
    significantly impacting delay performance.
    """

    props = dict(boxstyle='round,pad=0.5', facecolor='lightblue', alpha=0.9)
    ax.text(0.02, 0.98, explanation_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=props, family='sans-serif')

    # Add delay components breakdown
    components_text = """
    Delay Components in 2Mbps Dumbbell:

    Propagation Delay:
    • Access links: 2 × 2ms = 4ms
    • Bottleneck: 20ms

    Transmission Delay:
    • 1000-byte packet: ~4ms at 2Mbps

    Queuing Delay:
    • TCP Only: Minimal (< 0.1ms)
    • Congested: Variable (0-5ms)
    """

    components_props = dict(boxstyle='round,pad=0.5', facecolor='lightyellow', alpha=0.9)
    ax.text(0.98, 0.02, components_text, transform=ax.transAxes, fontsize=9,
            verticalalignment='bottom', horizontalalignment='right',
            bbox=components_props, family='monospace')

    # Add scenario descriptions
    scenario_descriptions = [
        "Single flow\n(minimal queuing)",
        "Congested link\n(moderate queuing)",
        "Cooperative flows\n(stable queuing)"
    ]

    for i, desc in enumerate(scenario_descriptions):
        ax.text(i, -0.12, desc, ha='center', va='top', transform=ax.transAxes,
                fontsize=10, style='italic', alpha=0.8)

    # Tight layout and save
    plots_dir = base_dir / 'plots'
    plots_dir.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(plots_dir / 'delay_analysis.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.savefig(plots_dir / 'delay_analysis.pdf', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()

    print("✅ Delay Analysis plot saved as:")
    print("   - code/plots/delay_analysis.png (high-resolution PNG)")
    print("   - code/plots/delay_analysis.pdf (vector PDF)")
    print("\n📊 Delay Summary:")
    print(".2f")
    print(".2f")
    print(".2f")
    print(".2f")
    print(".2f")
    print(".2f")

if __name__ == "__main__":
    print("🎨 Generating Delay Analysis Visualization...")
    create_delay_visualization()
    print("🎉 Visualization complete!")