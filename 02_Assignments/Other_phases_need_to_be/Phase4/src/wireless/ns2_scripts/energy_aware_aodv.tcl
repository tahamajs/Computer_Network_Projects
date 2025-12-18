# Phase 4: Energy-Aware AODV Simulation
# Usage: ns energy_aware_aodv.tcl

set ns [new Simulator]
set tracefile [open energy_aodv.tr w]
$ns trace-all $tracefile
set namfile [open energy_aodv.nam w]
$ns namtrace-all $namfile

# Energy trace file
set energy_file [open energy_trace.tr w]

set val(x) 1000
set val(y) 1000
set val(nn) 20  ;# 20 nodes

set topo [new Topography]
$topo load_flatgrid $val(x) $val(y)

# Create 20 nodes
for {set i 0} {$i < $val(nn)} {incr i} {
    set node_($i) [$ns node]
}

# Random positioning
for {set i 0} {$i < $val(nn)} {incr i} {
    set x [expr int(rand()*$val(x))]
    set y [expr int(rand()*$val(y))]
    $node_($i) set X_ $x
    $node_($i) set Y_ $y
    $node_($i) set Z_ 0.0
}

# Configure wireless with energy model
$ns node-config -adhocRouting AODV \
                -llType LL \
                -macType Mac/802_11 \
                -ifqType Queue/DropTail/PriQueue \
                -ifqLen 50 \
                -antType Antenna/OmniAntenna \
                -propType Propagation/TwoRayGround \
                -phyType Phy/WirelessPhy \
                -channel [new Channel/WirelessChannel] \
                -topoInstance $topo \
                -energyModel "EnergyModel" \
                -initialEnergy 100.0 \
                -rxPower 0.3 \
                -txPower 0.6 \
                -idlePower 0.05 \
                -sleepPower 0.001

# Create traffic: 5 TCP flows crossing the center
set num_flows 5
set sources {0 1 2 3 4}
set sinks {15 16 17 18 19}

for {set i 0} {$i < $num_flows} {incr i} {
    set src [lindex $sources $i]
    set dst [lindex $sinks $i]

    set tcp($i) [new Agent/TCP]
    set sink($i) [new Agent/TCPSink]
    $ns attach-agent $node_($src) $tcp($i)
    $ns attach-agent $node_($dst) $sink($i)
    $ns connect $tcp($i) $sink($i)

    set ftp($i) [new Application/FTP]
    $ftp($i) attach-agent $tcp($i)

    $ns at [expr {2.0 + $i}] "$ftp($i) start"
    $ns at 200.0 "$ftp($i) stop"
}

# Energy monitoring
proc monitor_energy {} {
    global ns node_ val(nn) energy_file
    set time [$ns now]
    puts $energy_file "$time"
    set alive_count 0
    for {set i 0} {$i < $val(nn)} {incr i} {
        set energy [[$node_($i) node-config] getEnergy]
        puts $energy_file "\t$i $energy"
        if {$energy > 0} {
            incr alive_count
        }
    }
    puts $energy_file "\tAlive: $alive_count"
    $ns at [expr {$time + 1}] "monitor_energy"
}

$ns at 0.0 "monitor_energy"

# Mobility: Random waypoint
for {set i 0} {$i < $val(nn)} {incr i} {
    set dest_x [expr int(rand()*$val(x))]
    set dest_y [expr int(rand()*$val(y))]
    set speed [expr 1 + rand()*10]  ;# 1-11 m/s
    $ns at 0.0 "$node_($i) setdest $dest_x $dest_y $speed"
}

proc finish {} {
    global ns tracefile namfile energy_file
    $ns flush-trace
    close $tracefile
    close $namfile
    close $energy_file
    puts "Energy-aware simulation completed"
    exit 0
}

$ns at 250.0 "finish"
$ns run