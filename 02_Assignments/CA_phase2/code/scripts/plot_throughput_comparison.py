#!/usr/bin/env python3
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import re
import os

def find_file(filename):
    base = Path(__file__).resolve().parent.parent
    candidates = [base / 'logs' / filename, base / filename, Path(filename)]
    for p in candidates:
        if p.exists():
            return p
    return None

def parse_results_file(path):
    p = find_file(path) if isinstance(path, str) else Path(path)
    if not p or not p.exists():
        raise FileNotFoundError(p)
    text = p.read_text()
    # naive parsing: find Throughput lines
    m = re.search(r'TCP Throughput[^0-9]*([0-9.]+)', text)
    tcp = float(m.group(1)) if m else 0.0
    m = re.search(r'UDP Throughput[^0-9]*([0-9.]+)', text)
    udp = float(m.group(1)) if m else 0.0
    return tcp, udp

def create_plot():
    base = Path(__file__).resolve().parent.parent
    # possible filenames
    try:
        tcp_only = parse_results_file('tcp_only_results.txt')
        uncontrolled = parse_results_file('uncontrolled_udp_results.txt')
        controlled = parse_results_file('controlled_udp_results.txt')
    except FileNotFoundError:
        # fallback to throughput_data.txt
        td = find_file('throughput_data.txt')
        if not td:
            print("No results found.")
            return
        # simple heuristic
        lines = td.read_text().splitlines()
        values = [float(re.findall(r'[\d.]+', l)[0]) for l in lines if l.strip()]
        tcp_only = (values[0], 0.0)
        uncontrolled = (values[1], values[2])
        controlled = (values[3], values[4])

    labels = ['TCP-only', 'Uncontrolled UDP', 'TCP-friendly UDP']
    tcp_vals = [tcp_only[0], uncontrolled[0], controlled[0]]
    udp_vals = [tcp_only[1], uncontrolled[1], controlled[1]]
    x = np.arange(len(labels))
    width = 0.35
    fig, ax = plt.subplots(figsize=(10,6))
    ax.bar(x - width/2, tcp_vals, width, label='TCP')
    ax.bar(x + width/2, udp_vals, width, label='UDP')
    ax.set_ylabel('Throughput (Mbps)')
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.legend()
    plots_dir = base / 'plots'
    plots_dir.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(plots_dir / 'throughput_comparison.png', dpi=300, bbox_inches='tight')
    plt.savefig(plots_dir / 'throughput_comparison.pdf', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved:", plots_dir / 'throughput_comparison.png')

if __name__ == '__main__':
    create_plot()

