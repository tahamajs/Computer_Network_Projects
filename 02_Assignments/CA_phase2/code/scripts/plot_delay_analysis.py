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

def parse_delay_data(path):
    p = find_file(path)
    if not p:
        return 0.0, 0.0
    txt = p.read_text()
    m1 = re.search(r'TCP Avg Delay[: ]+([0-9.]+)', txt)
    m2 = re.search(r'UDP Avg Delay[: ]+([0-9.]+)', txt)
    tcp = float(m1.group(1)) if m1 else 0.0
    udp = float(m2.group(1)) if m2 else 0.0
    return tcp, udp

def create_plot():
    base = Path(__file__).resolve().parent.parent
    t0_tcp, t0_udp = parse_delay_data('tcp_only_results.txt')
    t1_tcp, t1_udp = parse_delay_data('uncontrolled_udp_results.txt')
    t2_tcp, t2_udp = parse_delay_data('controlled_udp_results.txt')
    labels = ['TCP-only','Uncontrolled','TCP-friendly']
    tcp_vals = [t0_tcp, t1_tcp, t2_tcp]
    udp_vals = [t0_udp, t1_udp, t2_udp]
    x = np.arange(len(labels))
    width = 0.35
    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(x - width/2, tcp_vals, width, label='TCP Avg Delay (ms)')
    ax.bar(x + width/2, udp_vals, width, label='UDP Avg Delay (ms)')
    ax.set_ylabel('Average Delay (ms)')
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.legend()
    plots_dir = base / 'plots'
    plots_dir.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(plots_dir / 'delay_analysis.png', dpi=300, bbox_inches='tight')
    plt.savefig(plots_dir / 'delay_analysis.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print('Saved:', plots_dir / 'delay_analysis.png')

if __name__ == '__main__':
    create_plot()

