#!/usr/bin/env python3
"""
NS-2 Trace Mapping Verification Script

This script validates the correctness of NS-2 trace file mappings after simulation.
It ensures that receive events ('r') are properly routed to the correct destination
nodes, which is crucial for accurate AWK analysis and OTcl debugging.

Validation Rules:
- TCP receive events must have 'to == 4' (TCP sink node)
- UDP receive events must have 'to == 5' (UDP sink node)

Usage: python3 check_trace_mapping.py

Author: Computer Networks CA Phase 2
Dependencies: pathlib, os
"""

from pathlib import Path
import os

def find_trace_file():
    """
    Locate the NS-2 trace file using the standard directory structure.

    Returns:
        Path: Path to the trace file if found, None otherwise
    """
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

def validate_trace_mapping(trace_file):
    """
    Parse the NS-2 trace file and validate receive event mappings.

    Args:
        trace_file (Path): Path to the trace file

    Returns:
        tuple: (is_valid, diagnostics) where is_valid is bool and diagnostics is str
    """
    tcp_recv_correct = 0
    tcp_recv_incorrect = 0
    udp_recv_correct = 0
    udp_recv_incorrect = 0

    diagnostics = []

    try:
        with open(trace_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or not line.startswith('r'):
                    continue

                # Parse NS-2 trace format: r time from to pkt_type pkt_size fid src dst seqno pktid
                parts = line.split()
                if len(parts) < 10:
                    continue

                event_type = parts[0]
                time = parts[1]
                from_node = parts[2]
                to_node = parts[3]
                pkt_type = parts[4]
                fid = parts[7] if len(parts) > 7 else 'unknown'

                # Validate TCP receive events (fid=1)
                if fid == '1' and pkt_type == 'tcp':
                    if to_node == '4':
                        tcp_recv_correct += 1
                    else:
                        tcp_recv_incorrect += 1
                        diagnostics.append(f"Line {line_num}: TCP packet to node {to_node} (expected 4)")

                # Validate UDP receive events (fid=2)
                elif fid == '2' and pkt_type == 'cbr':
                    if to_node == '5':
                        udp_recv_correct += 1
                    else:
                        udp_recv_incorrect += 1
                        diagnostics.append(f"Line {line_num}: UDP packet to node {to_node} (expected 5)")

    except Exception as e:
        return False, f"Error reading trace file: {e}"

    # Check if validation passed
    total_tcp_recv = tcp_recv_correct + tcp_recv_incorrect
    total_udp_recv = udp_recv_correct + udp_recv_incorrect

    if tcp_recv_incorrect > 0 or udp_recv_incorrect > 0:
        error_msg = f"Trace mapping validation FAILED!\n"
        error_msg += f"TCP: {tcp_recv_correct}/{total_tcp_recv} correct (to node 4)\n"
        error_msg += f"UDP: {udp_recv_correct}/{total_udp_recv} correct (to node 5)\n"
        if diagnostics:
            error_msg += "\nDetailed errors:\n" + "\n".join(diagnostics[:10])  # Limit to first 10 errors
            if len(diagnostics) > 10:
                error_msg += f"\n... and {len(diagnostics) - 10} more errors"
        return False, error_msg

    success_msg = f"Trace mapping validation PASSED!\n"
    success_msg += f"TCP: {tcp_recv_correct} packets correctly received at node 4\n"
    success_msg += f"UDP: {udp_recv_correct} packets correctly received at node 5\n"
    success_msg += f"Total receive events validated: {tcp_recv_correct + udp_recv_correct}"

    return True, success_msg

def main():
    """
    Main execution function for trace mapping validation.
    """
    print("=" * 60)
    print("NS-2 Trace Mapping Verification")
    print("=" * 60)

    # Find trace file
    trace_file = find_trace_file()
    if not trace_file:
        print("❌ ERROR: Could not find trace file (out.tr) in logs/ or current directory")
        print("Make sure to run a simulation scenario first.")
        return 1

    print(f"📄 Analyzing trace file: {trace_file}")

    # Validate mappings
    is_valid, message = validate_trace_mapping(trace_file)

    if is_valid:
        print("✅ SUCCESS: " + message)
        return 0
    else:
        print("❌ FAILURE: " + message)
        print("\n🔧 Troubleshooting:")
        print("1. Check OTcl node connections in project2.tcl")
        print("2. Verify TCP sink is attached to node 4")
        print("3. Verify UDP LossMonitor is attached to node 5")
        print("4. Update AWK script analysis.awk if node mappings changed")
        return 1

if __name__ == '__main__':
    exit(main())