#!/usr/bin/env python3
"""
UDP Rate Adaptation Visualization
Corrected Version: Matches Tcl output units (Mbps) and event strings.
"""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib import rcParams
import numpy as np
import os

# Set style (using a standard style available in most matplotlib versions)
try:
    plt.style.use("seaborn-v0_8-whitegrid")
except:
    plt.style.use("ggplot")  # Fallback if seaborn style is missing

rcParams["font.family"] = "sans-serif"
rcParams["font.size"] = 12


def find_file(filename):
    base = Path(__file__).resolve().parent.parent
    candidates = [base / "logs" / filename, base / filename, Path(filename)]
    for p in candidates:
        if p.exists():
            return p
    return None


def load_rate_data():
    data_file = find_file("udp_rate_log.txt")
    if data_file is None:
        print(f"Warning: udp_rate_log.txt not found.")
        return None, None, None, None, None

    time_data = []
    old_rate = []
    new_rate = []
    throughput = []
    actions = []

    with open(data_file, "r") as f:
        for line in f:
            parts = line.split()
            # Ensure line has enough parts (Time Old New Thr Action)
            if len(parts) >= 5:
                time_data.append(float(parts[0]))
                old_rate.append(float(parts[1]))
                new_rate.append(float(parts[2]))
                # Based on Tcl: puts "$now [expr $old_rate/1M] [expr $current_rate/1M] [expr $throughput/1M] $action"
                # So parts[0]=Time, parts[1]=OldRate, parts[2]=NewRate, parts[3]=Throughput, parts[4]=Action
                throughput.append(float(parts[3]))
                actions.append(parts[4])  # The action string

    return (
        np.array(time_data),
        np.array(old_rate),
        np.array(new_rate),
        np.array(throughput),
        actions,
    )


def create_rate_adaptation_plot():
    time_data, old_rate, new_rate, throughput, actions = load_rate_data()

    if time_data is None or len(time_data) == 0:
        print("No data found to plot.")
        return

    # Create Plot
    fig, (ax1, ax2) = plt.subplots(
        2,
        1,
        figsize=(14, 10),
        sharex=True,
        gridspec_kw={"height_ratios": [2, 1], "hspace": 0.1},
    )

    # --- TOP PLOT: Rates ---
    # Note: No division by 1e6 here, assuming Tcl logs are already in Mbps
    ax1.plot(time_data, new_rate, "b-", linewidth=2.5, label="UDP Sending Rate (Mbps)")
    ax1.plot(
        time_data,
        throughput,
        "r--",
        linewidth=1.5,
        alpha=0.7,
        label="Measured Throughput (Mbps)",
    )

    # Add Markers for AIMD events
    # Use 'in' operator to catch 'DECREASE_LOSS' or 'DECREASE'
    decrease_idx = [i for i, a in enumerate(actions) if "DECREASE" in a]
    inc_idx = [i for i, a in enumerate(actions) if "INCREASE" in a]

    if decrease_idx:
        ax1.scatter(
            time_data[decrease_idx],
            new_rate[decrease_idx],
            c="red",
            marker="v",
            s=80,
            zorder=5,
            label="Multiplicative Decrease",
        )

    # Optional: Don't plot every single increase marker (too cluttered), maybe just line is enough
    # or plot them small
    # if inc_idx:
    #    ax1.scatter(time_data[inc_idx], new_rate[inc_idx], c='green', marker='^', s=10)

    ax1.set_ylabel("Rate (Mbps)")
    ax1.legend(loc="upper right")
    ax1.set_title("TCP-Friendly Rate Adaptation (AIMD Behavior)")
    ax1.grid(True, linestyle="--", alpha=0.7)

    # --- BOTTOM PLOT: Rate Changes (Delta) ---
    # Calculate difference between consecutive rates
    rate_changes = np.diff(new_rate)
    # Insert 0 at start to match array length
    rate_changes = np.concatenate([[0], rate_changes])

    colors = ["red" if x < 0 else "green" for x in rate_changes]

    ax2.bar(
        time_data, rate_changes, width=0.1, color=colors, edgecolor="none", alpha=0.7
    )
    ax2.set_xlabel("Time (s)")
    ax2.set_ylabel("Rate Change (Mbps)")
    ax2.axhline(y=0, color="black", linewidth=0.5)
    ax2.grid(True, linestyle=":", alpha=0.5)

    # Save
    base = Path(__file__).resolve().parent.parent
    plots_dir = base / "plots"
    plots_dir.mkdir(exist_ok=True)

    plt.tight_layout()
    plt.savefig(plots_dir / "udp_rate_adaptation.png", dpi=300, bbox_inches="tight")
    plt.savefig(plots_dir / "udp_rate_adaptation.pdf", dpi=300, bbox_inches="tight")
    plt.close()

    print("Saved:", plots_dir / "udp_rate_adaptation.png")


if __name__ == "__main__":
    create_rate_adaptation_plot()
