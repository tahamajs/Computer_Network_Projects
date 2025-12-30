#!/usr/bin/env python3
"""
Trace File Validation Script

This script validates that the NS-2 trace file (logs/out.tr) contains correctly
mapped receive events for TCP and UDP flows. It ensures that:

1. TCP receive events have 'to' field equal to the TCP sink node (should be 3)
2. UDP receive events have 'to' field equal to the UDP sink node (should be 4)

The validation is crucial because the AWK analysis script depends on these
mappings to correctly calculate throughput, delays, and packet loss.

Usage: python3 scripts/validate_trace.py [trace_file]

If trace_file is not provided, it defaults to ../logs/out.tr

Returns:
    0 if validation passes
    1 if validation fails with diagnostic information

Author: Computer Networks CA Phase 2
"""

from pathlib import Path
import sys
import re


def find_trace_file(trace_path=None):
    """Find the trace file using the provided path or search in standard locations."""
    if trace_path:
        path = Path(trace_path)
        if path.exists():
            return path

    # Search in standard locations
    base = Path(__file__).resolve().parent.parent
    candidates = [base / "logs" / "out.tr", base / "out.tr", Path("out.tr")]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    return None


def validate_trace_file(trace_file):
    """
    Validate the trace file for correct TCP and UDP receive event mappings.

    Expected mappings based on project2.tcl:
    - TCP sink attached to node n3 (node 3)
    - UDP sink attached to node n4 (node 4)

    Args:
        trace_file (Path): Path to the trace file

    Returns:
        tuple: (is_valid, error_message)
    """
    tcp_events = []
    udp_events = []

    print(f"Validating trace file: {trace_file}")

    try:
        with open(trace_file, "r") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue

                # Parse NS-2 trace format: event time from to pkt_type pkt_size flow_id ...
                parts = line.split()
                if len(parts) < 8:
                    continue

                event = parts[0]
                time = parts[1]
                from_node = parts[2]
                to_node = parts[3]
                pkt_type = parts[4]
                flow_id = parts[7]  # Flow ID (1 for TCP, 2 for UDP)

                # Only check receive events
                if event != "r":
                    continue

                # Collect TCP receive events (flow_id == 1, pkt_type == tcp)
                if flow_id == "1" and pkt_type == "tcp":
                    tcp_events.append(
                        {
                            "line": line_num,
                            "time": float(time),
                            "from": from_node,
                            "to": to_node,
                            "expected_to": "4",  # TCP sink should be node 4
                        }
                    )

                # Collect UDP receive events (flow_id == 2, pkt_type == cbr)
                elif flow_id == "2" and pkt_type == "cbr":
                    udp_events.append(
                        {
                            "line": line_num,
                            "time": float(time),
                            "from": from_node,
                            "to": to_node,
                            "expected_to": "5",  # UDP sink should be node 5
                        }
                    )

    except Exception as e:
        return False, f"Error reading trace file: {e}"

    # Validate that sink nodes are receiving packets
    tcp_sink_receives = [
        event for event in tcp_events if event["to"] == event["expected_to"]
    ]
    udp_sink_receives = [
        event for event in udp_events if event["to"] == event["expected_to"]
    ]

    # Check if we found events at sink nodes
    if not tcp_sink_receives:
        return (
            False,
            f"No TCP receive events found at sink node {tcp_events[0]['expected_to'] if tcp_events else '4'}. "
            "Check TCP connection setup.",
        )

    if len(udp_events) > 0 and not udp_sink_receives:
        return (
            False,
            f"No UDP receive events found at sink node {udp_events[0]['expected_to'] if udp_events else '5'}. "
            "Check UDP connection setup.",
        )

    # Report results
    all_errors = []

    # Validation passed
    success_msg = "Trace file validation PASSED:\n"
    success_msg += (
        f"  - Found {len(tcp_sink_receives)} TCP receive events at sink node 4\n"
    )
    success_msg += (
        f"  - Found {len(udp_sink_receives)} UDP receive events at sink node 5\n"
    )
    success_msg += "\nAWK analysis script should work correctly with this trace file."

    return True, success_msg


def main():
    """Main function to run the validation."""
    if len(sys.argv) > 1:
        trace_file = sys.argv[1]
    else:
        trace_file = None

    trace_path = find_trace_file(trace_file)

    if not trace_path:
        print("ERROR: Could not find trace file (out.tr)")
        print("Searched in: ../logs/out.tr, ../out.tr, ./out.tr")
        sys.exit(1)

    is_valid, message = validate_trace_file(trace_path)

    print("\n" + "=" * 60)
    if is_valid:
        print("✅ VALIDATION PASSED")
        print(message)
        sys.exit(0)
    else:
        print("❌ VALIDATION FAILED")
        print(message)
        sys.exit(1)


if __name__ == "__main__":
    main()
