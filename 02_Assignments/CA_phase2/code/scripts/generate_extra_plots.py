#!/usr/bin/env python3
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.dirname(SCRIPTS_DIR)
PLOTS_DIR = os.path.join(CODE_DIR, "plots")
os.makedirs(PLOTS_DIR, exist_ok=True)


def read_two_col(path):
    times, vals = [], []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) < 2:
                continue
            try:
                t = float(parts[0])
                v = float(parts[1])
            except:
                continue
            times.append(t)
            vals.append(v)
    return np.array(times), np.array(vals)


def plot_tcp_cwnd():
    path = os.path.join(CODE_DIR, "tcp_cwnd_log.txt")
    t, cwnd = read_two_col(path)
    plt.figure(figsize=(10, 4))
    plt.plot(t, cwnd, color="tab:blue")
    plt.xlabel("Time (s)")
    plt.ylabel("CWND")
    plt.title("TCP Congestion Window (time-series)")
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_DIR, "tcp_cwnd_timeseries.png"), dpi=200)
    plt.close()


def plot_udp_rate_timeseries():
    path = os.path.join(CODE_DIR, "udp_rate_log.txt")
    times, new_rates, throughputs = [], [], []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 4:
                times.append(float(parts[0]))
                # new rate logged in Mbps
                try:
                    new_rates.append(float(parts[2]))
                except:
                    new_rates.append(np.nan)
                try:
                    throughputs.append(float(parts[3]))
                except:
                    throughputs.append(np.nan)
    times = np.array(times)
    new_rates = np.array(new_rates)
    throughputs = np.array(throughputs)
    plt.figure(figsize=(10, 4))
    plt.plot(times, new_rates, label="Send rate (Mbps)", color="tab:blue")
    plt.plot(
        times,
        throughputs,
        label="Measured throughput (Mbps)",
        color="tab:orange",
        alpha=0.8,
    )
    plt.xlabel("Time (s)")
    plt.ylabel("Mbps")
    plt.title("UDP send rate vs measured throughput")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_DIR, "udp_rate_timeseries.png"), dpi=200)
    plt.close()


def parse_out_tr(trace_path=None):
    """Parse trace file to extract per-flow receive bytes over time, per-packet delays and drops per second"""
    if trace_path:
        path = trace_path
    else:
        path = os.path.join(CODE_DIR, "out.tr")
    if not os.path.exists(path):
        return None
    recv_bytes = defaultdict(list)  # flow -> list of (time, cumulative_bytes)
    drops_per_sec = defaultdict(lambda: defaultdict(int))  # flow -> sec -> drops
    sends_per_sec = defaultdict(lambda: defaultdict(int))  # flow -> sec -> sends
    send_time = {}
    delays = defaultdict(list)
    cum_bytes = defaultdict(int)
    # use 1-second bins for time-series
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) < 6:
                continue
            event = parts[0]
            try:
                time = float(parts[1])
            except:
                continue
            pkt_type = parts[4]
            pkt_size = 0
            try:
                pkt_size = int(parts[5])
            except:
                pkt_size = 0
            fid = None
            try:
                fid = int(parts[7])
            except:
                fid = None
            pkt_id = None
            if len(parts) >= 12:
                pkt_id = parts[11]

            if event == "+" and pkt_id:
                send_time[(fid, pkt_id)] = time
                if fid is not None:
                    sends_per_sec[fid][int(time)] += 1
            if event == "r" and pkt_id:
                # record cumulative bytes
                if fid is not None:
                    cum_bytes[fid] += pkt_size
                    recv_bytes[fid].append((time, cum_bytes[fid]))
                if (fid, pkt_id) in send_time:
                    delays[fid].append(time - send_time[(fid, pkt_id)])
                    del send_time[(fid, pkt_id)]
            if event == "d":
                sec = int(time)
                if fid is not None:
                    drops_per_sec[fid][sec] += 1
    return recv_bytes, drops_per_sec, sends_per_sec, delays


def plot_cumulative_bytes(recv_bytes):
    plt.figure(figsize=(10, 4))
    flow_names = {1: "TCP", 2: "UDP"}
    for fid, series in recv_bytes.items():
        if not series:
            continue
        times = [s[0] for s in series]
        cums = [s[1] for s in series]
        label = f"Flow {fid} ({flow_names.get(fid, 'Flow'+str(fid))})"
        plt.step(times, np.array(cums) / 1e6, where="post", label=label)
    plt.xlabel("Time (s)")
    plt.ylabel("Cumulative MB")
    plt.title("Per-flow cumulative received bytes")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_DIR, "perflow_cumulative_bytes.png"), dpi=200)
    plt.close()


def plot_loss_rate_time(drops_per_sec, sends_per_sec):
    plt.figure(figsize=(10, 4))
    flow_names = {1: "TCP", 2: "UDP"}
    for fid, dmap in drops_per_sec.items():
        secs = sorted(set(list(dmap.keys()) + list(sends_per_sec.get(fid, {}).keys())))
        drops = np.array([dmap.get(s, 0) for s in secs], dtype=float)
        sends = np.array(
            [sends_per_sec.get(fid, {}).get(s, 0) for s in secs], dtype=float
        )
        # avoid divide by zero
        loss_rate = np.where(sends > 0, drops / sends, 0.0)
        plt.plot(
            secs, loss_rate, marker="o", label=f"Flow {fid} ({flow_names.get(fid)})"
        )
    plt.xlabel("Time (s)")
    plt.ylabel("Loss rate (drops / sent)")
    plt.title("Per-second loss rate by flow")
    plt.ylim(0, None)
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(PLOTS_DIR, "loss_rate_per_second.png"), dpi=200)
    plt.close()


def plot_jitter_time(delays):
    plt.figure(figsize=(10, 4))
    flow_names = {1: "TCP", 2: "UDP"}
    for fid, arr in delays.items():
        if not arr:
            continue
        jitter = np.abs(np.diff(np.array(arr))) * 1000.0  # ms
        plt.plot(
            np.arange(len(jitter)),
            jitter,
            alpha=0.7,
            label=f"Flow {fid} ({flow_names.get(fid)})",
        )
    plt.xlabel("Packet index")
    plt.ylabel("Jitter (ms)")
    plt.title("Jitter time-series (per flow)")
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(PLOTS_DIR, "jitter_timeseries.png"), dpi=200)
    plt.close()


def plot_jitter_hist(delays):
    plt.figure(figsize=(8, 5))
    flow_names = {1: "TCP", 2: "UDP"}
    for fid, arr in delays.items():
        if not arr:
            continue
        jitter = np.abs(np.diff(np.array(arr))) * 1000.0
        plt.hist(
            jitter, bins=50, alpha=0.5, label=f"Flow {fid} ({flow_names.get(fid)})"
        )
    plt.xlabel("Jitter (ms)")
    plt.ylabel("Count")
    plt.title("Jitter distribution (histogram)")
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(PLOTS_DIR, "jitter_histogram.png"), dpi=200)
    plt.close()


def plot_drops_time(drops_per_sec):
    plt.figure(figsize=(10, 4))
    flow_names = {1: "TCP", 2: "UDP"}
    for fid, dmap in drops_per_sec.items():
        if not dmap:
            continue
        secs = sorted(dmap.keys())
        vals = [dmap[s] for s in secs]
        label = f"Flow {fid} ({flow_names.get(fid, 'Flow'+str(fid))}) drops/sec"
        plt.plot(secs, vals, marker="o", label=label)
    plt.xlabel("Time (s)")
    plt.ylabel("Drops/sec")
    plt.title("Packet drops per second (per-flow)")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_DIR, "drops_per_second.png"), dpi=200)
    plt.close()


def plot_delay_cdf(delays):
    plt.figure(figsize=(8, 5))
    flow_names = {1: "TCP", 2: "UDP"}
    for fid, arr in delays.items():
        if not arr:
            continue
        data = np.array(arr) * 1000.0
        sorted_data = np.sort(data)
        cdf = np.arange(1, len(sorted_data) + 1) / len(sorted_data)
        label = f"Flow {fid} ({flow_names.get(fid, 'Flow'+str(fid))})"
        plt.plot(sorted_data, cdf, label=label)
    plt.xlabel("Delay (ms)")
    plt.ylabel("CDF")
    plt.title("Delay empirical CDF")
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(PLOTS_DIR, "delay_cdf.png"), dpi=200)
    plt.close()


def plot_delay_ccdf(delays):
    plt.figure(figsize=(8, 5))
    flow_names = {1: "TCP", 2: "UDP"}
    for fid, arr in delays.items():
        if not arr:
            continue
        data = np.array(arr) * 1000.0
        sorted_data = np.sort(data)
        ccdf = 1.0 - (np.arange(1, len(sorted_data) + 1) / len(sorted_data))
        label = f"Flow {fid} ({flow_names.get(fid, 'Flow'+str(fid))})"
        plt.step(sorted_data, ccdf, where="post", label=label)
    plt.xlabel("Delay (ms)")
    plt.ylabel("CCDF")
    plt.title("Delay CCDF (tail behaviour)")
    plt.yscale("log")
    plt.grid(True, which="both")
    plt.legend()
    plt.savefig(os.path.join(PLOTS_DIR, "delay_ccdf.png"), dpi=200)
    plt.close()


def plot_queue_time():
    path = os.path.join(CODE_DIR, "queue_occupancy.txt")
    t, q = read_two_col(path)
    plt.figure(figsize=(10, 4))
    plt.plot(t, q, color="tab:purple")
    plt.xlabel("Time (s)")
    plt.ylabel("Queue size (pkts)")
    plt.title("Bottleneck queue occupancy (time-series)")
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_DIR, "queue_occupancy_timeseries.png"), dpi=200)
    plt.close()


def plot_sendrate_vs_throughput():
    path = os.path.join(CODE_DIR, "udp_rate_log.txt")
    times, new_rates, throughputs = [], [], []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 4:
                times.append(float(parts[0]))
                try:
                    new_rates.append(float(parts[2]))
                except:
                    new_rates.append(np.nan)
                try:
                    throughputs.append(float(parts[3]))
                except:
                    throughputs.append(np.nan)
    plt.figure(figsize=(6, 6))
    plt.scatter(new_rates, throughputs, alpha=0.6)
    plt.xlabel("UDP Send rate (Mbps)")
    plt.ylabel("Measured throughput (Mbps)")
    plt.title("UDP send rate vs measured throughput (efficiency)")
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_DIR, "sendrate_vs_throughput.png"), dpi=200)
    plt.close()


def plot_throughput_vs_drops():
    # Use scenario results to create a scatter
    scenarios = [
        "tcp_only_results.txt",
        "uncontrolled_udp_results.txt",
        "controlled_udp_results.txt",
    ]
    xs, ys, labels = [], [], []
    for s in scenarios:
        path = os.path.join(CODE_DIR, s)
        if not os.path.exists(path):
            continue
        with open(path) as f:
            text = f.read()
        # extract throughput (aggregate) and total drops (tcp+udp)
        import re

        m1 = re.search(r"Aggregate Throughput:\s+([0-9.]+)\s+Mbps", text)
        agg = float(m1.group(1)) if m1 else 0.0
        mt = re.search(r"TCP Drops:\s+([0-9]+)", text)
        md = re.search(r"UDP Drops:\s+([0-9]+)", text)
        drops = (int(mt.group(1)) if mt else 0) + (int(md.group(1)) if md else 0)
        xs.append(agg)
        ys.append(drops)
        labels.append(s.replace("_results.txt", ""))
    plt.figure(figsize=(6, 6))
    plt.scatter(xs, ys)
    for i, l in enumerate(labels):
        plt.text(xs[i], ys[i], l)
    plt.xlabel("Aggregate Throughput (Mbps)")
    plt.ylabel("Total Drops")
    plt.title("Throughput vs Drops (per-scenario)")
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_DIR, "throughput_vs_drops.png"), dpi=200)
    plt.close()


def main():
    parsed = parse_out_tr()
    if parsed:
        recv_bytes, drops_per_sec, sends_per_sec, delays = parsed
        plot_cumulative_bytes(recv_bytes)
        plot_drops_time(drops_per_sec)
        plot_loss_rate_time(drops_per_sec, sends_per_sec)
        plot_delay_cdf(delays)
        plot_delay_ccdf(delays)
    # Always generate time-series plots from logs
    plot_tcp_cwnd()
    plot_udp_rate_timeseries()
    plot_queue_time()
    plot_sendrate_vs_throughput()
    plot_throughput_vs_drops()
    print("Extra plots generated in", PLOTS_DIR)


if __name__ == "__main__":
    main()
