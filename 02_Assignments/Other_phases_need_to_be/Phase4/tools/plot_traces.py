#!/usr/bin/env python3
"""
plot_traces.py

Usage:
  python3 plot_traces.py trace_newreno.tr trace_westwood.tr

Produces:
  - cwnd_overlay.png
  - throughput_overlay.png

Notes:
  - This is a forgiving parser for NS-2 trace formats. It extracts cwnd samples by
    searching for 'cwnd' tokens in the trace. For throughput it aggregates bytes
    received at the application (AGT receive) per time bin (default 0.5s).
  - If packet size cannot be parsed from the trace, the script falls back to a
    default packet size of 512 bytes (configurable).
"""
import re
import sys
from collections import defaultdict
import matplotlib.pyplot as plt


def parse_cwnd(trace_path):
    # returns list of (time, cwnd)
    cwnd_samples = []
    pat = re.compile(r"(?P<time>\d+\.\d+).*?(?:cwnd_|cwnd)[^0-9\-]*([0-9]+)")
    with open(trace_path, "r", errors="ignore") as f:
        for line in f:
            m = pat.search(line)
            if m:
                t = float(m.group("time"))
                cw = int(m.group(2))
                cwnd_samples.append((t, cw))
    return cwnd_samples


def parse_throughput(trace_path, bin_size=0.5, fallback_pkt_size=512):
    # aggregate bytes received by AGT (application) per bin
    # look for lines with 'r' at start and 'AGT' token, then try to extract packet size
    th = defaultdict(int)
    time_min = None
    size_pat = re.compile(r"\s(\d+)\s*$")  # heuristic: last integer often packet size
    with open(trace_path, "r", errors="ignore") as f:
        for line in f:
            if not line:
                continue
            line = line.strip()
            # common ns2 trace lines start with event char e.g. "r 1.234 ..."
            parts = line.split()
            if len(parts) < 3:
                continue
            event = parts[0]
            if event != "r":
                continue
            try:
                t = float(parts[1])
            except:
                continue
            if "AGT" not in line:
                continue
            # attempt to find packet size: many traces include size as an int near end
            size = None
            m = size_pat.search(line)
            if m:
                size = int(m.group(1))
                # sanity check
                if size <= 0 or size > 65535:
                    size = None
            if size is None:
                size = fallback_pkt_size
            if time_min is None:
                time_min = 0.0
            bin_idx = int((t - (time_min or 0.0)) / bin_size)
            th[bin_idx] += size
    # convert to time series (time midpoints -> throughput in kb/s)
    times = []
    tput_kbps = []
    if not th:
        return times, tput_kbps
    max_bin = max(th.keys())
    for b in range(max_bin + 1):
        times.append((b + 0.5) * bin_size)
        # bytes -> kilobits
        kbps = (th.get(b, 0) * 8.0) / (1000.0 * bin_size)
        tput_kbps.append(kbps)
    return times, tput_kbps


def plot_cwnd(traces, labels, out="cwnd_overlay.png"):
    plt.figure(figsize=(8, 4))
    for tr, lab in zip(traces, labels):
        samples = parse_cwnd(tr)
        if not samples:
            print(f"warning: no cwnd samples found in {tr}")
            continue
        times, cwnds = zip(*samples)
        plt.plot(times, cwnds, label=lab)
    plt.xlabel("Time (s)")
    plt.ylabel("cwnd (segments)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(out)
    print("wrote", out)


def plot_throughput(traces, labels, out="throughput_overlay.png"):
    plt.figure(figsize=(8, 4))
    for tr, lab in zip(traces, labels):
        times, tput = parse_throughput(tr)
        if not times:
            print(f"warning: no throughput samples found in {tr}")
            continue
        plt.plot(times, tput, label=lab)
    plt.xlabel("Time (s)")
    plt.ylabel("Throughput (kbps)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(out)
    print("wrote", out)


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 plot_traces.py <trace1> [<trace2> ...]")
        sys.exit(1)
    traces = sys.argv[1:]
    labels = [t.split("/")[-1] for t in traces]
    plot_cwnd(traces, labels)
    plot_throughput(traces, labels)


if __name__ == "__main__":
    main()
