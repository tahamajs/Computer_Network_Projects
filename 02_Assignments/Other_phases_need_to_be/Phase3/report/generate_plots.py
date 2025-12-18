import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

out = Path(__file__).resolve().parent

# Placeholder data for PDR vs speed
speeds = np.array([0, 5, 10, 20])
pdr = np.array([0.98, 0.92, 0.78, 0.55])

plt.figure(figsize=(6, 4))
plt.plot(speeds, pdr, marker="o")
plt.ylim(0, 1)
plt.xlabel("Node speed (m/s)")
plt.ylabel("Packet Delivery Ratio")
plt.title("PDR vs Node Speed (Placeholder)")
plt.grid(True)
plt.savefig(out / "pdr_vs_speed.png", dpi=150)
plt.close()

# Placeholder data for Delay vs speed
delay = np.array([50, 80, 140, 260])
plt.figure(figsize=(6, 4))
plt.plot(speeds, delay, marker="o", color="orange")
plt.xlabel("Node speed (m/s)")
plt.ylabel("Average end-to-end delay (ms)")
plt.title("Delay vs Node Speed (Placeholder)")
plt.grid(True)
plt.savefig(out / "delay_vs_speed.png", dpi=150)
plt.close()

print(
    "Generated placeholder plots:", out / "pdr_vs_speed.png", out / "delay_vs_speed.png"
)

