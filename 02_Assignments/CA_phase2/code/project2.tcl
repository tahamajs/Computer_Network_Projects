# ======================================================================
# Computer Networks - Project Phase 2
# Problem 1: TCP-Friendly UDP (TFRC-like) Implementation
# ======================================================================

# --- CONFIGURATION ---
# Scenario selection:
# 0 = TCP_ONLY (baseline), 1 = TCP + Uncontrolled UDP, 2 = TCP + Controlled UDP
set SCENARIO 2 

# Simulation time
set val(stop) 20.0

# --- INITIALIZATION ---
set ns [new Simulator]

# Open trace files
set f [open out.tr w]
$ns trace-all $f
set namf [open out.nam w]
$ns namtrace-all $namf

# Open files for recording detailed data (for plotting and analysis)
set data_f [open throughput_data.txt w]
set rate_log [open udp_rate_log.txt w]
set tcp_cwnd_log [open tcp_cwnd_log.txt w]
set queue_log [open queue_occupancy.txt w]

# --- TOPOLOGY DEFINITION ---
# Dumbbell Topology:
# n0(TCP) --\           /-- n3(Sink)
#            R1 ----- R2
# n1(UDP) --/           \-- n4(Null/LossMonitor)

set n0 [$ns node]
set n1 [$ns node]
set r1 [$ns node]
set r2 [$ns node]
set n3 [$ns node]
set n4 [$ns node]

# Colors for NAM
$ns color 1 Blue  ;# TCP
$ns color 2 Red   ;# UDP

# Links
# Access links (10Mbps, 2ms)
$ns duplex-link $n0 $r1 10Mb 2ms DropTail
$ns duplex-link $n1 $r1 10Mb 2ms DropTail
$ns duplex-link $r2 $n3 10Mb 2ms DropTail
$ns duplex-link $r2 $n4 10Mb 2ms DropTail

# SHARED BOTTLENECK LINK (2Mbps, 20ms)
# We use a small queue to force drops earlier
$ns duplex-link $r1 $r2 2Mb 20ms DropTail
$ns queue-limit $r1 $r2 20

# Orientation for NAM
$ns duplex-link-op $n0 $r1 orient right-down
$ns duplex-link-op $n1 $r1 orient right-up
$ns duplex-link-op $r1 $r2 orient right
$ns duplex-link-op $r2 $n3 orient right-up
$ns duplex-link-op $r2 $n4 orient right-down

# --- TRAFFIC FLOW 1: TCP (Baseline) ---
set tcp [new Agent/TCP]
$tcp set class_ 1
$ns attach-agent $n0 $tcp
set sink [new Agent/TCPSink]
$ns attach-agent $n3 $sink
$ns connect $tcp $sink

set ftp [new Application/FTP]
$ftp attach-agent $tcp
$ftp set type_ FTP

# --- TRAFFIC FLOW 2: UDP (Variable Rate) ---
set udp [new Agent/UDP]
$udp set class_ 2
$ns attach-agent $n1 $udp

# We use LossMonitor at receiver to count bytes received (needed for feedback loop)
set null [new Agent/LossMonitor] 
$ns attach-agent $n4 $null
$ns connect $udp $null

set cbr [new Application/Traffic/CBR]
$cbr attach-agent $udp
$cbr set packetSize_ 1000
# Initial Rate: 1.5Mbps (High enough to compete with TCP immediately)
set initial_rate 1.5Mb
$cbr set rate_ $initial_rate
$cbr set random_ false

# --- RATE CONTROL ALGORITHM (TFRC-LIKE) ---

# Variables for control loop
set current_rate 1500000.0 ;# stored in bits per second
set check_interval 0.1     ;# Check every 100ms (Approx RTT)
set last_bytes 0

proc tcp_friendly_behavior {} {
    global ns cbr null current_rate check_interval last_bytes rate_log tcp_cwnd_log queue_log tcp udp

    # Get current time
    set now [$ns now]

    # 1. Calculate Received Throughput (Feedback from Receiver)
    set bytes_total [$null set bytes_]
    set new_bytes [expr $bytes_total - $last_bytes]
    set last_bytes $bytes_total

    # Throughput in bits per second
    set throughput [expr ($new_bytes * 8.0) / $check_interval]

    # 2. Compare Sent Rate vs Received Throughput to detect Loss
    # If Received < (Sent * 0.9), we assume congestion/loss occurred on the path.

    set old_rate $current_rate
    set action "INCREASE"

    if { $throughput < [expr $current_rate * 0.90] && $current_rate > 100000 } {
        # --- CONGESTION DETECTED ---
        # Multiplicative Decrease: Rate = Rate * 0.85
        set current_rate [expr $current_rate * 0.85]
        set action "DECREASE"
        puts "Time: $now | Event: LOSS DETECTED | Action: $action | New Rate: [expr $current_rate/1000000.0] Mbps"
    } else {
        # --- NO CONGESTION ---
        # Additive Increase (Approx): Rate = Rate + (0.01 * Rate)
        # This increases by 1% every RTT
        set current_rate [expr $current_rate + (0.01 * $current_rate)]
        set action "INCREASE"
    }

    # 3. Apply new rate to CBR agent
    $cbr set rate_ $current_rate

    # 4. Log detailed data for visualization
    puts $rate_log "$now $old_rate [expr $current_rate/1000000.0] $throughput [expr $throughput/1000000.0] $action"

    # 5. Schedule next check
    $ns at [expr $now + $check_interval] "tcp_friendly_behavior"
}

# --- RECORDING PROCEDURE (For plotting) ---
proc record {} {
    global ns tcp null data_f tcp_cwnd_log queue_log r1 r2 SCENARIO current_rate
    set ns [Simulator instance]
    set time 0.1  ;# Record more frequently for detailed plots
    set now [$ns now]

    # Get TCP congestion window (if available)
    set tcp_cwnd 0
    catch {set tcp_cwnd [$tcp set cwnd_]}

    # Get queue occupancy for the bottleneck link
    set queue_size 0
    catch {set queue_size [[$ns link $r1 $r2] queue-size]}

    # Log data
    puts $tcp_cwnd_log "$now $tcp_cwnd"
    puts $queue_log "$now $queue_size"

    # For controlled UDP scenario, also log rate changes (already done in tcp_friendly_behavior)
    if { $SCENARIO == 2 } {
        global rate_log
        # Log current rate even when no change occurs
        puts $rate_log "$now [expr $current_rate/1000000.0] [expr $current_rate/1000000.0] 0 0 STEADY"
    }

    $ns at [expr $now + $time] "record"
}

# --- SCHEDULE EVENTS ---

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

    # Close additional log files
    # Close rate log (opened always at start)
    catch { close $rate_log }
    close $tcp_cwnd_log
    close $queue_log

    puts "Simulation finished. Running NAM..."
    # exec nam out.nam &
    exit 0
}

$ns run
