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
    candidates = [
        base / 'logs' / 'out.tr',
        base / 'out.tr',
        Path('out.tr')
    ]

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
        with open(trace_file, 'r') as f:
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
                if event != 'r':
                    continue

                # Collect TCP receive events (flow_id == 1, pkt_type == tcp)
                if flow_id == '1' and pkt_type == 'tcp':
                    tcp_events.append({
                        'line': line_num,
                        'time': float(time),
                        'from': from_node,
                        'to': to_node,
                        'expected_to': '3'  # TCP sink should be node 3
                    })

                # Collect UDP receive events (flow_id == 2, pkt_type == cbr)
                elif flow_id == '2' and pkt_type == 'cbr':
                    udp_events.append({
                        'line': line_num,
                        'time': float(time),
                        'from': from_node,
                        'to': to_node,
                        'expected_to': '4'  # UDP sink should be node 4
                    })

    except Exception as e:
        return False, f"Error reading trace file: {e}"

    # Validate TCP events
    tcp_errors = []
    for event in tcp_events:
        if event['to'] != event['expected_to']:
            tcp_errors.append(
                f"Line {event['line']}: TCP receive event to node {event['to']}, "
                f"expected node {event['expected_to']}"
            )

    # Validate UDP events
    udp_errors = []
    for event in udp_events:
        if event['to'] != event['expected_to']:
            udp_errors.append(
                f"Line {event['line']}: UDP receive event to node {event['to']}, "
                f"expected node {event['expected_to']}"
            )

    # Check if we found any events at all
    if not tcp_events and not udp_events:
        return False, "No TCP or UDP receive events found in trace file. " \
                     "Make sure simulation ran successfully."

    # Report results
    all_errors = tcp_errors + udp_errors

    if all_errors:
        error_msg = "Trace file validation FAILED:\n\n"
        error_msg += f"Found {len(tcp_events)} TCP receive events, {len(udp_events)} UDP receive events\n\n"

        if tcp_errors:
            error_msg += "TCP Event Errors:\n"
            for error in tcp_errors[:5]:  # Show first 5 errors
                error_msg += f"  - {error}\n"
            if len(tcp_errors) > 5:
                error_msg += f"  ... and {len(tcp_errors) - 5} more TCP errors\n"

        if udp_errors:
            error_msg += "\nUDP Event Errors:\n"
            for error in udp_errors[:5]:  # Show first 5 errors
                error_msg += f"  - {error}\n"
            if len(udp_errors) > 5:
                error_msg += f"  ... and {len(udp_errors) - 5} more UDP errors\n"

        error_msg += "\n" + "="*60 + "\n"
        error_msg += "FIXING THE MAPPINGS:\n\n"
        error_msg += "1. Check project2.tcl node assignments:\n"
        error_msg += "   - TCP sink should be attached to \$n3 (node 3)\n"
        error_msg += "   - UDP sink should be attached to \$n4 (node 4)\n\n"
        error_msg += "2. Update analyze.awk node checks:\n"
        error_msg += "   - TCP: change 'node_to == 4' to 'node_to == 3'\n"
        error_msg += "   - UDP: change 'node_to == 5' to 'node_to == 4'\n\n"
        error_msg += "Current AWK mappings are incorrect for the TCL topology!"

        return False, error_msg

    # Validation passed
    success_msg = "Trace file validation PASSED:\n"
    success_msg += f"  - Found {len(tcp_events)} TCP receive events (all correctly mapped to node 3)\n"
    success_msg += f"  - Found {len(udp_events)} UDP receive events (all correctly mapped to node 4)\n"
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

    print("\n" + "="*60)
    if is_valid:
        print("✅ VALIDATION PASSED")
        print(message)
        sys.exit(0)
    else:
        print("❌ VALIDATION FAILED")
        print(message)
        sys.exit(1)

if __name__ == '__main__':
    main()