#!/usr/bin/env python3
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import re

def find_file(filename):
    base = Path(__file__).resolve().parent.parent
    candidates = [base / 'logs' / filename, base / filename, Path(filename)]
    for p in candidates:
        if p.exists():
            return p
    return None

def parse_packet_loss(path):
    p = find_file(path)
    if not p:
        return 0,0
    txt = p.read_text()
    # simple parsing for lines like "TCP Drops: X" etc.
    m1 = re.search(r'TCP Drops[: ]+([0-9]+)', txt)
    m2 = re.search(r'UDP Drops[: ]+([0-9]+)', txt)
    tcp = int(m1.group(1)) if m1 else 0
    udp = int(m2.group(1)) if m2 else 0
    return tcp, udp

def create_plot():
    base = Path(__file__).resolve().parent.parent
    tcp0, udp0 = parse_packet_loss('tcp_only_results.txt')
    tcp1, udp1 = parse_packet_loss('uncontrolled_udp_results.txt')
    tcp2, udp2 = parse_packet_loss('controlled_udp_results.txt')
    labels = ['TCP-only','Uncontrolled','TCP-friendly']
    tcp_vals = [tcp0, tcp1, tcp2]
    udp_vals = [udp0, udp1, udp2]
    x = np.arange(len(labels))
    width = 0.35
    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(x - width/2, tcp_vals, width, label='TCP Drops')
    ax.bar(x + width/2, udp_vals, width, label='UDP Drops')
    ax.set_yscale('symlog')  # handle zero and large numbers
    ax.set_ylabel('Packet Drops (log scale)')
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.legend()
    plots_dir = base / 'plots'
    plots_dir.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(plots_dir / 'packet_loss_analysis.png', dpi=300, bbox_inches='tight')
    plt.savefig(plots_dir / 'packet_loss_analysis.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print('Saved:', plots_dir / 'packet_loss_analysis.png')

if __name__ == '__main__':
    create_plot()

