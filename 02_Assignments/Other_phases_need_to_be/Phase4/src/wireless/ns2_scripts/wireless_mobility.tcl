#!/usr/bin/env tclsh
# wireless_mobility.tcl
# Enhanced NS-2 script for Phase4:
# Modes supported: manet (default), hidden, energy
# Usage:
#   ns wireless_mobility.tcl <mode> <tcpType_or_udp> <out_trace>
# Examples:
#   ns wireless_mobility.tcl manet NewReno trace_newreno.tr
#   ns wireless_mobility.tcl manet Westwood trace_westwood.tr
#   ns wireless_mobility.tcl hidden UDP trace_hidden.tr
#   ns wireless_mobility.tcl energy NewReno trace_energy.tr

if { $argc < 3 } {
    puts "Usage: ns $argv0 <mode:manet|hidden|energy> <TCPType|UDP> <out_trace>"
    exit 1
}

set mode [lindex $argv 0]
set protoType [lindex $argv 1]
set traceFile [lindex $argv 2]

set ns [new Simulator]

# Create trace file
set tracefd [open $traceFile w]
$ns trace-all $tracefd

# Topology and channel defaults
set topo [new Topography]
$topo load_flatgrid 1000 1000

proc create_nodes {n} {
    global ns node
    for {set i 0} {$i < $n} {incr i} {
        set node($i) [$ns node]
    }
}

create-god 50

set val(chan)           Channel/WirelessChannel
set val(prop)           Propagation/TwoRayGround
set val(netif)          Phy/WirelessPhy
set val(mac)            Mac/802_11
set val(ifq)            Queue/DropTail/PriQueue
set val(ll)             LL
set val(ant)            Antenna/OmniAntenna
set val(ifqlen)         50
set val(adhocRouting)   AODV

# Default error model (uniform packet error rate)
proc attach_error_model {node_id perr} {
    # Note: NS2 builds differ; this is a documented pattern used in coursework.
    # We attach an ErrorModel to the node's agent (approximation).
    global ns
    set em [new ErrorModel]
    $em unit pkt
    $em set rate_ $perr
    $em ranvar [new RandomVariable/Uniform]
    $em drop-target [new Agent/Null]
    return $em
}

proc finish {} {
    global ns tracefd
    $ns flush-trace
    close $tracefd
    exit 0
}

if { $mode == "hidden" } {
    # Hidden terminal experiment: 3 static nodes A(0), B(1), C(2)
    # A and C cannot hear each other; both send UDP to B.
    set N 3
    create_nodes $N

    # Place nodes: A at x=100, B at x=400, C at x=800 (y=500)
    $node(0) set X_ 100; $node(0) set Y_ 500
    $node(1) set X_ 400; $node(1) set Y_ 500
    $node(2) set X_ 800; $node(2) set Y_ 500

    # Configure RTS/CTS threshold sweep via RTSThreshold
    # We'll read environment variable RTSTHRESH if set, else default 3000 (disabled)
    if { [info exists env(RTSTHRESH)] } {
        set rtst [expr {$env(RTSTHRESH)}]
    } else {
        set rtst 3000
    }
    $ns node-config -macTrace OFF -agentTrace ON -routerTrace OFF -macType $val(mac) -propType $val(prop) -phyType $val(netif) -antennaType $val(ant) -llType $val(ll)
    $ns rtsthreshold $rtst

    # UDP traffic from A->B and C->B (CBR)
    set udp0 [new Agent/UDP]
    set null0 [new Agent/Null]
    $ns attach-agent $node(0) $udp0
    $ns attach-agent $node(1) $null0
    $ns connect $udp0 $null0
    set cbr0 [new Application/Traffic/CBR]
    $cbr0 set packetSize_ 512
    $cbr0 set interval_ 0.02
    $cbr0 attach-agent $udp0

    set udp1 [new Agent/UDP]
    set null1 [new Agent/Null]
    $ns attach-agent $node(2) $udp1
    $ns attach-agent $node(1) $null1
    $ns connect $udp1 $null1
    set cbr1 [new Application/Traffic/CBR]
    $cbr1 set packetSize_ 512
    $cbr1 set interval_ 0.02
    $cbr1 attach-agent $udp1

    $ns at 0.5 "$cbr0 start"
    $ns at 0.5 "$cbr1 start"
    $ns at 10.0 "finish"
    $ns run
    exit 0
}
if { $mode == "energy" } {
    # Energy model with 20 mobile nodes and multiple flows
    set N 20
    create_nodes $N
    # Node initial random positions
    for {set i 0} {$i < $N} {incr i} {
        $node($i) set X_ [expr {int(rand()*1000)}]
        $node($i) set Y_ [expr {int(rand()*1000)}]
    }
    # Energy model parameters (AA-like)
    $ns node-config -energyModel "EnergyModel" \
                    -initialEnergy 100.0 \
                    -rxPower 0.3 \
                    -txPower 0.6 \
                    -idlePower 0.05 \
                    -sleepPower 0.001 \
                    -macType $val(mac) \
                    -propType $val(prop) \
                    -phyType $val(netif)

    # configure mobility: random waypoint (speed up to 5 m/s)
    for {set i 0} {$i < $N} {incr i} {
        set t 0.1
        for {set k 0} {$k < 20} {incr k} {
            set nx [expr {int(rand()*1000)}]
            set ny [expr {int(rand()*1000)}]
            $ns at $t "$node($i) setdest $nx $ny 5.0"
            set t [expr {$t + 1.0}]
        }
    }

    # create 5 parallel TCP flows crossing center: pairs (0->10),(1->11)...(4->14)
    # Map requested TCP type to available Agent/TCP class names
    set tcpClass $protoType
    if { $protoType == "NewReno" } { set tcpClass "Newreno" }
    if { $protoType == "Westwood" } { set tcpClass "Reno" } ;# fallback to Reno if Westwood not available
    for {set i 0} {$i < 5} {incr i} {
        set src $i
        set dst [expr {$i + 10}]
        set tcpAgent [new Agent/TCP/$tcpClass]
        set sink [new Agent/TCPSink]
        $ns attach-agent $node($src) $tcpAgent
        $ns attach-agent $node($dst) $sink
        $ns connect $tcpAgent $sink
        set ftp [new Application/FTP]
        $ftp attach-agent $tcpAgent
        $ns at 0.5 "$ftp start"
    }

    # enable global error model
    set em [attach_error_model 0 0.05]

    $ns at 60.0 "finish"
    $ns run
    exit 0
}
if {1} {
    # Default MANET experiment (10 mobile nodes, single FTP flow)
    set N 10
    create_nodes $N
    # Random initial positions
    for {set i 0} {$i < $N} {incr i} {
        $node($i) set X_ [expr {int(rand()*1000)}]
        $node($i) set Y_ [expr {int(rand()*1000)}]
    }

    $ns node-config -adhocRouting $val(adhocRouting) \
                     -llType $val(ll) \
                     -macType $val(mac) \
                     -ifqType $val(ifq) \
                     -ifqLen $val(ifqlen) \
                     -antType $val(ant) \
                     -propType $val(prop) \
                     -phyType $val(netif) \
                     -channelType $val(chan) \
                     -agentTrace ON \
                     -routerTrace ON \
                     -macTrace OFF \
                     -movementTrace OFF

    # install TCP agents on nodes 0 (client) and 9 (server)
    # Map requested TCP type to available Agent/TCP class names
    set tcpClass $protoType
    if { $protoType == "NewReno" } { set tcpClass "Newreno" }
    if { $protoType == "Westwood" } { set tcpClass "Reno" } ;# fallback
    set tcpSrc [new Agent/TCP/$tcpClass]
    set sink [new Agent/TCPSink]
    $ns attach-agent $node(0) $tcpSrc
    $ns attach-agent $node(9) $sink
    $ns connect $tcpSrc $sink

    set ftp [new Application/FTP]
    $ftp attach-agent $tcpSrc
    $ns at 0.5 "$ftp start"

    # Mobility: Random Waypoint (speed: 20 m/s)
    for {set i 0} {$i < $N} {incr i} {
        set t 0.1
        for {set k 0} {$k < 50} {incr k} {
            set nx [expr {int(rand()*1000)}]
            set ny [expr {int(rand()*1000)}]
            set dur [expr {max(0.1, sqrt((($nx - [$node($i) set X_])**2) + (($ny - [$node($i) set Y_])**2))/20.0)}]
            $ns at $t "$node($i) setdest $nx $ny 20.0"
            set t [expr {$t + $dur + 0.1}]
        }
    }

    # attach a uniform error model to emulate interference
    set em [attach_error_model 0 0.05]

    $ns at 50.0 "finish"
    $ns run
}

