#!/usr/bin/env python3
"""
Fast trace parser using pandas.
Usage:
  python3 parse_trace_pandas.py /path/to/out.tr output_results.txt

This script parses NS-2 trace files and prints the same summary as analysis.awk.
"""
import sys
import os
import pandas as pd
import numpy as np

def detect_cols_and_read(path):
    # We'll read the file with many columns; NS-2 trace is whitespace-separated.
    # Use a large number of columns to be safe.
    ncols = 16
    names = [f"c{i}" for i in range(1, ncols+1)]
    df = pd.read_csv(path, sep=r"\s+", header=None, names=names, engine="python", on_bad_lines='skip', low_memory=True)
    return df

def parse_and_summarize(path):
    df = detect_cols_and_read(path)
    # Map columns to meaningful names where possible (1-based in original AWK)
    # event = c1, time = c2, from = c3, to = c4, pkt_type = c5, pkt_size = c6, fid = c8, pkt_id = c12
    df = df.rename(columns={"c1":"event","c2":"time","c3":"from_node","c4":"to_node","c5":"pkt_type","c6":"pkt_size","c8":"fid","c12":"pkt_id"})
    # convert numeric columns
    df["time"] = pd.to_numeric(df["time"], errors="coerce")
    df["pkt_size"] = pd.to_numeric(df["pkt_size"], errors="coerce").fillna(0).astype(int)
    df["fid"] = pd.to_numeric(df["fid"], errors="coerce").fillna(0).astype(int)

    # Initialize stats
    stats = {}
    for fid in [1,2]:
        stats[fid] = {"sent":0,"recv_bytes":0,"drops":0,"delay_list":[]}

    # Build send times map for (fid,pkt_id)
    send_times = {}

    # Iterate rows (vectorized where possible)
    for _, row in df.iterrows():
        ev = row["event"]
        t = row["time"]
        fid = int(row["fid"]) if not pd.isna(row["fid"]) else None
        pkt_id = row.get("pkt_id", None)
        pkt_size = int(row["pkt_size"]) if not pd.isna(row["pkt_size"]) else 0
        ptype = row.get("pkt_type", "")
        if ev == "+" and pkt_id is not None and fid in (1,2):
            send_times[(fid, str(pkt_id))] = t
            stats[fid]["sent"] += 1
        elif ev == "r" and pkt_id is not None and fid in (1,2):
            stats[fid]["recv_bytes"] += pkt_size
            key = (fid, str(pkt_id))
            if key in send_times and not pd.isna(t):
                stats[fid]["delay_list"].append(t - send_times[key])
                del send_times[key]
        elif ev == "d" and fid in (1,2):
            stats[fid]["drops"] += 1

    # Compute summary similar to AWK (throughput in kbps, delay in ms)
    start_time = df["time"].min() if not df["time"].isna().all() else 0
    end_time = df["time"].max() if not df["time"].isna().all() else 0
    duration = end_time - start_time
    if duration <= 0:
        duration = 1.0

    tcp_th = (stats[1]["recv_bytes"] * 8) / duration / 1000.0
    udp_th = (stats[2]["recv_bytes"] * 8) / duration / 1000.0

    tcp_delay = (np.mean(stats[1]["delay_list"]) * 1000.0) if len(stats[1]["delay_list"])>0 else 0.0
    udp_delay = (np.mean(stats[2]["delay_list"]) * 1000.0) if len(stats[2]["delay_list"])>0 else 0.0

    total_th = tcp_th + udp_th
    if (tcp_th*tcp_th + udp_th*udp_th) > 0:
        jain = (total_th*total_th) / (2*(tcp_th*tcp_th + udp_th*udp_th))
    else:
        jain = 0.0

    out_lines = []
    out_lines.append("==================================================")
    out_lines.append("Analysis Results")
    out_lines.append("==================================================")
    out_lines.append(f"TCP Throughput: {tcp_th:.2f} kbps")
    out_lines.append(f"UDP Throughput: {udp_th:.2f} kbps")
    out_lines.append(f"TCP Drops: {stats[1]['drops']}")
    out_lines.append(f"UDP Drops: {stats[2]['drops']}")
    out_lines.append(f"TCP Avg Delay: {tcp_delay:.3f} ms")
    out_lines.append(f"UDP Avg Delay: {udp_delay:.3f} ms")
    out_lines.append(f"Jain's Index: {jain:.4f}")
    out_lines.append("==================================================")
    return "\n".join(out_lines)

def main():
    if len(sys.argv) < 3:
        print("Usage: parse_trace_pandas.py path/to/out.tr output_results.txt")
        sys.exit(1)
    path = sys.argv[1]; out = sys.argv[2]
    if not os.path.exists(path):
        print("Trace not found:", path); sys.exit(1)
    s = parse_and_summarize(path)
    with open(out, "w") as f:
        f.write(s)
    print("Wrote", out)

if __name__ == "__main__":
    main()

