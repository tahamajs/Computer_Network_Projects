# ======================================================================
# Computer Networks - Project Phase 2
# TCP-Friendly UDP (TFRC-like) Implementation
# Corrected Version: Uses LossMonitor 'nlost_' for packet loss detection.
# ======================================================================

# --------------------
# Configuration
# --------------------
# 0 = TCP_ONLY (Baseline)
# 1 = TCP + Uncontrolled UDP
# 2 = TCP + Controlled UDP (TCP-Friendly)
set SCENARIO 2

# Simulation duration
set val(stop) 1000.0
# Set SHORT_RUN to 1 for fast smoke tests (20s), 0 for full runs (1000s)
set SHORT_RUN 1
if { $SHORT_RUN } { set val(stop) 20.0 }

# --------------------
# Initialization
# --------------------
set ns [new Simulator]

# Trace files
set f [open out.tr w]
$ns trace-all $f
set namf [open out.nam w]
$ns namtrace-all $namf

# Log files for plotting
set rate_log [open udp_rate_log.txt w]
set tcp_cwnd_log [open tcp_cwnd_log.txt w]
set queue_log [open queue_occupancy.txt w]

# --------------------
# Topology: Dumbbell
# --------------------
set n0 [$ns node]
set n1 [$ns node]
set r1 [$ns node]
set r2 [$ns node]
set n3 [$ns node]
set n4 [$ns node]

$ns color 1 Blue   ;# TCP
$ns color 2 Red    ;# UDP

# Access Links (High BW, Low Delay)
$ns duplex-link $n0 $r1 10Mb 2ms DropTail
$ns duplex-link $n1 $r1 10Mb 2ms DropTail
$ns duplex-link $r2 $n3 10Mb 2ms DropTail
$ns duplex-link $r2 $n4 10Mb 2ms DropTail

# Shared Bottleneck Link (Low BW, High Delay)
# Capacity: 2Mb, Delay: 20ms
$ns duplex-link $r1 $r2 2Mb 20ms DropTail
$ns queue-limit $r1 $r2 20

# NAM Layout
$ns duplex-link-op $n0 $r1 orient right-down
$ns duplex-link-op $n1 $r1 orient right-up
$ns duplex-link-op $r1 $r2 orient right
$ns duplex-link-op $r2 $n3 orient right-up
$ns duplex-link-op $r2 $n4 orient right-down
$ns duplex-link-op $r1 $r2 queuePos 0.5

# --------------------
# Flow 1: TCP (Sender n0 -> Sink n3)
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
# Flow 2: UDP (Sender n1 -> LossMonitor n4)
# --------------------
set udp [new Agent/UDP]
$udp set class_ 2
$ns attach-agent $n1 $udp

# Use LossMonitor to detect packet loss accurately
set null [new Agent/LossMonitor]
$ns attach-agent $n4 $null
$ns connect $udp $null

set cbr [new Application/Traffic/CBR]
$cbr attach-agent $udp
$cbr set packetSize_ 1000
# Use numeric bit-rate in bps (1500000 = 1.5 Mbps)
set initial_rate 1500000.0
$cbr set rate_ $initial_rate
$cbr set random_ false

# --------------------
# Control Variables
# --------------------
set current_rate 1500000.0 ;# Initial rate in bps
set check_interval 0.1     ;# Control loop interval (100ms)
set last_bytes 0
set last_lost 0            ;# <<< جدید: برای ذخیره تعداد گم شده‌های قبلی
# Queue probe helpers
set queue_nonzero_flag 0   ;# set to 1 after we first observe a non-zero queue (for debug)
set max_queue 0            ;# track maximum observed queue size (packets)

# --------------------
# TFRC-like Rate Controller Procedure
# --------------------
proc tcp_friendly_behavior {} {
    global ns cbr null current_rate check_interval last_bytes last_lost rate_log

    set now [$ns now]

    # 1. Get Statistics from LossMonitor
    set bytes_total [$null set bytes_]
    set nlost_total [$null set nlost_] ;# Total packets lost so far

    # Calculate changes since last check
    set new_bytes [expr $bytes_total - $last_bytes]
    set new_lost  [expr $nlost_total - $last_lost]

    # Update history
    set last_bytes $bytes_total
    set last_lost  $nlost_total

    # Calculate Throughput (for logging only)
    set throughput [expr ($new_bytes * 8.0) / $check_interval]

    # 2. Control Algorithm (Project Requirement)
    set old_rate $current_rate
    set action "MAINTAIN"

    if { $new_lost > 0 } {
        # --- Packet Loss Detected ---
        # Multiplicative Decrease: Rate = Rate * 0.85
        set current_rate [expr $current_rate * 0.85]
        set action "DECREASE_LOSS"

        # Safety floor (don't go below 10kbps)
        if { $current_rate < 10000.0 } { set current_rate 10000.0 }

    } else {
        # --- No Loss Detected ---
        # Additive Increase: Rate = Rate + (0.01 * Rate)
        # Note: (0.01 * Rate) is technically multiplicative increase in math terms,
        # but matches the project formula provided: "rate = rate + alpha; alpha = 0.01*rate"

        set increase_step [expr 0.01 * $current_rate]
        set current_rate [expr $current_rate + $increase_step]
        set action "INCREASE"

        # Safety cap (don't exceed physical link capacity significantly)
        # Bottleneck is 2Mb, capping at 2.5Mb allows some buffer pressure but prevents infinity.
        if { $current_rate > 2500000.0 } { set current_rate 2500000.0 }
    }

    # 3. Apply Rate
    $cbr set rate_ $current_rate

    # 4. Log Data: Time | OldRate(Mbps) | NewRate(Mbps) | Throughput(Mbps) | Action
    puts $rate_log "$now [expr $old_rate/1000000.0] [expr $current_rate/1000000.0] [expr $throughput/1000000.0] $action"

    # 5. Schedule Next Run
    $ns at [expr $now + $check_interval] "tcp_friendly_behavior"
}

# --------------------
# Data Recording Procedure (CWND & Queue)
# --------------------
proc record {} {
    global ns tcp r1 r2 tcp_cwnd_log queue_log queue_nonzero_flag max_queue
    set time 0.1
    set now [$ns now]

    # Get TCP CWND
    set tcp_cwnd 0
    catch {set tcp_cwnd [$tcp set cwnd_]}

    # Robust Queue Size retrieval with multiple fallbacks
    set queue_size 0
    catch {
        set link [$ns link $r1 $r2]
        # 1) Try direct accessor (some ns versions support this)
        if {[catch {set qs1 [$link queue-size]}]==0 && $qs1 > 0} {
            set queue_size $qs1
        } else {
            # 2) Try to fetch queue object and read known internal fields
            if {[catch {set queue_obj [$link queue]}]==0} {
                if {[catch {set qv [$queue_obj set q_]}]==0} {
                    set queue_size $qv
                } elseif {[catch {set qv [$queue_obj set q]}]==0} {
                    set queue_size $qv
                }
            }
        }
    }

    puts $tcp_cwnd_log "$now $tcp_cwnd"
    puts $queue_log "$now $queue_size"

    # Update maximum observed queue
    if { $queue_size > $max_queue } { set max_queue $queue_size }

    # One-time console confirmation to help debugging in smoke runs
    if { $queue_size > 0 && !$queue_nonzero_flag } {
        puts "[record] Queue non-zero observed at time $now s: size=$queue_size pkts"
        set queue_nonzero_flag 1
    }

    # Schedule next record; use same interval
    $ns at [expr $now + $time] "record"
}

# --------------------
# Simulation Schedule
# --------------------
$ns at 0.0 "record"
$ns at 1.0 "$ftp start"

if { $SCENARIO != 0 } {
    $ns at 1.0 "$cbr start"
}

if { $SCENARIO == 0 } {
    puts "--- Scenario 0: TCP Only ---"
} elseif { $SCENARIO == 1 } {
    puts "--- Scenario 1: TCP + Uncontrolled UDP ---"
} elseif { $SCENARIO == 2 } {
    puts "--- Scenario 2: TCP + Controlled TCP-Friendly UDP ---"
    # Start the control loop slightly after traffic starts
    $ns at 1.1 "tcp_friendly_behavior"
}

$ns at $val(stop) "finish"

proc finish {} {
    global ns f namf rate_log tcp_cwnd_log queue_log max_queue
    $ns flush-trace
    close $f
    close $namf
    close $rate_log
    close $tcp_cwnd_log
    close $queue_log

    puts "Done. Output files generated:"
    puts " - out.tr (Trace file)"
    puts " - udp_rate_log.txt (UDP Rate changes)"
    puts " - tcp_cwnd_log.txt (TCP Congestion Window)"
    puts " - queue_occupancy.txt (Bottleneck Queue Size)"
    puts "Max observed queue occupancy (packets): $max_queue"

    # exec nam out.nam &
    exit 0
}

$ns run
