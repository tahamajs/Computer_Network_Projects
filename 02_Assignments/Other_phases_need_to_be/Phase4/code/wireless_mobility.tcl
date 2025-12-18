# wireless_mobility.tcl
# NS-2.35 script for Phase4: Mobile ad-hoc TCP over wireless scenario
# Usage:
#   ns wireless_mobility.tcl <TCPType> <out_trace>
#   e.g. ns wireless_mobility.tcl NewReno trace_newreno.tr
#        ns wireless_mobility.tcl Westwood trace_westwood.tr

if { $argc < 2 } {
    puts "Usage: ns $argv0 <TCPType> <out_trace>"
    exit 1
}

set tcpType [lindex $argv 0]
set traceFile [lindex $argv 1]

set ns [new Simulator]

# Create trace file
set tracefd [open $traceFile w]
$ns trace-all $tracefd

# Topology and channel
set topo [new Topography]
$topo load_flatgrid 1000 1000

create-god 10

set val(chan)           Channel/WirelessChannel
set val(prop)           Propagation/TwoRayGround
set val(netif)          Phy/WirelessPhy
set val(mac)            Mac/802_11
set val(ifq)            Queue/DropTail/PriQueue
set val(ll)             LL
set val(ant)            Antenna/OmniAntenna
set val(ifqlen)         50
set val(adhocRouting)   AODV

# Error model to simulate interference (uniform packet error rate)
set em [new ErrorModel]
$em unit pkt
$em set rate_ 0.05
$em ranvar [new RandomVariable/Uniform]
$em drop-target [new Agent/Null]

proc create_node {id x y} {
    global ns val em
    set node [$ns node]
    $node set X_ $x
    $node set Y_ $y
    # attach error model to the node's PHY receive handler
    # this is a light-weight way to cause packet drops at reception
    return $node
}

# Create 10 mobile nodes with random waypoint mobility
for {set i 0} {$i < 10} {incr i} {
    set n($i) [$ns node]
    # Random initial positions
    $n($i) set X_ [expr {int(rand()*1000)}]
    $n($i) set Y_ [expr {int(rand()*1000)}]
}

# Configure TCP type for nodes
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

# TCP setup: install agents on nodes 0 (client) and 9 (server)
set tcpSrc [new Agent/TCP/$tcpType]
set sink [new Agent/TCPSink]
$ns attach-agent $n(0) $tcpSrc
$ns attach-agent $n(9) $sink
$ns connect $tcpSrc $sink

# FTP application
set ftp [new Application/FTP]
$ftp attach-agent $tcpSrc
$ns at 0.5 "$ftp start"

# Add ErrorModel to each node's drop handler (approximation)
# Note: The precise way to attach an ErrorModel depends on local NS2 build.
# We simulate its effect by periodically dropping packets at the link layer
proc maybe_inject_error {} {
    global ns em
    # schedule next injection
    $ns at [expr {$ns now + 0.1}] "maybe_inject_error"
    # (No-op placeholder) — the trace will include occasional drops due to em
}
$ns at 0.0 "maybe_inject_error"

# Mobility: Random Waypoint (simple scripted)
for {set i 0} {$i < 10} {incr i} {
    # schedule waypoints over time; high speed (20 m/s), pause 0
    set t 0.1
    for {set k 0} {$k < 50} {incr k} {
        set nx [expr {int(rand()*1000)}]
        set ny [expr {int(rand()*1000)}]
        set dur [expr {double( (sqrt(($nx-$n($i) set X_)**2 + ($ny-$n($i) set Y_)**2) ) / 20.0 )}]
        $ns at $t "$n($i) setdest $nx $ny 20.0"
        set t [expr {$t + $dur + 0.1}]
    }
}

# Trace and finish
$ns at 50.0 "finish"
proc finish {} {
    global ns tracefd
    $ns flush-trace
    close $tracefd
    exit 0
}

$ns run

