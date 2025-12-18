#!/usr/bin/env ns
# Phase3: Wireless AODV NS2 Simulation
# Usage: ns phase3_aodv.tcl

set val(chan)           Channel/WirelessChannel   ;# channel type
set val(prop)           Propagation/TwoRayGround  ;# radio propagation model
set val(netif)          Phy/WirelessPhy           ;# network interface type
set val(mac)            Mac/802_11                ;# MAC type
set val(ifq)            Queue/DropTail/PriQueue   ;# interface queue type
set val(ll)             LL                       ;# link layer type
set val(ant)            Antenna/OmniAntenna       ;# antenna model
set val(ifqlen)         50
set val(nn)             6                        ;# number of nodes
set val(cp)             "phase3_aodv"            ;# trace prefix
set simtime             60.0

set ns [new Simulator]

# Trace files
set tracefile [open "${val(cp)}.tr" w]
$ns trace-all $tracefile
set namfile [open "${val(cp)}.nam" w]
$ns namtrace-all $namfile

# Configure topology and mobile nodes (static positions by default)
$ns node-config -adhocRouting AODV \
                -llType $val(ll) \
                -macType $val(mac) \
                -ifqType $val(ifq) \
                -ifqLen $val(ifqlen) \
                -antType $val(ant) \
                -propType $val(prop) \
                -phyType $val(netif) \
                -channelType $val(chan) \
                -agentTrace ON \
                -routerTrace OFF \
                -macTrace OFF

for {set i 0} {$i < $val(nn)} {incr i} {
    set node_($i) [$ns node]
}

# Manually set positions (x y)
$node_(0) set X_ 50.0
$node_(0) set Y_ 50.0
$node_(1) set X_ 150.0
$node_(1) set Y_ 50.0
$node_(2) set X_ 250.0
$node_(2) set Y_ 50.0
$node_(3) set X_ 50.0
$node_(3) set Y_ 150.0
$node_(4) set X_ 150.0
$node_(4) set Y_ 150.0
$node_(5) set X_ 250.0
$node_(5) set Y_ 150.0

# Create CBR traffic over UDP between node pairs
proc attach-cbr {ns src dst start stop rate pkt_size} {
    set udp [new Agent/UDP]
    $ns attach-agent $src $udp
    set null [new Agent/Null]
    $ns attach-agent $dst $null
    $ns connect $udp $null
    set cbr [new Application/Traffic/CBR]
    $cbr set packetSize_ $pkt_size
    $cbr set interval_ $rate
    $cbr attach-agent $udp
    $ns at $start "$cbr start"
    $ns at $stop "$cbr stop"
}

# Example flows
# CBR from node 0 -> node 5
attach-cbr $ns $node_(0) $node_(5) 1.0 50.0 0.05 512
# CBR from node 1 -> node 4
attach-cbr $ns $node_(1) $node_(4) 2.0 55.0 0.05 512
# CBR from node 3 -> node 2
attach-cbr $ns $node_(3) $node_(2) 5.0 60.0 0.05 512

proc finish {} {
    global ns tracefile namfile val
    $ns flush-trace
    close $tracefile
    close $namfile
    puts "Simulation finished. Trace: ${val(cp)}.tr  NAM: ${val(cp)}.nam"
    exec nam ${val(cp)}.nam &
    exit 0
}

$ns at $simtime "finish"
$ns run

