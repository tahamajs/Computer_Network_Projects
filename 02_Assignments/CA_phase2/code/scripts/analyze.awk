#
# analyze.awk
# AWK script to parse NS-2 trace files and compute per-flow metrics:
# - throughput (bytes -> bits -> Mbps)
# - packet drops
# - average end-to-end delay (measured using send/receive timestamps)
# - Jain's fairness index
#
BEGIN {
    # Initialize counters and accumulators
    tcp_sent = 0; tcp_recv = 0; tcp_drops = 0; tcp_delay_sum = 0; tcp_delay_count = 0;
    udp_sent = 0; udp_recv = 0; udp_drops = 0; udp_delay_sum = 0; udp_delay_count = 0;

    # Track simulation time window
    start_time = 0;
    end_time = 0;
}

{
    event = $1;
    time = $2;
    node_from = $3;
    node_to = $4;
    pkt_type = $5;
    pkt_size = $6;
    flow_id = $8; 
    
    # Update simulation time
    if (time > end_time) end_time = time;
    
    # --- TCP Analysis (Flow ID 1) ---
    # TCP sink is attached to node n3 (node 3) in project2.tcl
    if (flow_id == 1 && pkt_type == "tcp") {
        pkt_id = $11;  # Packet ID (sequence number)
        if (event == "+") {
            tcp_sent++;
            tcp_send_time[pkt_id] = time;  # Store send time
        }
        if (event == "r" && node_to == 3) {  # TCP sink is at node 3
            tcp_recv += pkt_size;
            if (pkt_id in tcp_send_time) {
                delay = time - tcp_send_time[pkt_id];
                tcp_delay_sum += delay;
                tcp_delay_count++;
                delete tcp_send_time[pkt_id];
            }
        }
        if (event == "d") tcp_drops++;
    }

    # --- UDP Analysis (Flow ID 2) ---
    # UDP sink is attached to node n4 (node 4) in project2.tcl
    if (flow_id == 2 && pkt_type == "cbr") {
        pkt_id = $11;  # Packet ID
        if (event == "+") {
            udp_sent++;
            udp_send_time[pkt_id] = time;  # Store send time
        }
        if (event == "r" && node_to == 4) {  # UDP sink is at node 4
            udp_recv += pkt_size;
            if (pkt_id in udp_send_time) {
                delay = time - udp_send_time[pkt_id];
                udp_delay_sum += delay;
                udp_delay_count++;
                delete udp_send_time[pkt_id];
            }
        }
        if (event == "d") udp_drops++;
    }
}

END {
    duration = end_time - 1.0; # Traffic started at 1.0

    # Convert bytes to bits (multiply by 8)
    tcp_th = (tcp_recv * 8) / duration;
    udp_th = (udp_recv * 8) / duration;

    total_th = tcp_th + udp_th;

    # Calculate average delays
    tcp_avg_delay = (tcp_delay_count > 0) ? (tcp_delay_sum / tcp_delay_count) : 0;
    udp_avg_delay = (udp_delay_count > 0) ? (udp_delay_sum / udp_delay_count) : 0;

    # Fairness Index Calculation (Jain's Index)
    # Use the mathematically-correct formula. Note: in AWK '^' is bitwise XOR,
    # so we compute powers explicitly by multiplication to avoid errors.
    sum_th = tcp_th + udp_th
    if (udp_recv == 0) {
        # TCP-only scenario: perfect fairness by definition
        fairness = 1.0;
    } else if (sum_th > 0) {
        numerator = sum_th * sum_th
        denominator = 2 * (tcp_th * tcp_th + udp_th * udp_th)
        fairness = (denominator > 0) ? (numerator / denominator) : 0
    } else {
        fairness = 0;
    }

    print "------------------------------------------------";
    print "RESULTS SUMMARY";
    print "------------------------------------------------";
    print "Duration: " duration " seconds";
    print "";
    print "TCP (Flow 1):";
    print "  Throughput: " tcp_th / 1000000 " Mbps";
    print "  Packets Dropped: " tcp_drops;
    print "  Average Delay: " tcp_avg_delay * 1000 " ms";
    print "";

    if (udp_recv > 0) {
        print "UDP (Flow 2):";
        print "  Throughput: " udp_th / 1000000 " Mbps";
        print "  Packets Dropped: " udp_drops;
        print "  Average Delay: " udp_avg_delay * 1000 " ms";
        print "";
    } else {
        print "UDP (Flow 2): N/A (TCP Only Scenario)";
        print "";
    }

    print "Aggregate Throughput: " total_th / 1000000 " Mbps";
    print "Jain\'s Fairness Index: " fairness;
    print "------------------------------------------------";
}

