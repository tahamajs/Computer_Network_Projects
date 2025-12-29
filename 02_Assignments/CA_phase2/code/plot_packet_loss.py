#!/usr/bin/env python3
"""
Packet Loss Analysis Visualization
Beautiful Python implementation for packet loss comparison across scenarios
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

def parse_packet_loss(filename):
    """Extract packet loss data from results file"""
    tcp_drops = 0
    udp_drops = 0

    if not os.path.exists(filename):
        print(f"Warning: {filename} not found.")
        return tcp_drops, udp_drops

    with open(filename, 'r') as f:
        content = f.read()

        # Extract TCP drops
        tcp_match = re.search(r'TCP Packets Dropped:\s*([0-9]+)', content)
        if tcp_match:
            tcp_drops = int(tcp_match.group(1))

        # Extract UDP drops
        udp_match = re.search(r'UDP Packets Dropped:\s*([0-9]+)', content)
        if udp_match:
            udp_drops = int(udp_match.group(1))

    return tcp_drops, udp_drops

def create_packet_loss_visualization():
    """Create beautiful packet loss analysis visualization"""

    # Load packet loss data
    base_dir = Path(__file__).resolve().parent
    tcp_only_tcp_drops, tcp_only_udp_drops = parse_packet_loss(base_dir / 'tcp_only_results.txt')
    uncontrolled_tcp_drops, uncontrolled_udp_drops = parse_packet_loss(base_dir / 'uncontrolled_udp_results.txt')
    controlled_tcp_drops, controlled_udp_drops = parse_packet_loss(base_dir / 'controlled_udp_results.txt')

    # Data preparation
    scenarios = ['TCP +\nUncontrolled UDP', 'TCP +\nTCP-Friendly UDP']
    tcp_drops = [uncontrolled_tcp_drops, controlled_tcp_drops]
    udp_drops = [uncontrolled_udp_drops, controlled_udp_drops]

    # Colors
    tcp_color = '#FF6B6B'  # Red for TCP
    udp_color = '#4ECDC4'  # Teal for UDP

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 8))

    # Bar positions
    x = np.arange(len(scenarios))
    width = 0.35

    # Create bars
    tcp_bars = ax.bar(x - width/2, tcp_drops, width, label='TCP Flow',
                      color=tcp_color, alpha=0.8, edgecolor='darkred', linewidth=1.5,
                      hatch='///', capsize=5)

    udp_bars = ax.bar(x + width/2, udp_drops, width, label='UDP Flow',
                      color=udp_color, alpha=0.8, edgecolor='darkcyan', linewidth=1.5,
                      hatch='\\\\\\', capsize=5)

    # Styling
    ax.set_ylabel('Packets Dropped', fontsize=14, fontweight='bold')
    ax.set_title('Packet Loss Analysis Across Scenarios\nDemonstrating Congestion Control Effectiveness',
                 fontsize=16, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, fontsize=12, fontweight='bold')
    ax.legend(loc='upper right', framealpha=0.9, fancybox=True, shadow=True)
    ax.grid(True, alpha=0.3, axis='y')

    # Use log scale only if all values are positive
    all_values = tcp_drops + udp_drops
    if all(v > 0 for v in all_values):
        ax.set_yscale('log')  # Log scale for better visualization of large differences
        ax.set_yticks([1, 10, 100])
        ax.set_yticklabels(['1', '10', '100'])
    else:
        ax.set_ylim(bottom=0)

    # Add value labels on bars
    def add_value_labels(bars, color='black'):
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height * 1.1,
                       f'{int(height)}', ha='center', va='bottom',
                       fontsize=12, fontweight='bold', color=color)

    add_value_labels(tcp_bars, 'darkred')
    add_value_labels(udp_bars, 'darkcyan')

    # Add percentage reduction annotations
    tcp_reduction = 0.0
    udp_reduction = 0.0

    if uncontrolled_tcp_drops > 0:
        tcp_reduction = ((uncontrolled_tcp_drops - controlled_tcp_drops) / uncontrolled_tcp_drops) * 100
    if uncontrolled_udp_drops > 0:
        udp_reduction = ((uncontrolled_udp_drops - controlled_udp_drops) / uncontrolled_udp_drops) * 100

        # TCP reduction annotation
        ax.annotate(f'TCP drops\nreduced by\n{tcp_reduction:.0f}%',
                   xy=(1, controlled_tcp_drops), xytext=(1.3, controlled_tcp_drops + 10),
                   arrowprops=dict(arrowstyle='->', color='red', linewidth=2),
                   fontsize=11, fontweight='bold', color='darkred',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='lightcoral', alpha=0.8))

        # UDP reduction annotation
        ax.annotate(f'UDP drops\nreduced by\n{udp_reduction:.0f}%',
                   xy=(1, controlled_udp_drops), xytext=(0.7, controlled_udp_drops + 50),
                   arrowprops=dict(arrowstyle='->', color='teal', linewidth=2),
                   fontsize=11, fontweight='bold', color='darkcyan',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='lightcyan', alpha=0.8))

    # Add total reduction summary
    total_uncontrolled = uncontrolled_tcp_drops + uncontrolled_udp_drops
    total_controlled = controlled_tcp_drops + controlled_udp_drops
    if total_uncontrolled > 0:
        total_reduction = ((total_uncontrolled - total_controlled) / total_uncontrolled) * 100
    else:
        total_reduction = 0.0

    summary_text = f"""
    Total Packet Loss Reduction:
    • Uncontrolled: {total_uncontrolled} packets
    • TCP-Friendly: {total_controlled} packets
    • Reduction: {total_reduction:.0f}% ({total_uncontrolled - total_controlled} fewer packets)
    """

    props = dict(boxstyle='round,pad=0.5', facecolor='lightgreen', alpha=0.9)
    ax.text(0.02, 0.98, summary_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=props, family='sans-serif')

    # Add explanation box
    explanation_text = """
    Congestion Control Impact:

    Packet loss occurs when router queues overflow due to:
    • Insufficient buffer space
    • Traffic exceeding link capacity
    • Bursty arrival patterns

    TCP-Friendly UDP prevents congestion by:
    • Responsive rate adaptation
    • Cooperation with TCP flows
    • Proactive congestion avoidance
    """

    explanation_props = dict(boxstyle='round,pad=0.5', facecolor='lightyellow', alpha=0.9)
    ax.text(0.98, 0.02, explanation_text, transform=ax.transAxes, fontsize=9,
            verticalalignment='bottom', horizontalalignment='right',
            bbox=explanation_props, family='sans-serif')

    # Add y-axis labels for log scale
    ax.set_yticks([1, 10, 100])
    ax.set_yticklabels(['1', '10', '100'])

    # Add note about TCP-only scenario
    ax.text(0.5, 0.95, 'Note: TCP-only scenario has 0 packet drops (not shown)',
            transform=ax.transAxes, fontsize=10, ha='center', style='italic',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='lightgray', alpha=0.7))

    # Tight layout and save
    plots_dir = base_dir / 'plots'
    plots_dir.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(plots_dir / 'packet_loss_analysis.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.savefig(plots_dir / 'packet_loss_analysis.pdf', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()

    print("✅ Packet Loss Analysis plot saved as:")
    print("   - code/plots/packet_loss_analysis.png (high-resolution PNG)")
    print("   - code/plots/packet_loss_analysis.pdf (vector PDF)")
    print("\n📊 Packet Loss Summary:")
    print(f"   TCP Uncontrolled: {uncontrolled_tcp_drops} drops")
    print(f"   TCP TCP-Friendly: {controlled_tcp_drops} drops ({tcp_reduction:.0f}% reduction)")
    print(f"   UDP Uncontrolled: {uncontrolled_udp_drops} drops")
    print(f"   UDP TCP-Friendly: {controlled_udp_drops} drops ({udp_reduction:.0f}% reduction)")
    print(f"   Total Reduction: {total_reduction:.0f}%")

if __name__ == "__main__":
    print("🎨 Generating Packet Loss Analysis Visualization...")
    create_packet_loss_visualization()
    print("🎉 Visualization complete!")