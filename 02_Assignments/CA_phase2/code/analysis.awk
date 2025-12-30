# ===================================================================
# Analysis Script for Computer Networks Project Phase 2
# Usage: awk -f analysis.awk out.tr
# Output: Summary statistics used by Python plotting scripts
# ===================================================================

BEGIN {
    # Initialize variables
    tcp_sent = 0; tcp_recv = 0; tcp_bytes = 0; tcp_drops = 0;
    udp_sent = 0; udp_recv = 0; udp_bytes = 0; udp_drops = 0;
    
    start_time = 0; end_time = 0;
    
    # Initialize delay variables
    tcp_total_delay = 0; tcp_delay_samples = 0;
    udp_total_delay = 0; udp_delay_samples = 0;
}

{
    # Parse NS-2 Trace Format (Old Format)
    # Example: r 2.01 2 3 tcp 1000 ------- 1 0.0 4.0 0 15
    event = $1;
    time = $2;
    from_node = $3;
    to_node = $4;
    pkt_type = $5;
    pkt_size = $6;
    fid = $8;       # Flow ID: 1=TCP, 2=UDP (Defined in Tcl)
    src = $9;
    dst = $10;
    seq = $11;
    pkt_id = $12;

    # Track Simulation Time
    if (start_time == 0) start_time = time;
    if (time > end_time) end_time = time;

    # -----------------------------------------------------------
    # TCP Analysis (Flow ID = 1, Packet Type = tcp)
    # Node Mapping: Src=0, Sink=4
    # -----------------------------------------------------------
    if (fid == 1 && pkt_type == "tcp") {
        
        # Packet Sent (from Source Node 0)
        if (event == "+" && from_node == 0) {
            tcp_sent++;
            send_time[pkt_id] = time;
        }

        # Packet Received (at Sink Node 4)
        if (event == "r" && to_node == 4) {
            tcp_recv++;
            tcp_bytes += pkt_size;
            
            # Calculate Delay
            if (send_time[pkt_id] > 0) {
                delay = time - send_time[pkt_id];
                tcp_total_delay += delay;
                tcp_delay_samples++;
                # Clear memory for this packet
                delete send_time[pkt_id];
            }
        }

        # Packet Dropped (Anywhere)
        if (event == "d") {
            tcp_drops++;
        }
    }

    # -----------------------------------------------------------
    # UDP Analysis (Flow ID = 2, Packet Type = cbr)
    # Node Mapping: Src=1, Sink=5
    # -----------------------------------------------------------
    if (fid == 2 && pkt_type == "cbr") {
        
        # Packet Sent (from Source Node 1)
        if (event == "+" && from_node == 1) {
            udp_sent++;
            send_time[pkt_id] = time;
        }

        # Packet Received (at Sink Node 5)
        if (event == "r" && to_node == 5) {
            udp_recv++;
            udp_bytes += pkt_size;
            
            # Calculate Delay
            if (send_time[pkt_id] > 0) {
                delay = time - send_time[pkt_id];
                udp_total_delay += delay;
                udp_delay_samples++;
                delete send_time[pkt_id];
            }
        }

        # Packet Dropped (Anywhere)
        if (event == "d") {
            udp_drops++;
        }
    }
}

END {
    # Simulation Duration
    duration = end_time - start_time;
    if (duration <= 0) duration = 1;

    # --- Calculations ---

    # Throughput (kbps) = (Bytes * 8) / Duration / 1000
    tcp_thr = (tcp_bytes * 8) / duration / 1000;
    udp_thr = (udp_bytes * 8) / duration / 1000;

    # Average Delay (ms)
    if (tcp_delay_samples > 0) tcp_avg_delay = (tcp_total_delay / tcp_delay_samples) * 1000;
    else tcp_avg_delay = 0;

    if (udp_delay_samples > 0) udp_avg_delay = (udp_total_delay / udp_delay_samples) * 1000;
    else udp_avg_delay = 0;

    # Jain's Fairness Index
    # J = (x1 + x2)^2 / (2 * (x1^2 + x2^2))
    sum_thr = tcp_thr + udp_thr;
    sum_sq_thr = (tcp_thr * tcp_thr) + (udp_thr * udp_thr);
    
    if (sum_sq_thr > 0) jain_index = (sum_thr * sum_thr) / (2 * sum_sq_thr);
    else jain_index = 0;

    # --- Output (Formatted for Python Regex Parsing) ---
    print "==================================================";
    print "Analysis Results";
    print "==================================================";
    printf "TCP Throughput: %.2f kbps\n", tcp_thr;
    printf "UDP Throughput: %.2f kbps\n", udp_thr;
    printf "TCP Drops: %d\n", tcp_drops;
    printf "UDP Drops: %d\n", udp_drops;
    printf "TCP Avg Delay: %.3f ms\n", tcp_avg_delay;
    printf "UDP Avg Delay: %.3f ms\n", udp_avg_delay;
    printf "Jain's Index: %.4f\n", jain_index;
    print "==================================================";
}
