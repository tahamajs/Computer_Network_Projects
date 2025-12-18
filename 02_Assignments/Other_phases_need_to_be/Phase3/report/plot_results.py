#!/usr/bin/env python3
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import sys

csv_in = Path("results.csv")
out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")

if not csv_in.exists():
    print("results.csv not found in current directory")
    sys.exit(1)

df = pd.read_csv(csv_in)
# Convert speed to numeric where possible
try:
    df["speed"] = pd.to_numeric(df["speed"])
except Exception:
    pass

# Group by speed and average across seeds
if "speed" in df.columns:
    agg = (
        df.groupby("speed").agg({"avg_pdr": "mean", "avg_delay": "mean"}).reset_index()
    )
else:
    agg = df

out_dir = Path(out_dir)
out_dir.mkdir(parents=True, exist_ok=True)

plt.figure()
plt.plot(agg["speed"], agg["avg_pdr"], marker="o")
plt.ylim(0, 1)
plt.xlabel("Node speed (m/s)")
plt.ylabel("Packet Delivery Ratio")
plt.title("PDR vs Node Speed (from NS-2)")
plt.grid(True)
plt.savefig(out_dir / "pdr_vs_speed.png", dpi=150)
plt.close()

plt.figure()
plt.plot(agg["speed"], agg["avg_delay"], marker="o", color="orange")
plt.xlabel("Node speed (m/s)")
plt.ylabel("Average end-to-end delay (ms)")
plt.title("Delay vs Node Speed (from NS-2)")
plt.grid(True)
plt.savefig(out_dir / "delay_vs_speed.png", dpi=150)
plt.close()

print("Saved plots to", out_dir)


