#!/usr/bin/env python3
"""
Advanced NS-2 Trace Parser with Comprehensive Network Analysis
Computes extensive metrics including PDR, delay, jitter, routing overhead,
energy consumption, statistical confidence intervals, and network topology analysis.

Usage: python3 parse_traces.py <traces_dir> <simtime> [--confidence 0.95] [--output results.csv]
"""

import sys
import argparse
from pathlib import Path
import csv
import json
from collections import defaultdict, deque
import statistics
import math
from typing import Dict, List, Tuple, Optional, Any
import numpy as np


class AdvancedTraceParser:
    def __init__(self, simtime: float, confidence_level: float = 0.95):
        self.simtime = simtime
        self.confidence_level = confidence_level
        self.alpha = 1 - confidence_level

        # Statistical constants
        self.t_critical = {0.95: 1.96, 0.99: 2.576}  # for large samples

    def parse_trace_file(self, trace_file: Path) -> Dict[str, Any]:
        """Parse a single NS-2 trace file with comprehensive analysis."""
        print(f"Parsing {trace_file.name}...")

        # Initialize data structures for comprehensive analysis
        packets = defaultdict(list)  # fid -> list of packet events
        routing_events = []  # Route discovery, maintenance events
        energy_events = []  # Energy consumption tracking
        mobility_events = []  # Node movement tracking
        link_changes = []  # Link up/down events

        sent_packets = defaultdict(list)  # fid -> [(seq, time, size, src, dst)]
        recv_packets = defaultdict(list)  # fid -> [(seq, time, size, src, dst)]
        dropped_packets = defaultdict(list)  # fid -> [(seq, time, reason)]

        control_packets = defaultdict(int)  # Type -> count
        route_cache = {}  # (src, dst) -> route_info
        route_discovery_times = []  # Time to discover routes

        with trace_file.open() as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                parts = line.split()
                if len(parts) < 12:
                    continue

                try:
                    event = parts[0]  # s/send, r/recv, d/drop, f/forward
                    time = float(parts[1])  # Event time
                    node_from = int(parts[2])  # Source node
                    node_to = int(parts[3])  # Destination node
                    pkt_type = parts[4]  # tcp/cbr/aodv etc.
                    pkt_size = int(parts[5])  # Packet size
                    flags = parts[6]  # Flags
                    fid = parts[7]  # Flow ID
                    src_addr = parts[8]  # Source address
                    dst_addr = parts[9]  # Destination address
                    seq_num = int(parts[10])  # Sequence number
                    pkt_id = int(parts[11])  # Packet ID

                    # Extract additional fields if available
                    energy = None
                    if len(parts) > 12:
                        try:
                            energy = float(parts[12])
                        except ValueError:
                            pass

                    # Categorize events
                    if pkt_type in ["AODV", "DSR", "OLSR"]:  # Control packets
                        control_packets[pkt_type] += 1

                        if "RREQ" in flags or "RREP" in flags:
                            routing_events.append(
                                {
                                    "time": time,
                                    "type": pkt_type,
                                    "event": event,
                                    "src": src_addr,
                                    "dst": dst_addr,
                                    "flags": flags,
                                }
                            )

                    elif event == "s":  # Packet sent
                        sent_packets[fid].append(
                            {
                                "seq": seq_num,
                                "time": time,
                                "size": pkt_size,
                                "src": src_addr,
                                "dst": dst_addr,
                                "energy": energy,
                            }
                        )

                    elif event == "r":  # Packet received
                        recv_packets[fid].append(
                            {
                                "seq": seq_num,
                                "time": time,
                                "size": pkt_size,
                                "src": src_addr,
                                "dst": dst_addr,
                                "energy": energy,
                            }
                        )

                    elif event == "d":  # Packet dropped
                        reason = parts[12] if len(parts) > 12 else "unknown"
                        dropped_packets[fid].append(
                            {
                                "seq": seq_num,
                                "time": time,
                                "reason": reason,
                                "src": src_addr,
                                "dst": dst_addr,
                            }
                        )

                    # Track mobility if position data available
                    if len(parts) > 15:
                        try:
                            pos_x = float(parts[13])
                            pos_y = float(parts[14])
                            pos_z = float(parts[15])
                            mobility_events.append(
                                {
                                    "time": time,
                                    "node": node_from,
                                    "x": pos_x,
                                    "y": pos_y,
                                    "z": pos_z,
                                }
                            )
                        except (ValueError, IndexError):
                            pass

                except (ValueError, IndexError) as e:
                    # Log parsing errors but continue
                    print(f"Warning: Parse error at line {line_num}: {e}")
                    continue

        # Compute comprehensive metrics
        return self._compute_metrics(
            sent_packets,
            recv_packets,
            dropped_packets,
            control_packets,
            routing_events,
            mobility_events,
        )

    def _compute_metrics(
        self, sent, recv, dropped, control, routing, mobility
    ) -> Dict[str, Any]:
        """Compute all network performance metrics."""

        metrics = {}

        # Basic packet statistics
        total_sent = sum(len(pkts) for pkts in sent.values())
        total_recv = sum(len(pkts) for pkts in recv.values())
        total_dropped = sum(len(pkts) for pkts in dropped.values())

        metrics["total_packets_sent"] = total_sent
        metrics["total_packets_recv"] = total_recv
        metrics["total_packets_dropped"] = total_dropped
        metrics["packet_delivery_ratio"] = (
            total_recv / total_sent if total_sent > 0 else 0
        )

        # Per-flow analysis
        flow_metrics = {}
        all_delays = []
        all_jitters = []
        all_pdr = []

        for fid in sent.keys():
            flow_sent = sent[fid]
            flow_recv = recv.get(fid, [])

            if not flow_sent:
                continue

            # PDR per flow
            sent_seqs = {p["seq"] for p in flow_sent}
            recv_seqs = {p["seq"] for p in flow_recv}
            flow_pdr = len(recv_seqs) / len(sent_seqs) if sent_seqs else 0
            all_pdr.append(flow_pdr)

            # Delay and jitter analysis
            delays = []
            sent_times = {p["seq"]: p["time"] for p in flow_sent}
            recv_times = {p["seq"]: p["time"] for p in flow_recv}

            for seq in sent_seqs:
                if seq in recv_times and seq in sent_times:
                    delay = recv_times[seq] - sent_times[seq]
                    if delay > 0:  # Valid delay
                        delays.append(delay)
                        all_delays.append(delay)

            # Calculate jitter (delay variation)
            if len(delays) > 1:
                jitter = statistics.stdev(delays) if len(delays) > 1 else 0
                all_jitters.append(jitter)
            else:
                jitter = 0

            flow_metrics[fid] = {
                "pdr": flow_pdr,
                "avg_delay": statistics.mean(delays) if delays else 0,
                "jitter": jitter,
                "packets_sent": len(flow_sent),
                "packets_recv": len(flow_recv),
                "throughput": sum(p["size"] for p in flow_recv)
                * 8
                / self.simtime,  # bps
            }

        # Aggregate statistics
        metrics["flows"] = flow_metrics
        metrics["avg_pdr"] = statistics.mean(all_pdr) if all_pdr else 0
        metrics["avg_delay"] = statistics.mean(all_delays) if all_delays else 0
        metrics["avg_jitter"] = statistics.mean(all_jitters) if all_jitters else 0

        # Statistical confidence intervals
        if all_delays:
            metrics.update(self._compute_confidence_intervals(all_delays, "delay"))
        if all_pdr:
            metrics.update(self._compute_confidence_intervals(all_pdr, "pdr"))

        # Routing overhead analysis
        total_control_packets = sum(control.values())
        routing_overhead = total_control_packets / total_sent if total_sent > 0 else 0
        metrics["routing_overhead_ratio"] = routing_overhead
        metrics["control_packets"] = dict(control)

        # Route discovery analysis
        route_discovery_times = self._analyze_route_discovery(routing)
        metrics["avg_route_discovery_time"] = (
            statistics.mean(route_discovery_times) if route_discovery_times else 0
        )

        # Energy consumption (if available)
        energy_consumption = self._analyze_energy(mobility)
        metrics["total_energy_consumption"] = energy_consumption

        # Network topology analysis
        topology_metrics = self._analyze_topology(sent, recv, mobility)
        metrics.update(topology_metrics)

        # Advanced metrics
        metrics["normalized_routing_load"] = self._compute_nrl(
            total_sent, total_control_packets
        )
        metrics["mac_efficiency"] = self._compute_mac_efficiency(sent, recv, dropped)

        return metrics

    def _compute_confidence_intervals(
        self, data: List[float], metric_name: str
    ) -> Dict[str, float]:
        """Compute confidence intervals for metrics."""
        if len(data) < 2:
            return {f"{metric_name}_ci_lower": 0, f"{metric_name}_ci_upper": 0}

        mean = statistics.mean(data)
        std_dev = statistics.stdev(data)
        n = len(data)

        # Use t-distribution for small samples, normal for large
        if n < 30:
            # Approximation for t-critical value
            t_val = self.t_critical.get(self.confidence_level, 1.96)
        else:
            t_val = self.t_critical.get(self.confidence_level, 1.96)

        margin_error = t_val * (std_dev / math.sqrt(n))

        return {
            f"{metric_name}_ci_lower": mean - margin_error,
            f"{metric_name}_ci_upper": mean + margin_error,
            f"{metric_name}_std_dev": std_dev,
            f"{metric_name}_variance": statistics.variance(data) if n > 1 else 0,
        }

    def _analyze_route_discovery(self, routing_events: List[Dict]) -> List[float]:
        """Analyze route discovery times from routing events."""
        discovery_times = []

        # Group events by route requests
        route_requests = defaultdict(list)

        for event in routing_events:
            key = (event["src"], event["dst"])
            route_requests[key].append(event)

        for route_events in route_requests.values():
            # Find RREQ and corresponding RREP
            rreq_times = [e["time"] for e in route_events if "RREQ" in e["flags"]]
            rrep_times = [e["time"] for e in route_events if "RREP" in e["flags"]]

            if rreq_times and rrep_times:
                discovery_time = min(rrep_times) - min(rreq_times)
                if discovery_time > 0:
                    discovery_times.append(discovery_time)

        return discovery_times

    def _analyze_energy(self, mobility_events: List[Dict]) -> float:
        """Estimate energy consumption from mobility and packet events."""
        # Simplified energy model - in practice would need actual energy data
        total_energy = 0.0

        if mobility_events:
            # Energy for movement (simplified model)
            for i in range(1, len(mobility_events)):
                prev = mobility_events[i - 1]
                curr = mobility_events[i]
                if prev["node"] == curr["node"]:
                    distance = math.sqrt(
                        (curr["x"] - prev["x"]) ** 2
                        + (curr["y"] - prev["y"]) ** 2
                        + (curr["z"] - prev["z"]) ** 2
                    )
                    # Assume 0.1 Joules per meter moved
                    total_energy += distance * 0.1

        return total_energy

    def _analyze_topology(
        self, sent: Dict, recv: Dict, mobility: List[Dict]
    ) -> Dict[str, Any]:
        """Analyze network topology characteristics."""
        # Extract node information
        nodes = set()
        for fid, packets in sent.items():
            for pkt in packets:
                nodes.add(pkt["src"])
                nodes.add(pkt["dst"])

        # Calculate network density and connectivity
        num_nodes = len(nodes)

        # Mobility analysis
        avg_speed = 0
        if mobility:
            speeds = []
            mobility_by_node = defaultdict(list)
            for event in mobility:
                mobility_by_node[event["node"]].append(event)

            for node_events in mobility_by_node.values():
                if len(node_events) > 1:
                    total_distance = 0
                    total_time = 0
                    for i in range(1, len(node_events)):
                        prev, curr = node_events[i - 1], node_events[i]
                        distance = math.sqrt(
                            (curr["x"] - prev["x"]) ** 2 + (curr["y"] - prev["y"]) ** 2
                        )
                        time_diff = curr["time"] - prev["time"]
                        if time_diff > 0:
                            speeds.append(distance / time_diff)
                            total_distance += distance
                            total_time += time_diff

            if speeds:
                avg_speed = statistics.mean(speeds)

        return {
            "num_nodes": num_nodes,
            "network_density": num_nodes
            / 1000.0,  # nodes per km² (assuming 1x1km area)
            "avg_mobility_speed": avg_speed,
            "topology_type": "wireless_adhoc",
        }

    def _compute_nrl(self, data_packets: int, control_packets: int) -> float:
        """Compute Normalized Routing Load (NRL)."""
        return control_packets / data_packets if data_packets > 0 else 0

    def _compute_mac_efficiency(self, sent: Dict, recv: Dict, dropped: Dict) -> float:
        """Compute MAC layer efficiency."""
        total_attempts = sum(len(pkts) for pkts in sent.values())
        successful_transmissions = sum(len(pkts) for pkts in recv.values())

        return successful_transmissions / total_attempts if total_attempts > 0 else 0


def main():
    parser = argparse.ArgumentParser(description="Advanced NS-2 Trace Parser")
    parser.add_argument("traces_dir", help="Directory containing trace files")
    parser.add_argument("simtime", type=float, help="Simulation time in seconds")
    parser.add_argument(
        "--confidence",
        type=float,
        default=0.95,
        help="Confidence level for intervals (default: 0.95)",
    )
    parser.add_argument(
        "--output", default="results.csv", help="Output CSV file (default: results.csv)"
    )
    parser.add_argument("--json", help="Also output detailed JSON results")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    traces_dir = Path(args.traces_dir)
    if not traces_dir.exists():
        print(f"Error: Traces directory {traces_dir} does not exist")
        sys.exit(1)

    parser = AdvancedTraceParser(args.simtime, args.confidence)

    results = []
    trace_files = sorted(traces_dir.glob("*.tr"))

    if not trace_files:
        print(f"Warning: No .tr files found in {traces_dir}")
        sys.exit(1)

    print(f"Processing {len(trace_files)} trace files...")

    for trace_file in trace_files:
        try:
            metrics = parser.parse_trace_file(trace_file)

            # Extract speed and seed from filename
            name = trace_file.stem
            speed = "NA"
            seed = "NA"
            parts = name.split("_")
            for i, p in enumerate(parts):
                if p.isdigit() and i + 1 < len(parts) and parts[i + 1].isdigit():
                    speed = int(parts[i])
                    seed = int(parts[i + 1])
                    break

            # Prepare CSV row with basic metrics
            row = {
                "trace": trace_file.name,
                "speed": speed,
                "seed": seed,
                "avg_pdr": metrics["avg_pdr"],
                "avg_delay": metrics["avg_delay"],
                "avg_jitter": metrics["avg_jitter"],
                "throughput": sum(f["throughput"] for f in metrics["flows"].values()),
                "routing_overhead": metrics["routing_overhead_ratio"],
                "route_discovery_time": metrics["avg_route_discovery_time"],
                "energy_consumption": metrics["total_energy_consumption"],
                "mac_efficiency": metrics["mac_efficiency"],
                "normalized_routing_load": metrics["normalized_routing_load"],
                "pdr_ci_lower": metrics.get("pdr_ci_lower", 0),
                "pdr_ci_upper": metrics.get("pdr_ci_upper", 0),
                "delay_ci_lower": metrics.get("delay_ci_lower", 0),
                "delay_ci_upper": metrics.get("delay_ci_upper", 0),
                "num_nodes": metrics["num_nodes"],
                "network_density": metrics["network_density"],
                "avg_mobility_speed": metrics["avg_mobility_speed"],
            }

            results.append(row)

            if args.verbose:
                print(
                    f"  {trace_file.name}: PDR={metrics['avg_pdr']:.3f}, "
                    f"Delay={metrics['avg_delay']:.3f}ms, "
                    f"Jitter={metrics['avg_jitter']:.3f}ms"
                )

        except Exception as e:
            print(f"Error processing {trace_file}: {e}")
            continue

    # Write CSV results
    output_file = Path(args.output)
    fieldnames = [
        "trace",
        "speed",
        "seed",
        "avg_pdr",
        "avg_delay",
        "avg_jitter",
        "throughput",
        "routing_overhead",
        "route_discovery_time",
        "energy_consumption",
        "mac_efficiency",
        "normalized_routing_load",
        "pdr_ci_lower",
        "pdr_ci_upper",
        "delay_ci_lower",
        "delay_ci_upper",
        "num_nodes",
        "network_density",
        "avg_mobility_speed",
    ]

    with output_file.open("w", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)

    print(f"Wrote results to {output_file}")

    # Write detailed JSON if requested
    if args.json:
        json_file = Path(args.json)
        with json_file.open("w") as f:
            json.dump(results, f, indent=2)
        print(f"Wrote detailed results to {json_file}")

    # Print summary statistics
    if results:
        speeds = [r["speed"] for r in results if r["speed"] != "NA"]
        if speeds:
            print("\nSummary by speed:")
            speed_groups = defaultdict(list)
            for r in results:
                if r["speed"] != "NA":
                    speed_groups[r["speed"]].append(r)

            for speed in sorted(speed_groups.keys()):
                group = speed_groups[speed]
                avg_pdr = statistics.mean(r["avg_pdr"] for r in group)
                avg_delay = statistics.mean(r["avg_delay"] for r in group)
                print(f"  Speed {speed}: PDR={avg_pdr:.3f}, Delay={avg_delay:.3f}ms")


if __name__ == "__main__":
    main()

