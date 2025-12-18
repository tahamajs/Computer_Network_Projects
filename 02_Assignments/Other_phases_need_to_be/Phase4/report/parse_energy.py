#!/usr/bin/env python3
import sys
from pathlib import Path
import matplotlib.pyplot as plt

# Parse energy trace and plot alive nodes vs time
# Usage: python3 parse_energy.py energy_trace.tr

if len(sys.argv) < 2:
    print("Usage: parse_energy.py energy_trace.tr")
    sys.exit(1)

trace_file = Path(sys.argv[1])
if not trace_file.exists():
    print(f"File {trace_file} not found")
    sys.exit(1)

times = []
alive_counts = []

with trace_file.open() as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 2:
            continue

        try:
            time = float(parts[0])
            alive_str = parts[-1]
            if alive_str.startswith("Alive:"):
                alive_count = int(alive_str.split(":")[1])
                times.append(time)
                alive_counts.append(alive_count)
        except ValueError:
            continue

plt.figure(figsize=(8, 5))
plt.plot(times, alive_counts, marker="o", linestyle="-")
plt.xlabel("Time (s)")
plt.ylabel("Number of Alive Nodes")
plt.title("Network Lifetime: Alive Nodes vs Time")
plt.grid(True)
plt.savefig("alive_nodes_vs_time.png", dpi=150)
plt.close()

print("Generated alive_nodes_vs_time.png")
print(
    f"Network partitioned at t={times[-1] if alive_counts[-1] < len(alive_counts) else 'N/A'}s"
)
