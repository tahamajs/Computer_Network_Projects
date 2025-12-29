#!/usr/bin/env python3
\"\"\"check_trace_mapping.py

Minimal unit-check script to assert NS-2 trace mapping assumptions.

After running a scenario, this script verifies that the NS-2 trace file
(`logs/out.tr`) contains receive events ('r') where:
  - TCP receive events (flow id 1) have node_to == 4
  - UDP receive events (flow id 2) have node_to == 5

If the assumptions are violated the script exits non-zero and prints a
diagnostic mapping to help fix AWK/OTcl scripts.
\"\"\"
from pathlib import Path
import sys
import json

# Default paths (relative to code/ directory)
BASE = Path(__file__).resolve().parent.parent
CONFIG = BASE / "config.json"
DEFAULT_LOG = BASE / "logs" / "out.tr"

def load_config():
    if CONFIG.exists():
        try:
            with open(CONFIG, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def find_trace_file(cfg):
    # prefer configured path if present
    logs_dir = cfg.get("logs_dir", "logs")
    candidate = BASE / logs_dir / "out.tr"
    if candidate.exists():
        return candidate
    if DEFAULT_LOG.exists():
        return DEFAULT_LOG
    # fallback: try project root out.tr
    alt = BASE / "out.tr"
    if alt.exists():
        return alt
    return None

def analyze_trace(trace_path):
    tcp_to = set()
    udp_to = set()
    tcp_events = 0
    udp_events = 0
    with open(trace_path, "r") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            # Minimal safety: require at least 8 tokens (ns-2 trace standard)
            if len(parts) < 8:
                continue
            event = parts[0]
            if event != "r":
                continue
            # tokens per AWK: $1 event, $2 time, $3 from, $4 to, $5 pkt_type, $6 pkt_size, $8 fid
            try:
                node_to = parts[3]
                pkt_type = parts[4]
                fid = parts[7]
            except Exception:
                continue
            # classify by flow id if available, else by pkt_type heuristics
            if fid == "1" or "tcp" in pkt_type.lower():
                tcp_to.add(node_to)
                tcp_events += 1
            elif fid == "2" or pkt_type.lower() in ("cbr", "udp"):
                udp_to.add(node_to)
                udp_events += 1
    return {
        "tcp_to": tcp_to,
        "udp_to": udp_to,
        "tcp_events": tcp_events,
        "udp_events": udp_events,
    }

def main():
    cfg = load_config()
    trace_file = find_trace_file(cfg)
    if not trace_file:
        print("ERROR: Could not find trace file (logs/out.tr). Run a scenario first.")
        sys.exit(2)

    result = analyze_trace(trace_file)

    expected_tcp_to = str(cfg.get("tcp_sink_node", 4))
    expected_udp_to = str(cfg.get("udp_sink_node", 5))

    ok_tcp = (len(result["tcp_to"]) > 0 and result["tcp_to"] == {expected_tcp_to})
    ok_udp = (len(result["udp_to"]) > 0 and result["udp_to"] == {expected_udp_to})

    print(f"Trace file: {trace_file}")
    print(f"TCP receive events found: {result['tcp_events']}, node_to values: {sorted(result['tcp_to'])}")
    print(f"UDP receive events found: {result['udp_events']}, node_to values: {sorted(result['udp_to'])}")

    if ok_tcp and ok_udp:
        print(\"OK: Trace mapping matches expected values (TCP -> node {0}, UDP -> node {1}).\".format(expected_tcp_to, expected_udp_to))
        sys.exit(0)

    print(\"\\nERROR: Trace mapping does not match expected values.\") 
    if not ok_tcp:
        print(f\"  - TCP receive node mismatch. Expected: {expected_tcp_to}. Observed: {sorted(result['tcp_to'])}\") 
        print(\"    Suggestion: Update your AWK script or TCL topology so TCP sink uses the expected node id, or change config.json tcp_sink_node.\") 
    if not ok_udp:
        print(f\"  - UDP receive node mismatch. Expected: {expected_udp_to}. Observed: {sorted(result['udp_to'])}\") 
        print(\"    Suggestion: Update your AWK script or TCL topology so UDP sink uses the expected node id, or change config.json udp_sink_node.\") 

    # exit non-zero to indicate failure in CI/unit-check
    sys.exit(1)

if __name__ == \"__main__\":
    main()

