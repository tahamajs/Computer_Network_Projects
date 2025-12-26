# Phase 3: Wireless AODV NS-2 Simulation (parameterized)
# Usage: ns phase3_aodv.tcl <speed> <seed> <simtime>
# Example: ns phase3_aodv.tcl 5 1 200

# Default parameters
set speed [expr {[llength $argv] > 0 ? [lindex $argv 0] : 0}]
set seed  [expr {[llength $argv] > 1 ? [lindex $argv 1] : 1}]
set sim_time [expr {[llength $argv] > 2 ? [lindex $argv 2] : 200}]

puts "Running AODV with speed=$speed seed=$seed sim_time=$sim_time"

set ns [new Simulator]
set tracefile [open phase3_aodv_${speed}_${seed}.tr w]
$ns trace-all $tracefile
set namfile [open phase3_aodv_${speed}_${seed}.nam w]
$ns namtrace-all $namfile

set val(x) 1000
set val(y) 1000

set topo [new Topography]
$topo load_flatgrid $val(x) $val(y)

# deterministic placement (avoid relying on rand() to be portable)
set num_nodes 15
for {set i 0} {$i < $num_nodes} {incr i} {
    set node_($i) [$ns node]
}

# Configure wireless channel and PHY
Phy/WirelessPhy set channel_ [new Channel/WirelessChannel]
Mac/802_11 set dataRate_ 2Mb
Mac/802_11 set bandwidth_ 2Mb

# Place nodes deterministically in a grid to ensure reproducible runs
set cols 5
set spacing_x [expr {$val(x) / ($cols + 1)}]
set spacing_y [expr {$val(y) / (int(ceil($num_nodes / double($cols))) + 1)}]
for {set i 0} {$i < $num_nodes} {incr i} {
    set row [expr {int($i / $cols) + 1}]
    set col [expr {($i % $cols) + 1}]
    set px [expr {int($col * $spacing_x)}]
    set py [expr {int($row * $spacing_y)}]
    $node_($i) set X_ $px
    $node_($i) set Y_ $py
    $node_($i) set Z_ 0.0
}

# Install AODV on nodes
for {set i 0} {$i < $num_nodes} {incr i} {
    $ns node-config -adhocRouting AODV -llType LL -macType Mac/802_11 -ifqType Queue/DropTail/PriQueue -ifqLen 50 -antType Antenna/OmniAntenna -propInstance [new Propagation/TwoRayGround] -phyType Phy/WirelessPhy
}

# Create traffic flows: 3 CBR UDP flows and 2 TCP flows
# Simple mapping: sources 0,1,2 -> sinks 5,6,7 for CBR; tcp 3->8, tcp 4->9

# CBR flows
for {set i 0} {$i < 3} {incr i} {
    set src $i
    set dst [expr {5 + $i}]
    set udp($i) [new Agent/UDP]
    set null($i) [new Agent/Null]
    $ns attach-agent $node_($src) $udp($i)
    $ns attach-agent $node_($dst) $null($i)
    $ns connect $udp($i) $null($i)
    set cbr($i) [new Application/Traffic/CBR]
    $cbr($i) set packetSize_ 512
    $cbr($i) set rate_ 64k
    $cbr($i) attach-agent $udp($i)
    $ns at 1.0 "$cbr($i) start"
    $ns at $sim_time "$cbr($i) stop"
}

# TCP flows
for {set i 0} {$i < 2} {incr i} {
    set src [expr {3 + $i}]
    set dst [expr {8 + $i}]
    set tcp($i) [new Agent/TCP]
    set sink($i) [new Agent/TCPSink]
    $ns attach-agent $node_($src) $tcp($i)
    $ns attach-agent $node_($dst) $sink($i)
    $ns connect $tcp($i) $sink($i)
    set ftp($i) [new Application/FTP]
    $ftp($i) attach-agent $tcp($i)
    $ns at 2.0 "$ftp($i) start"
    $ns at $sim_time "$ftp($i) stop"
}

proc finish {} {
    global ns tracefile namfile sim_time speed seed
    $ns flush-trace
    close $tracefile
    close $namfile
    puts "Simulation finished for speed=$speed seed=$seed"
    exit 0
}

$ns at $sim_time "finish"
$ns run


















