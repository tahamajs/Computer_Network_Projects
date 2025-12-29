# ======================================================================
# Computer Networks - Project Phase 2
# TCP-Friendly UDP (TFRC-like) Implementation (Tcl level)
# This script implements a simple AIMD-based rate controller for a UDP CBR
# application to make it behave in a TCP-friendly manner when sharing a
# bottleneck with a TCP flow. The implementation is intentionally simple
# and educational: it runs entirely in Tcl inside NS-2 and logs data for
# offline analysis and plotting.
# ======================================================================

# --------------------
# Configuration
# --------------------
# Scenario selection:
# 0 = TCP_ONLY (baseline), 1 = TCP + Uncontrolled UDP, 2 = TCP + Controlled UDP
set SCENARIO 2

# Simulation duration (seconds)
set val(stop) 20.0

# --------------------
# Initialization
# --------------------
set ns [new Simulator]

# Open main trace and NAM files (for optional visualization)
set f [open out.tr w]
$ns trace-all $f
set namf [open out.nam w]
$ns namtrace-all $namf

# Open detailed log files used by plotting scripts (kept human-readable)
set data_f [open throughput_data.txt w]
set rate_log [open udp_rate_log.txt w]
set tcp_cwnd_log [open tcp_cwnd_log.txt w]
set queue_log [open queue_occupancy.txt w]

# --------------------
# Topology: Dumbbell
# n0 (TCP sender) -- R1 -- R2 -- n3 (TCP sink)
# n1 (UDP sender)  --/           \-- n4 (UDP sink / LossMonitor)
# --------------------
set n0 [$ns node]
set n1 [$ns node]
set r1 [$ns node]
set r2 [$ns node]
set n3 [$ns node]
set n4 [$ns node]

# NAM color hints for readability
$ns color 1 Blue   ;# TCP
$ns color 2 Red    ;# UDP

# Access links: higher capacity and short delay
$ns duplex-link $n0 $r1 10Mb 2ms DropTail
$ns duplex-link $n1 $r1 10Mb 2ms DropTail
$ns duplex-link $r2 $n3 10Mb 2ms DropTail
$ns duplex-link $r2 $n4 10Mb 2ms DropTail

# Shared bottleneck (small capacity and larger propagation delay)
$ns duplex-link $r1 $r2 2Mb 20ms DropTail
$ns queue-limit $r1 $r2 20

# Layout hints for NAM
$ns duplex-link-op $n0 $r1 orient right-down
$ns duplex-link-op $n1 $r1 orient right-up
$ns duplex-link-op $r1 $r2 orient right
$ns duplex-link-op $r2 $n3 orient right-up
$ns duplex-link-op $r2 $n4 orient right-down

# --------------------
# Flow 1: TCP (standard TCP agent + FTP app)
# --------------------
set tcp [new Agent/TCP]
$tcp set class_ 1
$ns attach-agent $n0 $tcp
set sink [new Agent/TCPSink]
$ns attach-agent $n3 $sink
$ns connect $tcp $sink

set ftp [new Application/FTP]
$ftp attach-agent $tcp
$ftp set type_ FTP

# --------------------
# Flow 2: UDP (CBR application). The UDP receiver is a LossMonitor which
# provides byte-count statistics used by the UDP rate controller as feedback.
# --------------------
set udp [new Agent/UDP]
$udp set class_ 2
$ns attach-agent $n1 $udp

set null [new Agent/LossMonitor]
$ns attach-agent $n4 $null
$ns connect $udp $null

set cbr [new Application/Traffic/CBR]
$cbr attach-agent $udp
$cbr set packetSize_ 1000
# Initial rate expressed using NS-2 rate syntax; we also store a numeric
# copy (in bps) used by the control loop.
set initial_rate 1.5Mb
$cbr set rate_ $initial_rate
$cbr set random_ false

# --------------------
# TFRC-like Rate Controller (AIMD style)
# --------------------
# Units and timing:
# - current_rate stored in bits-per-second (float)
# - check_interval in seconds (0.1 -> 100 ms)
set current_rate 1500000.0 ;# bits per second (1.5 Mbps)
set check_interval 0.1     ;# seconds
set last_bytes 0

proc tcp_friendly_behavior {} {
    # Control iteration executed periodically via $ns at
    global ns cbr null current_rate check_interval last_bytes rate_log tcp_cwnd_log queue_log tcp udp

    # Current simulation time (seconds)
    set now [$ns now]

    # --- Feedback: compute received bytes since last check ---
    # LossMonitor provides a `bytes_` counter (total bytes received at receiver).
    set bytes_total [$null set bytes_]
    set new_bytes [expr $bytes_total - $last_bytes]
    set last_bytes $bytes_total

    # Compute received throughput (bits per second)
    set throughput [expr ($new_bytes * 8.0) / $check_interval]

    # AIMD decision: compare measured throughput to current sending rate.
    # If received throughput is significantly lower than sending rate (90% here),
    # treat it as a congestion signal and apply multiplicative decrease.
    set old_rate $current_rate
    set action "INCREASE"

    if { $throughput < [expr $current_rate * 0.90] && $current_rate > 100000 } {
        # Congestion detected -> multiplicative decrease (back off)
        set current_rate [expr $current_rate * 0.85]
        set action "DECREASE"
        puts "Time: $now | Event: LOSS DETECTED | Action: $action | New Rate: [expr $current_rate/1000000.0] Mbps"
    } else {
        # No congestion -> additive increase (small proportional increase)
        set current_rate [expr $current_rate + (0.01 * $current_rate)]
        set action "INCREASE"
    }

    # Apply the updated rate to the CBR source (CBR agent expects an NS-2
    # rate string; we set numeric value directly which NS-2 accepts)
    $cbr set rate_ $current_rate

    # Log the decision and measurements for offline plotting/analysis
    puts $rate_log "$now $old_rate [expr $current_rate/1000000.0] $throughput [expr $throughput/1000000.0] $action"

    # Schedule next control check
    $ns at [expr $now + $check_interval] "tcp_friendly_behavior"
}

# --------------------
# Recording procedure: collect TCP cwnd and queue occupancy at fine granularity
# This data is used to generate time-series plots of cwnd and queue size.
# --------------------
proc record {} {
    global ns tcp null data_f tcp_cwnd_log queue_log r1 r2 SCENARIO current_rate
    set ns [Simulator instance]
    set time 0.1  ;# recording interval (seconds)
    set now [$ns now]

    # Read TCP congestion window if the TCP agent exposes it (use catch to avoid crashes)
    set tcp_cwnd 0
    catch {set tcp_cwnd [$tcp set cwnd_]}

    # Read queue occupancy on the bottleneck (safe with catch in case object missing)
    set queue_size 0
    catch {set queue_size [[$ns link $r1 $r2] queue-size]}

    # Write logs used by plotting scripts
    puts $tcp_cwnd_log "$now $tcp_cwnd"
    puts $queue_log "$now $queue_size"

    # For the controlled scenario, also write a regular heartbeat entry to the rate log
    if { $SCENARIO == 2 } {
        global rate_log
        puts $rate_log "$now [expr $current_rate/1000000.0] [expr $current_rate/1000000.0] 0 0 STEADY"
    }

    # Schedule next recording
    $ns at [expr $now + $time] "record"
}

# --------------------
# Simulation schedule: start flows and control loop
# --------------------
$ns at 0.0 "record"
$ns at 1.0 "$ftp start"

if { $SCENARIO != 0 } {
    $ns at 1.0 "$cbr start"
}

if { $SCENARIO == 0 } {
    puts "Starting Simulation in TCP_ONLY (Baseline) Mode..."
} elseif { $SCENARIO == 1 } {
    puts "Starting Simulation in TCP + UNCONTROLLED UDP Mode..."
} elseif { $SCENARIO == 2 } {
    puts "Starting Simulation in TCP + CONTROLLED (TCP-Friendly) UDP Mode..."
    # Start control loop shortly after CBR begins
    $ns at 1.1 "tcp_friendly_behavior"
}

$ns at $val(stop) "$ftp stop"
if { $SCENARIO != 0 } {
    $ns at $val(stop) "$cbr stop"
}
$ns at $val(stop) "finish"

proc finish {} {
    global ns f namf data_f rate_log tcp_cwnd_log queue_log SCENARIO
    $ns flush-trace
    close $f
    close $namf
    close $data_f

    # Close optional logs (use catch to be robust)
    catch { close $rate_log }
    catch { close $tcp_cwnd_log }
    catch { close $queue_log }

    puts "Simulation finished."
    # Optionally run NAM visually (disabled by default)
    # exec nam out.nam &
    exit 0
}

$ns run
