# Gnuplot script for Throughput Comparison Across Scenarios
# Run with: gnuplot plot_throughput_comparison.gp

set terminal pngcairo enhanced font 'Arial,12' size 1000,600
set output 'throughput_comparison.png'

set title "Throughput Comparison: TCP vs UDP Across Scenarios" font 'Arial,14'
set xlabel "Scenario" font 'Arial,12'
set ylabel "Throughput (Mbps)" font 'Arial,12'

set style data histograms
set style histogram clustered gap 1
set style fill solid border -1
set boxwidth 0.8
set grid y
set key top right
set xtics ("TCP Only\n(Baseline)" 0, "TCP +\nUncontrolled UDP" 1, "TCP +\nTCP-Friendly UDP" 2)

# Data for plotting (from our simulation results)
tcp_only = 1.98105
tcp_uncontrolled = 0.532522
tcp_controlled = 1.6645
udp_uncontrolled = 1.46281
udp_controlled = 0.327166

plot '-' using 2:xtic(1) title 'TCP Flow' lc rgb '#FF6B6B', \
     '-' using 2 title 'UDP Flow' lc rgb '#4ECDC4'

# TCP data points
0 "TCP Only" tcp_only
1 "TCP + Uncontrolled" tcp_uncontrolled
2 "TCP + Controlled" tcp_controlled
e

# UDP data points
1 "TCP + Uncontrolled" udp_uncontrolled
2 "TCP + Controlled" udp_controlled
e

# Add percentage annotations
set label 1 sprintf("%.0f%% of capacity", tcp_only/2.0*100) at 0,tcp_only+0.1 center tc rgb '#FF6B6B'
set label 2 sprintf("%.0f%% of capacity", tcp_uncontrolled/2.0*100) at 1,tcp_uncontrolled+0.1 center tc rgb '#FF6B6B'
set label 3 sprintf("%.0f%% of capacity", tcp_controlled/2.0*100) at 2,tcp_controlled+0.1 center tc rgb '#FF6B6B'
set label 4 sprintf("%.0f%% of capacity", udp_uncontrolled/2.0*100) at 1,udp_uncontrolled+0.1 center tc rgb '#4ECDC4'
set label 5 sprintf("%.0f%% of capacity", udp_controlled/2.0*100) at 2,udp_controlled+0.1 center tc rgb '#4ECDC4'