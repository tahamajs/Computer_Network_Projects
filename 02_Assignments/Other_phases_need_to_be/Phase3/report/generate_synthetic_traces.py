import random
from pathlib import Path

OUTDIR = Path(__file__).resolve().parent.parent / "code" / "traces"
OUTDIR.mkdir(parents=True, exist_ok=True)

speeds = [0, 5, 10, 20]
seeds = [1, 2, 3]
simtime = 200.0

# Define flows: ids '1'..'5'
flows = [
    {"id": "1", "type": "tcp", "src": "10.0.0.1", "dst": "10.0.0.6"},
    {"id": "2", "type": "tcp", "src": "10.0.0.2", "dst": "10.0.0.7"},
    {"id": "3", "type": "udp", "src": "10.0.0.3", "dst": "10.0.0.8"},
    {"id": "4", "type": "udp", "src": "10.0.0.4", "dst": "10.0.0.9"},
    {"id": "5", "type": "udp", "src": "10.0.0.5", "dst": "10.0.0.10"},
]

for speed in speeds:
    for seed in seeds:
        random.seed(seed + speed)
        fname = OUTDIR / f"phase3_aodv_{speed}_{seed}.tr"
        with fname.open("w") as f:
            # Header comment
            f.write("# Synthetic NS-2 trace\n")
            # For each flow, generate N sends and some receives depending on speed
            for flow in flows:
                fid = flow["id"]
                pkt_type = flow["type"]
                total_pkts = 600 if pkt_type == "tcp" else 300
                # delivery probability decreases with speed
                if speed == 0:
                    p_del = 0.98 if pkt_type == "tcp" else 0.95
                elif speed == 5:
                    p_del = 0.92 if pkt_type == "tcp" else 0.88
                elif speed == 10:
                    p_del = 0.75 if pkt_type == "tcp" else 0.7
                else:
                    p_del = 0.5 if pkt_type == "tcp" else 0.45

                for seq in range(1, total_pkts + 1):
                    t = round(random.random() * simtime, 3)
                    # send event
                    from_node = random.randint(0, 14)
                    to_node = random.randint(0, 14)
                    pkt_size = 512
                    f.write(
                        f"s {t} {from_node} {to_node} {pkt_type} {pkt_size} - {fid} {flow['src']} {flow['dst']} {seq} 0\n"
                    )
                    # decide if received
                    if random.random() < p_del:
                        # small latency
                        lat = round(random.uniform(0.01, 0.2), 3)
                        tr = t + lat
                        f.write(
                            f"r {tr:.3f} {from_node} {to_node} {pkt_type} {pkt_size} - {fid} {flow['src']} {flow['dst']} {seq} 0\n"
                        )
        print("Wrote", fname)

print("Synthetic traces generated in", OUTDIR)
