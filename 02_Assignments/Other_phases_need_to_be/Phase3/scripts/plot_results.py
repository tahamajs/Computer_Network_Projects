#!/usr/bin/env python3
"""
Plot results (report-level) into report/plots using matplotlib.
Reads results.csv in report/ and writes pdr_vs_speed.png and delay_vs_speed.png into report/plots.
"""
import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

REPORT_DIR = Path(__file__).resolve().parent
PLOTS_DIR = REPORT_DIR / "plots"
PLOTS_DIR.mkdir(exist_ok=True)
CSV = REPORT_DIR / "results.csv"
if not CSV.exists():
    print("results.csv not found in report/. Run parse_traces first.")
    raise SystemExit(1)

speeds = []
pdr = []
delay = []

with CSV.open() as f:
    reader = csv.DictReader(f)
    groups = {}
    for r in reader:
        s = r.get("speed")
        try:
            s = int(float(s))
        except Exception:
            continue
        groups.setdefault(s, []).append(r)

for s in sorted(groups.keys()):
    grp = groups[s]
    pdr_vals = [float(x.get("avg_pdr", 0) or 0) for x in grp]
    delay_vals = [float(x.get("avg_delay", 0) or 0) for x in grp]
    speeds.append(s)
    pdr.append(np.mean(pdr_vals) if pdr_vals else 0)
    delay.append(np.mean(delay_vals) if delay_vals else 0)

# PDR
plt.figure(figsize=(6, 4))
plt.plot(speeds, pdr, marker="o")
plt.ylim(0, 1)
plt.xlabel("Node speed (m/s)")
plt.ylabel("Packet Delivery Ratio")
plt.title("PDR vs Node Speed")
plt.grid(True)
plt.savefig(PLOTS_DIR / "pdr_vs_speed.png", dpi=150)
plt.close()

# Delay
plt.figure(figsize=(6, 4))
plt.plot(speeds, delay, marker="o", color="orange")
plt.xlabel("Node speed (m/s)")
plt.ylabel("Average end-to-end delay (ms)")
plt.title("Delay vs Node Speed")
plt.grid(True)
plt.savefig(PLOTS_DIR / "delay_vs_speed.png", dpi=150)
plt.close()

print("Saved plots to", PLOTS_DIR)

