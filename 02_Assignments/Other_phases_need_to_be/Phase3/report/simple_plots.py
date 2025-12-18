#!/usr/bin/env python3
"""
Simple fallback plotting using only matplotlib and numpy.
Generates pdr_vs_speed.png and delay_vs_speed.png from results.csv
"""
import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

path = Path("results.csv")
if not path.exists():
    raise SystemExit("results.csv not found")

speeds = []
pdr = []
delay = []

with path.open() as f:
    reader = csv.DictReader(f)
    rows = list(reader)

# aggregate by speed
groups = {}
for r in rows:
    try:
        s = int(float(r["speed"]))
    except:
        continue
    groups.setdefault(s, []).append(r)

for s in sorted(groups.keys()):
    grp = groups[s]
    pdr_vals = [float(x["avg_pdr"]) for x in grp]
    delay_vals = [float(x["avg_delay"]) for x in grp]
    speeds.append(s)
    pdr.append(np.mean(pdr_vals) if pdr_vals else 0)
    delay.append(np.mean(delay_vals) if delay_vals else 0)

# PDR plot
plt.figure(figsize=(6, 4))
plt.plot(speeds, pdr, marker="o")
plt.ylim(0, 1)
plt.xlabel("Node speed (m/s)")
plt.ylabel("Packet Delivery Ratio")
plt.title("PDR vs Node Speed")
plt.grid(True)
plt.savefig("pdr_vs_speed.png", dpi=150)
plt.close()

# Delay plot
plt.figure(figsize=(6, 4))
plt.plot(speeds, delay, marker="o", color="orange")
plt.xlabel("Node speed (m/s)")
plt.ylabel("Average end-to-end delay (ms)")
plt.title("Delay vs Node Speed")
plt.grid(True)
plt.savefig("delay_vs_speed.png", dpi=150)
plt.close()

print("Saved pdr_vs_speed.png and delay_vs_speed.png")

