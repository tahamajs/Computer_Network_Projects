# Phase 3: Wireless AODV NS-2 Simulation
# Usage: ns phase3_aodv.tcl

# Simulator
set ns [new Simulator]
set tracefile [open phase3_aodv.tr w]
$ns trace-all $tracefile
set namfile [open phase3_aodv.nam w]
$ns namtrace-all $namfile

# Create topography
set val(x) 1000
set val(y) 1000

# Create God
set topo [new Topography]
$topo load_flatgrid $val(x) $val(y)

set node_(15)

# Create nodes
for {set i 0} {$i < 15} {incr i} {
    set node_($i) [$ns node]
}

# Configure wireless channel
Phy/WirelessPhy set channel_ [new Channel/WirelessChannel]
Mac/802_11 set dataRate_ 2Mb
Mac/802_11 set bandwidth_ 2Mb
PropagModel/TwoRayGround set type_ 1

# Mobility: simple random waypoint using setdest generator externally is recommended.
# Here we place nodes randomly (static positions for determinism). For mobility experiments,
# generate movement using setdest and run multiple ns runs.
set rand [new Random]
for {set i 0} {$i < 15} {incr i} {
    set x [expr int(rand->$ns uniform 0 $val(x))]
    set y [expr int(rand->$ns uniform 0 $val(y))]
    $node_($i) set X_ $x
    $node_($i) set Y_ $y
    $node_($i) set Z_ 0.0
}

# Routing: use AODV
for {set i 0} {$i < 15} {incr i} {
    $node_($i) set ragent_ [new Agent/AODV]
    $ns attach-agent $node_($i) $node_($i) set ragent_
}

# Create traffic flows
# CBR UDP flows
set cbr1 [new Application/Traffic/CBR]
$cbr1 set packetSize_ 512
$cbr1 set rate_ 128k
set udp1 [new Agent/UDP]
$ns attach-agent $node_(0) $udp1
set null1 [new Agent/Null]
$ns attach-agent $node_(5) $null1
$ns connect $udp1 $null1
$cbr1 attach-agent $udp1
$ns at 1.0 "$cbr1 start"
$ns at 150.0 "$cbr1 stop"

# TCP flows
set tcp1 [new Agent/TCP]
$ns attach-agent $node_(1) $tcp1
set sink1 [new Agent/TCPSink]
$ns attach-agent $node_(6) $sink1
$ns connect $tcp1 $sink1
set ftp1 [new Application/FTP]
$ftp1 attach-agent $tcp1
$ns at 2.0 "$ftp1 start"
$ns at 150.0 "$ftp1 stop"

proc finish {} {
    global ns tracefile namfile
    $ns flush-trace
    close $tracefile
    close $namfile
    puts "Simulation finished"
    exec nam phase3_aodv.nam &
    exit 0
}

$ns at 160.0 "finish"
$ns run

