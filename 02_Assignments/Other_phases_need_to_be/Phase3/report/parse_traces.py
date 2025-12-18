#!/usr/bin/env python3
import sys
from pathlib import Path
import csv

# Simple parser for NS-2 trace files to compute PDR and avg delay per flow.
# Usage: python3 parse_traces.py traces_dir simtime

if len(sys.argv) < 3:
    print("Usage: parse_traces.py <traces_dir> <simtime>")
    sys.exit(1)

traces_dir = Path(sys.argv[1])
simtime = float(sys.argv[2])

results = []

for tr in sorted(traces_dir.glob("*.tr")):
    sent = {}  # key: (flow, seq) -> send_time
    recv = {}  # key: (flow, seq) -> recv_time
    sent_cnt = {}
    recv_cnt = {}
    bytes_sent = {}
    bytes_recv = {}

    with tr.open() as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            # Attempt to extract fields by common NS-2 trace ordering
            # event time from to pkt_type pkt_size flags fid src dst seq pid
            try:
                event = parts[0]
                time = float(parts[1])
                pkt_type = parts[4]
                pkt_size = int(parts[5])
                fid = parts[7]
                seq = parts[10]
            except Exception:
                # fallback if different format
                continue

            key = (fid, seq)
            if event == "s":
                sent[key] = time
                sent_cnt[fid] = sent_cnt.get(fid, 0) + 1
                bytes_sent[fid] = bytes_sent.get(fid, 0) + pkt_size
            elif event == "r":
                recv[key] = time
                recv_cnt[fid] = recv_cnt.get(fid, 0) + 1
                bytes_recv[fid] = bytes_recv.get(fid, 0) + pkt_size

    # compute per-flow metrics
    pdrs = {}
    delays = {}
    throughputs = {}
    for fid, s_count in sent_cnt.items():
        r_count = recv_cnt.get(fid, 0)
        pdr = r_count / s_count if s_count > 0 else 0.0
        pdrs[fid] = pdr
        # delay: average over packets that have both send and recv
        total_delay = 0.0
        matched = 0
        for (f, seq), t_s in sent.items():
            if f != fid:
                continue
            if (f, seq) in recv:
                total_delay += recv[(f, seq)] - t_s
                matched += 1
        avg_delay = total_delay / matched if matched > 0 else 0.0
        delays[fid] = avg_delay
        throughputs[fid] = (bytes_recv.get(fid, 0) * 8.0) / simtime

    # aggregate across flows
    if sent_cnt:
        avg_pdr = sum(pdrs.values()) / len(pdrs)
        avg_delay = sum(delays.values()) / len(delays)
        total_throughput = sum(throughputs.values())
    else:
        avg_pdr = 0.0
        avg_delay = 0.0
        total_throughput = 0.0

    # extract speed and seed from filename if present
    name = tr.stem
    speed = "NA"
    seed = "NA"
    parts = name.split("_")
    for i, p in enumerate(parts):
        if p.isdigit() and i + 1 < len(parts) and parts[i + 1].isdigit():
            speed = parts[i]
            seed = parts[i + 1]
            break

    results.append(
        {
            "trace": tr.name,
            "speed": speed,
            "seed": seed,
            "avg_pdr": avg_pdr,
            "avg_delay": avg_delay,
            "throughput": total_throughput,
        }
    )

# write CSV
out = Path("results.csv")
with out.open("w", newline="") as csvfile:
    writer = csv.DictWriter(
        csvfile,
        fieldnames=["trace", "speed", "seed", "avg_pdr", "avg_delay", "throughput"],
    )
    writer.writeheader()
    for r in results:
        writer.writerow(r)

print("Wrote results.csv")

