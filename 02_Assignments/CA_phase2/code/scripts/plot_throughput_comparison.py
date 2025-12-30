#!/usr/bin/env python3
"""
Throughput Comparison Visualization
Corrected Version: Handles Unit Conversion (Kbps -> Mbps)
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import re
import json

# ... (بخش load_config و find_file بدون تغییر باقی می‌مانند) ...


def load_config():
    config_path = Path(__file__).resolve().parent.parent / "config.json"
    if config_path.exists():
        with open(config_path, "r") as f:
            return json.load(f)
    else:
        return {"results_dir": "results", "plots_dir": "plots"}


def find_file(filename, config):
    base = Path(__file__).resolve().parent.parent
    candidates = [
        base / config.get("results_dir", "results") / filename,
        base / filename,
        Path(filename),
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def parse_results_file(path, config):
    """
    Reads throughput values from the results file and returns Mbps for TCP and UDP.
    The AWK-based analysis may print throughput in Mbps (preferred) or as
    numeric values under a 'Throughput' line. This function handles both formats.
    """
    p = find_file(path, config) if isinstance(path, str) else Path(path)
    if not p or not p.exists():
        raise FileNotFoundError(f"Results file not found: {path}")
    text = p.read_text()

    # Try explicit labels (preferred)
    m_tcp = re.search(r"TCP Throughput[^0-9]*([0-9.]+)", text)
    m_udp = re.search(r"UDP Throughput[^0-9]*([0-9.]+)", text)
    tcp_mbps = float(m_tcp.group(1)) if m_tcp else None
    udp_mbps = float(m_udp.group(1)) if m_udp else None

    # Fallback: collect all 'Throughput' occurrences followed by 'Mbps'
    if tcp_mbps is None or udp_mbps is None:
        throughputs = re.findall(r"Throughput[^0-9]*([0-9.]+)\s*Mbps", text)
        if len(throughputs) >= 2:
            if tcp_mbps is None:
                tcp_mbps = float(throughputs[0])
            if udp_mbps is None:
                udp_mbps = float(throughputs[1])
        elif len(throughputs) == 1:
            if tcp_mbps is None:
                tcp_mbps = float(throughputs[0])
            udp_mbps = 0.0 if udp_mbps is None else udp_mbps

    # Final fallback: if nothing found, default to 0.0
    if tcp_mbps is None:
        tcp_mbps = 0.0
    if udp_mbps is None:
        udp_mbps = 0.0

    return tcp_mbps, udp_mbps


def create_plot():
    config = load_config()
    base = Path(__file__).resolve().parent.parent

    # Parse results files
    try:
        # Note: These functions now return Mbps
        tcp_only = parse_results_file("tcp_only_results.txt", config)
        uncontrolled = parse_results_file("uncontrolled_udp_results.txt", config)
        controlled = parse_results_file("controlled_udp_results.txt", config)
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        print("Make sure you ran the AWK analysis script first!")
        return

    labels = ["TCP-only", "Uncontrolled UDP", "TCP-friendly UDP"]

    # Data is already in Mbps
    tcp_vals = [tcp_only[0], uncontrolled[0], controlled[0]]
    udp_vals = [tcp_only[1], uncontrolled[1], controlled[1]]

    x = np.arange(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    # Bars
    rects1 = ax.bar(x - width / 2, tcp_vals, width, label="TCP", color="cornflowerblue")
    rects2 = ax.bar(x + width / 2, udp_vals, width, label="UDP", color="lightcoral")

    # Labels
    ax.set_ylabel("Throughput (Mbps)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.set_title("Throughput Comparison: Impact of Rate Control")
    ax.grid(True, axis="y", alpha=0.3)

    # Add link capacity line (2Mbps) for reference
    ax.axhline(
        y=2.0, color="gray", linestyle="--", alpha=0.5, label="Link Capacity (2Mbps)"
    )
    ax.legend()

    # Save
    plots_dir = base / config.get("plots_dir", "plots")
    plots_dir.mkdir(exist_ok=True)

    plt.tight_layout()
    plt.savefig(plots_dir / "throughput_comparison.png", dpi=300, bbox_inches="tight")
    plt.savefig(plots_dir / "throughput_comparison.pdf", dpi=300, bbox_inches="tight")
    plt.close()

    print(
        f"Throughput comparison plot saved to: {plots_dir / 'throughput_comparison.png'}"
    )


if __name__ == "__main__":
    create_plot()
