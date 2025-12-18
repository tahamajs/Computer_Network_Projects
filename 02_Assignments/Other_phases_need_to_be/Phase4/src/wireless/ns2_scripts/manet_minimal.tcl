# Minimal MANET trace generator for Phase4
# Creates static 5-node topology and a single TCP FTP flow to produce .tr events
set ns [new Simulator]
# Expect first argument to be trace filename; default if missing
set tracefile_name [expr {[llength $argv] > 0 ? [lindex $argv 0] : "results/trace_minq.tr"}]
set tracefile [open $tracefile_name w]

# Topology
set topo [new Topography]
$topo load_flatgrid 1000 1000

# Create God for routing tables (required by some routing modules)
create-god 5

# Create 5 nodes
for {set i 0} {$i < 5} {incr i} {
    set node($i) [$ns node]
}

# Place nodes
$node(0) set X_ 100; $node(0) set Y_ 200
$node(1) set X_ 300; $node(1) set Y_ 200
$node(2) set X_ 500; $node(2) set Y_ 200
$node(3) set X_ 700; $node(3) set Y_ 200
$node(4) set X_ 900; $node(4) set Y_ 200

# Node config
$ns node-config -adhocRouting AODV -macType Mac/802_11 -propType Propagation/TwoRayGround \
                 -phyType Phy/WirelessPhy -channel [new Channel/WirelessChannel] \
                 -topoInstance $topo -agentTrace ON -routerTrace ON -macTrace OFF

# Install TCP on node0 -> node4
set tcp [new Agent/TCP/Newreno]
set sink [new Agent/TCPSink]
$ns attach-agent $node(0) $tcp
$ns attach-agent $node(4) $sink
$ns connect $tcp $sink
set ftp [new Application/FTP]
$ftp attach-agent $tcp

# Start FTP
$ns at 0.5 "$ftp start"
$ns at 5.0 "$ftp stop"

proc finish {} {
    global ns tracefile
    $ns flush-trace
    close $tracefile
    exit 0
}

$ns at 6.0 "finish"
# Enable tracing after agents are attached to ensure events are captured
$ns trace-all $tracefile
$ns run

