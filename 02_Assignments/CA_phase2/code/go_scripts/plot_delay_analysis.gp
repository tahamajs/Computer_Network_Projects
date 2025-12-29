# Gnuplot script for Delay Analysis
# Run with: gnuplot plot_delay_analysis.gp

set terminal pngcairo enhanced font 'Arial,12' size 1000,600
set output 'delay_analysis.png'

set title "End-to-End Delay Analysis" font 'Arial,14'
set xlabel "Scenario" font 'Arial,12'
set ylabel "Average Delay (ms)" font 'Arial,12'

set style data histograms
set style histogram clustered gap 1
set style fill solid border -1
set boxwidth 0.8
set grid y
set key top right
set xtics ("TCP Only" 0, "TCP +\nUncontrolled UDP" 1, "TCP +\nTCP-Friendly UDP" 2)

# Delay data (in milliseconds)
tcp_only_delay = 2.83182
tcp_uncontrolled_delay = 2.83134
udp_uncontrolled_delay = 2.8
tcp_controlled_delay = 2.83179
udp_controlled_delay = 2.8

plot '-' using 2:xtic(1) title 'TCP Flow' lc rgb '#FF6B6B', \
     '-' using 2 title 'UDP Flow' lc rgb '#4ECDC4'

# TCP delay data
0 "TCP Only" tcp_only_delay
1 "TCP + Uncontrolled" tcp_uncontrolled_delay
2 "TCP + Controlled" tcp_controlled_delay
e

# UDP delay data
1 "TCP + Uncontrolled" udp_uncontrolled_delay
2 "TCP + Controlled" udp_controlled_delay
e

# Add reference line for baseline TCP delay
set arrow 1 from 0,tcp_only_delay to 3,tcp_only_delay nohead lc rgb '#666666' dt 2
set label 1 "TCP Baseline Delay" at 2.5,tcp_only_delay+0.05 center tc rgb '#666666'

# Add explanation
set label 2 "Delay remains stable across scenarios\\n(queuing delay minimal at 2Mbps bottleneck)" at graph 0.02,0.95 left tc rgb '#333333' font 'Arial,10'