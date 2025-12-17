# NS-2 TCP Tahoe/Reno/Vegas comparison on the given dumbbell topology.
# Usage example:
#   ns tcp_dumbbell.tcl -proto Reno -run 1 -seed 1001 \
#      -trace results/Reno/run1.tr -summary results/Reno/run1.txt
#
# Required metrics are emitted to the trace file for offline parsing.
# A light-weight summary with sampled RTTs and throughput is also written
# if -summary is provided.

# ----------------------------
# Default options
# ----------------------------
set opt(proto)                 "Reno"
set opt(simtime)               1000.0    ;# seconds
set opt(seed)                  1
set opt(tracefile)             "trace.tr"
set opt(namfile)               ""
set opt(summaryfile)           ""
set opt(pkt_size)              1000      ;# bytes (payload)
set opt(ttl)                   64
set opt(queue_limit)           10        ;# packets on router queues
set opt(queuefile)             ""
set opt(queue_sample_interval) 0.1

set opt(core_bw)               "100Kb"
set opt(core_delay)            "1ms"
set opt(access_bw)             "100Mb"
set opt(delay_src1)            "5ms"
set opt(delay_dst5)            "5ms"
set opt(var_delay_min_ms)      5.0       ;# for links 2->R1 and R2->6
set opt(var_delay_max_ms)      25.0
set opt(rtt_sample_interval)   0.5
set opt(rtt_logfile)           ""

# ----------------------------
# Helpers
# ----------------------------
proc usage {} {
    global argv0
    puts "Usage: ns $argv0 -proto <Tahoe|Reno|Vegas> -run <id> -seed <int> \\"
    puts "          -trace <trace.tr> -nam <trace.nam> -summary <summary.txt>"
    puts "Optional: -simtime <seconds> -varMin <ms> -varMax <ms>"
    exit 1
}

proc parse-args {} {
    global argc argv opt
    for {set i 0} {$i < $argc} {incr i} {
        set flag [lindex $argv $i]
        switch -- $flag {
            -proto    { incr i; set opt(proto)   [string totitle [lindex $argv $i]] }
            -run      { incr i; set opt(run)     [lindex $argv $i] }
            -seed     { incr i; set opt(seed)    [lindex $argv $i] }
            -trace    { incr i; set opt(tracefile)   [lindex $argv $i] }
            -nam      { incr i; set opt(namfile)     [lindex $argv $i] }
            -summary  { incr i; set opt(summaryfile) [lindex $argv $i] }
            -simtime  { incr i; set opt(simtime) [lindex $argv $i] }
            -varMin   { incr i; set opt(var_delay_min_ms) [lindex $argv $i] }
            -varMax   { incr i; set opt(var_delay_max_ms) [lindex $argv $i] }
            -queuefile { incr i; set opt(queuefile) [lindex $argv $i] }
            -queueSample { incr i; set opt(queue_sample_interval) [lindex $argv $i] }
            default   {
                puts "Unknown arg: $flag"
                usage
            }
        }
    }
    if {![info exists opt(run)]} { set opt(run) 0 }
    if {[lsearch {Tahoe Reno Vegas} $opt(proto)] == -1} {
        puts "Unsupported -proto '$opt(proto)'. Use Tahoe, Reno or Vegas."
        usage
    }
}

proc random-delay-ms {min_ms max_ms} {
    if {$max_ms < $min_ms} {
        error "varDelay max_ms must be >= min_ms"
    }
    set r [expr {$min_ms + (double($max_ms - $min_ms)) * rand()}]
    return [format "%.3fms" $r]
}

proc get_tcp_var {tcp var fallback} {
    if {[catch {$tcp set $var} value]} {
        return $fallback
    }
    return $value
}

# ----------------------------
# Simulation configuration
# ----------------------------
parse-args

# Seed RNG; allow "rand" as a sentinel for clock-based seeding.
if {$opt(seed) eq "rand"} {
    set opt(seed) [clock seconds]
}
ns-random $opt(seed)

# Pick random variable delays for the two variable-delay access links.
set opt(delay_src2) [random-delay-ms $opt(var_delay_min_ms) $opt(var_delay_max_ms)]
set opt(delay_dst6) [random-delay-ms $opt(var_delay_min_ms) $opt(var_delay_max_ms)]

# Instantiate simulator before touching protocol classes (ensures OTcl is loaded).
set ns [new Simulator]

# Harmonize TCP packet size across variants.
Agent/TCP set packetSize_ $opt(pkt_size)
Agent/TCP/Reno set packetSize_ $opt(pkt_size)
Agent/TCP/Vegas set packetSize_ $opt(pkt_size)
Agent set ttl_ $opt(ttl)

# ns-2 uses Agent/TCP for Tahoe (no Agent/TCP/Tahoe class).
set opt(tcpClass) "Agent/TCP"
if {$opt(proto) ne "Tahoe"} {
    set opt(tcpClass) "Agent/TCP/$opt(proto)"
}

# Tracing
set tracefd [open $opt(tracefile) w]
$ns trace-all $tracefd
if {$opt(namfile) ne ""} {
    set namfd [open $opt(namfile) w]
    $ns namtrace-all $namfd
}

# Optional queue sampling for the core link (R1->R2)
if {$opt(queuefile) ne ""} {
    set queuefd [open $opt(queuefile) w]
}

# Optional RTT log; defaults to "<summaryfile>.rtt" when summaryfile is set.
if {$opt(summaryfile) ne "" && $opt(rtt_logfile) eq ""} {
    set opt(rtt_logfile) "$opt(summaryfile).rtt"
}
if {$opt(rtt_logfile) ne ""} {
    set rttfd [open $opt(rtt_logfile) w]
}

# Nodes
# Create a dummy node first so that node IDs align with the assignment figure:
# n1=1, n2=2, r1=3, r2=4, n5=5, n6=6 (ns assigns IDs from 0 in creation order).
set n0 [$ns node]
set n1 [$ns node]
set n2 [$ns node]
set r1 [$ns node]
set r2 [$ns node]
set n5 [$ns node]
set n6 [$ns node]

# Links per provided topology
$ns duplex-link $n1 $r1 $opt(access_bw) $opt(delay_src1) DropTail
$ns duplex-link $n2 $r1 $opt(access_bw) $opt(delay_src2) DropTail
$ns duplex-link $r1 $r2 $opt(core_bw)   $opt(core_delay) DropTail
$ns duplex-link $r2 $n5 $opt(access_bw) $opt(delay_dst5) DropTail
$ns duplex-link $r2 $n6 $opt(access_bw) $opt(delay_dst6) DropTail

# Queue monitor for core link (R1->R2) (provides pkts_ and pdrops_).
if {[info exists queuefd]} {
    set qmon [$ns monitor-queue $r1 $r2 "" $opt(queue_sample_interval)]
}

# Enforce queue limits on router-facing links
foreach {a b} [list \
    $r1 $r2 $r2 $r1 \
    $r1 $n1 $r1 $n2 \
    $r2 $n5 $r2 $n6] {
    $ns queue-limit $a $b $opt(queue_limit)
}

# TCP flows
set tcp1 [new $opt(tcpClass)]
$tcp1 set fid_ 1
$tcp1 set class_ 1
$tcp1 set packetSize_ $opt(pkt_size)
set sink1 [new Agent/TCPSink]
$sink1 set fid_ 1
$ns attach-agent $n1 $tcp1
$ns attach-agent $n5 $sink1
$ns connect $tcp1 $sink1
set ftp1 [new Application/FTP]
$ftp1 attach-agent $tcp1

set tcp2 [new $opt(tcpClass)]
$tcp2 set fid_ 2
$tcp2 set class_ 2
$tcp2 set packetSize_ $opt(pkt_size)
set sink2 [new Agent/TCPSink]
$sink2 set fid_ 2
$ns attach-agent $n2 $tcp2
$ns attach-agent $n6 $sink2
$ns connect $tcp2 $sink2
set ftp2 [new Application/FTP]
$ftp2 attach-agent $tcp2

# RTT sampling helpers
array set rtt_sum {1 0.0 2 0.0}
array set rtt_count {1 0 2 0}

proc sample_rtt {} {
    global ns tcp1 tcp2 rtt_sum rtt_count opt rttfd
    set rtt1 [$tcp1 set srtt_]
    set rtt2 [$tcp2 set srtt_]
    set rtt_sum(1) [expr {$rtt_sum(1) + $rtt1}]
    set rtt_sum(2) [expr {$rtt_sum(2) + $rtt2}]
    set rtt_count(1) [expr {$rtt_count(1) + 1}]
    if {[info exists rttfd]} {
        puts $rttfd "[format %.3f [$ns now]] $rtt1 $rtt2"
    }
    $ns at [expr {[$ns now] + $opt(rtt_sample_interval)}] "sample_rtt"
}

proc sample_queue {} {
    global ns opt queuefd qmon
    if {![info exists queuefd]} {
        return
    }
    set qlen [$qmon set pkts_]
    set drops [$qmon set pdrops_]
    puts $queuefd "[format %.3f [$ns now]] $qlen $drops"
    $ns at [expr {[$ns now] + $opt(queue_sample_interval)}] "sample_queue"
}

# Finish / summary
proc finish {} {
    global ns tracefd namfd opt sink1 sink2 rtt_sum rtt_count tcp1 tcp2 queuefd rttfd
    $ns flush-trace
    close $tracefd
    if {[info exists namfd]} { close $namfd }
    if {[info exists queuefd]} { close $queuefd }
    if {[info exists rttfd]} { close $rttfd }

    if {$opt(summaryfile) ne ""} {
        set sf [open $opt(summaryfile) w]
        set dur $opt(simtime)
        set thr1 [expr {8.0 * [$sink1 set bytes_] / $dur}]
        set thr2 [expr {8.0 * [$sink2 set bytes_] / $dur}]
        set rtt1 [expr {$rtt_count(1) > 0 ? $rtt_sum(1)/$rtt_count(1) : 0.0}]
        set rtt2 [expr {$rtt_count(2) > 0 ? $rtt_sum(2)/$rtt_count(2) : 0.0}]
        puts $sf "# TCP $opt(proto) run $opt(run)"
        puts $sf "# seed=$opt(seed) varDelay(2->r1)=$opt(delay_src2) varDelay(r2->6)=$opt(delay_dst6)"
        puts $sf "throughput_bps_flow1 $thr1"
        puts $sf "throughput_bps_flow2 $thr2"
        puts $sf "srtt_flow1 $rtt1"
        puts $sf "srtt_flow2 $rtt2"
        # Document TCP window-related defaults (best-effort; uses tcp1 as representative).
        puts $sf "tcp_window_window_ [get_tcp_var $tcp1 window_ n/a]"
        puts $sf "tcp_window_windowInit_ [get_tcp_var $tcp1 windowInit_ n/a]"
        puts $sf "tcp_window_ssthresh_ [get_tcp_var $tcp1 ssthresh_ n/a]"
        puts $sf "tcp_window_maxcwnd_ [get_tcp_var $tcp1 maxcwnd_ n/a]"
        close $sf
    }
    exit 0
}

# Kick off simulation
puts "Running TCP $opt(proto) run $opt(run) seed=$opt(seed) delay2=$opt(delay_src2) delay6=$opt(delay_dst6)"
$ns at 0.0 "sample_rtt"
$ns at 0.0 "sample_queue"
$ns at 0.1 "$ftp1 start"
$ns at 0.1 "$ftp2 start"
$ns at $opt(simtime) "$ftp1 stop"
$ns at $opt(simtime) "$ftp2 stop"
$ns at $opt(simtime) "finish"
$ns run
