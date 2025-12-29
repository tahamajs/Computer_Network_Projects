# Gnuplot script for Packet Loss Analysis
# Run with: gnuplot plot_packet_loss.gp

set terminal pngcairo enhanced font 'Arial,12' size 1000,600
set output 'packet_loss_analysis.png'

set title "Packet Loss Analysis Across Scenarios" font 'Arial,14'
set xlabel "Scenario" font 'Arial,12'
set ylabel "Packets Dropped" font 'Arial,12'

set style data histograms
set style histogram clustered gap 1
set style fill solid border -1
set boxwidth 0.8
set grid y
set key top right
set xtics ("TCP +\nUncontrolled UDP" 0, "TCP +\nTCP-Friendly UDP" 1)

# Packet loss data
tcp_uncontrolled_drops = 28
udp_uncontrolled_drops = 77
tcp_controlled_drops = 2
udp_controlled_drops = 4

plot '-' using 2:xtic(1) title 'TCP Flow' lc rgb '#FF6B6B', \
     '-' using 2 title 'UDP Flow' lc rgb '#4ECDC4'

# TCP drops data
0 "TCP + Uncontrolled" tcp_uncontrolled_drops
1 "TCP + Controlled" tcp_controlled_drops
e

# UDP drops data
0 "TCP + Uncontrolled" udp_uncontrolled_drops
1 "TCP + Controlled" udp_controlled_drops
e

# Add percentage reduction labels
tcp_reduction = (tcp_uncontrolled_drops - tcp_controlled_drops) / tcp_uncontrolled_drops * 100
udp_reduction = (udp_uncontrolled_drops - udp_controlled_drops) / udp_uncontrolled_drops * 100

set label 1 sprintf("TCP drops\\nreduced by\\n%.0f%%", tcp_reduction) at 1,tcp_controlled_drops+5 center tc rgb '#FF6B6B'
set label 2 sprintf("UDP drops\\nreduced by\\n%.0f%%", udp_reduction) at 1,udp_controlled_drops+10 center tc rgb '#4ECDC4'

# Add explanation
set label 3 "Packet loss dramatically reduced\\nwith TCP-friendly rate control" at graph 0.02,0.95 left tc rgb '#333333' font 'Arial,10'