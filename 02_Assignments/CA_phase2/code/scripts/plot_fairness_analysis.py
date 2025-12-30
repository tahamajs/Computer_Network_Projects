#!/usr/bin/env python3
"""plot_fairness_analysis.py

Generate a bar chart of Jain's Fairness Index for the three scenarios.
If the explicit JFI value is not present in a results file, the script
attempts to compute it from reported TCP/UDP throughputs as a fallback.
"""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import re


def find_file(filename):
    base = Path(__file__).resolve().parent.parent
    candidates = [base / "logs" / filename, base / filename, Path(filename)]
    for p in candidates:
        if p.exists():
            return p
    return None


def parse_fairness_index(path):
    p = find_file(path)
    if not p:
        return None
    text = p.read_text()
    # Try to find an explicit JFI line in the results file
    m = re.search(r"Jain's Index[: ]+([0-9.]+)", text)
    if m:
        return float(m.group(1))
    # Fallback: compute JFI from shown throughputs, if available
    m1 = re.search(r"TCP Throughput[: ]+([0-9.]+)", text)
    m2 = re.search(r"UDP Throughput[: ]+([0-9.]+)", text)
    if m1 and m2:
        t = float(m1.group(1))
        u = float(m2.group(1))
        num = (t + u) ** 2
        den = 2 * (t * t + u * u) if (t * t + u * u) > 0 else 1
        return num / den
    return None


def create_plot():
    base = Path(__file__).resolve().parent.parent
    t0 = parse_fairness_index("tcp_only_results.txt") or 1.0
    t1 = parse_fairness_index("uncontrolled_udp_results.txt") or 0.0
    t2 = parse_fairness_index("controlled_udp_results.txt") or 0.0
    labels = ["TCP-only", "Uncontrolled", "TCP-friendly"]
    vals = [t0, t1, t2]
    colors = ["green" if v >= 0.9 else "yellow" if v >= 0.7 else "red" for v in vals]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(labels, vals, color=colors)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Jain's Fairness Index")
    plots_dir = base / "plots"
    plots_dir.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(plots_dir / "fairness_analysis.png", dpi=300, bbox_inches="tight")
    plt.savefig(plots_dir / "fairness_analysis.pdf", dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved:", plots_dir / "fairness_analysis.png")


if __name__ == "__main__":
    create_plot()
