# Phase 4: Hidden Terminal Analysis with RTS/CTS
# Usage: ns wireless_hidden_terminal.tcl <rts_threshold>
# RTS enabled: threshold=0, disabled: threshold=3000

set rts_threshold [expr {[llength $argv] > 0 ? [lindex $argv 0] : 0}]
set sim_time 50

puts "Running Hidden Terminal test with RTS threshold: $rts_threshold"

set ns [new Simulator]
set tracefile [open wireless_hidden_${rts_threshold}.tr w]
$ns trace-all $tracefile
set namfile [open wireless_hidden_${rts_threshold}.nam w]
$ns namtrace-all $namfile

# Topology: A --(250m)-- B --(250m)-- C
# Distance A-C = 500m (hidden from each other)

set val(x) 1000
set val(y) 1000

set topo [new Topography]
$topo load_flatgrid $val(x) $val(y)

set node_(0) [$ns node]  ;# Node A
set node_(1) [$ns node]  ;# Node B
set node_(2) [$ns node]  ;# Node C

# Position nodes: A at (0,500), B at (250,500), C at (500,500)
$node_(0) set X_ 0.0
$node_(0) set Y_ 500.0
$node_(0) set Z_ 0.0

$node_(1) set X_ 250.0
$node_(1) set Y_ 500.0
$node_(1) set Z_ 0.0

$node_(2) set X_ 500.0
$node_(2) set Y_ 500.0
$node_(2) set Z_ 0.0

# Configure wireless
Phy/WirelessPhy set CPThresh_ 10.0
Phy/WirelessPhy set CSThresh_ 1.772
Phy/WirelessPhy set RXThresh_ 3.65262e-10
Phy/WirelessPhy set Rb_ 2*1e6
Phy/WirelessPhy set Pt_ 0.2818
Phy/WirelessPhy set freq_ 914e+6
Phy/WirelessPhy set L_ 1.0

Mac/802_11 set RTSThreshold_ $rts_threshold

# AODV routing
$ns node-config -adhocRouting AODV \
                -llType LL \
                -macType Mac/802_11 \
                -ifqType Queue/DropTail/PriQueue \
                -ifqLen 50 \
                -antType Antenna/OmniAntenna \
                -propType Propagation/TwoRayGround \
                -phyType Phy/WirelessPhy \
                -channel [new Channel/WirelessChannel] \
                -topoInstance $topo

# Traffic: A->B and C->B simultaneously
# UDP CBR flows
set udp_ab [new Agent/UDP]
set null_b1 [new Agent/Null]
$ns attach-agent $node_(0) $udp_ab
$ns attach-agent $node_(1) $null_b1
$ns connect $udp_ab $null_b1

set cbr_ab [new Application/Traffic/CBR]
$cbr_ab set packetSize_ 512
$cbr_ab set rate_ 100k
$cbr_ab attach-agent $udp_ab

set udp_cb [new Agent/UDP]
set null_b2 [new Agent/Null]
$ns attach-agent $node_(2) $udp_cb
$ns attach-agent $node_(1) $null_b2
$ns connect $udp_cb $null_b2

set cbr_cb [new Application/Traffic/CBR]
$cbr_cb set packetSize_ 512
$cbr_cb set rate_ 100k
$cbr_cb attach-agent $udp_cb

# Start traffic
$ns at 1.0 "$cbr_ab start"
$ns at 1.0 "$cbr_cb start"
$ns at $sim_time "$cbr_ab stop"
$ns at $sim_time "$cbr_cb stop"

proc finish {} {
    global ns tracefile namfile rts_threshold sim_time
    $ns flush-trace
    close $tracefile
    close $namfile
    puts "Hidden terminal test completed (RTS=$rts_threshold)"
    exit 0
}

$ns at [expr {$sim_time + 1}] "finish"
$ns run