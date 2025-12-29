# Gnuplot script for Jain's Fairness Index Analysis
# Run with: gnuplot plot_fairness_analysis.gp

set terminal pngcairo enhanced font 'Arial,12' size 800,600
set output 'fairness_analysis.png'

set title "Jain's Fairness Index Analysis" font 'Arial,14'
set xlabel "Scenario" font 'Arial,12'
set ylabel "Jain's Fairness Index" font 'Arial,12'

set style fill solid 0.8 border -1
set boxwidth 0.5
set grid y
set yrange [0:1.1]
set ytics 0,0.1,1.1
set key off

# Fairness index data
tcp_only_fairness = 1.0
uncontrolled_fairness = 0.821442
controlled_fairness = 0.689244

plot '-' using 2:3:xtic(1) with boxes lc rgb variable notitle

0 "TCP Only\n(Baseline)" tcp_only_fairness 0xFF6B6B
1 "TCP + Uncontrolled\nUDP" uncontrolled_fairness 0xFFD93D
2 "TCP + TCP-Friendly\nUDP" controlled_fairness 0x4ECDC4
e

# Add reference lines and labels
set arrow 1 from 0,1.0 to 3,1.0 nohead lc rgb '#666666' dt 2
set label 1 "Perfect Fairness (1.0)" at 2.5,1.02 center tc rgb '#666666'

set arrow 2 from 0,0.5 to 3,0.5 nohead lc rgb '#999999' dt 1
set label 2 "Poor Fairness (0.5)" at 2.5,0.52 center tc rgb '#999999'

# Add fairness interpretation labels
set label 3 "Excellent\\nFairness" at 0,tcp_only_fairness+0.05 center tc rgb '#FF6B6B'
set label 4 "Moderate\\nFairness" at 1,uncontrolled_fairness+0.05 center tc rgb '#FFD93D'
set label 5 "Good\\nFairness" at 2,controlled_fairness+0.05 center tc rgb '#4ECDC4'

# Add Jain's formula explanation
set label 6 "Jain's Index = (Σx_i)² / (n × Σx_i²)" at graph 0.02,0.95 left tc rgb '#333333' font 'Arial,10'