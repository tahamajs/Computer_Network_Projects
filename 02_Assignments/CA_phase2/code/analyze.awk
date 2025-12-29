BEGIN {
    # Initialize variables
    tcp_sent = 0; tcp_recv = 0; tcp_drops = 0;
    udp_sent = 0; udp_recv = 0; udp_drops = 0;
    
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
    
    # --- TCP Analysis (Flow ID 1 usually, assuming class_ 1 maps to fid 1 in some setups, 
    # but strictly checking packet type 'tcp' or 'ack' is safer) ---
    
    # Note: In standard ns2 trace, fid might be distinct. 
    # Based on Tcl: TCP is class 1 (fid 1), UDP is class 2 (fid 2)
    
    if (flow_id == 1 && pkt_type == "tcp") {
        if (event == "+") tcp_sent++;
        if (event == "r" && node_to == 4) tcp_recv += pkt_size; # Node 4 is TCP sink (n3)
        if (event == "d") tcp_drops++;
    }

    # --- UDP Analysis (Flow ID 2) ---
    if (flow_id == 2 && pkt_type == "cbr") {
        if (event == "+") udp_sent++;
        if (event == "r" && node_to == 5) udp_recv += pkt_size; # Node 5 is UDP sink (n4)
        if (event == "d") udp_drops++;
    }
}

END {
    duration = end_time - 1.0; # Traffic started at 1.0
    
    # Convert bytes to bits (multiply by 8)
    tcp_th = (tcp_recv * 8) / duration;
    udp_th = (udp_recv * 8) / duration;
    
    total_th = tcp_th + udp_th;
    
    # Fairness Index Calculation (Jain's Index)
    # FI = (x1 + x2)^2 / (2 * (x1^2 + x2^2))
    if ((tcp_th + udp_th) > 0) {
        fairness = ((tcp_th + udp_th) ^ 2) / (2 * ((tcp_th ^ 2) + (udp_th ^ 2)));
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
    print "";
    print "UDP (Flow 2):";
    print "  Throughput: " udp_th / 1000000 " Mbps";
    print "  Packets Dropped: " udp_drops;
    print "";
    print "Aggregate Throughput: " total_th / 1000000 " Mbps";
    print "Jain\'s Fairness Index: " fairness;
    print "------------------------------------------------";
}