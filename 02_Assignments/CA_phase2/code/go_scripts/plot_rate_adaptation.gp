# Gnuplot script for UDP Rate Adaptation Visualization
# Run with: gnuplot plot_rate_adaptation.gp

set terminal pngcairo enhanced font 'Arial,12' size 1200,800
set output 'udp_rate_adaptation.png'

set title "UDP Rate Adaptation in TCP-Friendly Scenario" font 'Arial,14'
set xlabel "Time (seconds)" font 'Arial,12'
set ylabel "Rate (Mbps)" font 'Arial,12'

set grid
set key top right
set style line 1 lc rgb '#FF6B6B' lw 2 pt 7 ps 0.5 title 'UDP Sending Rate'
set style line 2 lc rgb '#4ECDC4' lw 2 pt 5 ps 0.5 title 'UDP Received Throughput'
set style line 3 lc rgb '#45B7D1' lw 1 pt 3 ps 0.3 title 'TCP Congestion Window'

# Plot UDP rate adaptation data
plot 'udp_rate_log.txt' using 1:2 with linespoints ls 1 title 'UDP Sending Rate (Mbps)', \
     'udp_rate_log.txt' using 1:4 with linespoints ls 2 title 'UDP Received Throughput (Mbps)'

# Add annotations for AIMD behavior
set label 1 "Multiplicative Decrease\\n(Rate × 0.85)" at 3,1.2 center tc rgb '#FF6B6B'
set arrow 1 from 1.3,1.4 to 1.3,1.0 head filled lc rgb '#FF6B6B'
set label 2 "Additive Increase\\n(Rate + 1% × Rate)" at 8,0.5 center tc rgb '#4ECDC4'
set arrow 2 from 8,0.7 to 8,0.3 head filled lc rgb '#4ECDC4'