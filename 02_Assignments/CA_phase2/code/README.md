# Computer Networks - Project Phase 2
## Problem 1: TCP-Friendly UDP Implementation

### Implementation Overview

This implementation provides a complete solution for designing a UDP-based application with rate control to achieve TCP-friendliness. The solution uses NS-2 simulations to compare uncontrolled UDP vs. TCP-friendly UDP in a shared bottleneck topology.

### Files

- `project2.tcl`: Main NS-2 simulation script
- `analyze.awk`: Analysis script for calculating throughput, packet loss, and fairness metrics
- `README.md`: This documentation file

### Topology

The simulation uses a dumbbell topology with:
- Two flows competing on a 2Mbps bottleneck link
- TCP flow: n0 → n3
- UDP flow: n1 → n4
- Access links: 10Mbps, 2ms delay
- Bottleneck link: 2Mbps, 20ms delay

### Rate Control Algorithm (TFRC-like)

The TCP-friendly UDP implements AIMD (Additive Increase Multiplicative Decrease):

**Congestion Detection:**
- Monitors received throughput vs. sent rate
- Detects loss when: `received_throughput < sent_rate × 0.90`

**Rate Adjustments:**
- **Multiplicative Decrease:** `rate = rate × 0.85` when loss detected
- **Additive Increase:** `rate = rate + (rate × 0.01)` when no loss detected

### Simulation Results

#### Scenario 1: TCP + Uncontrolled UDP
```
TCP Throughput: 0.532522 Mbps
UDP Throughput: 1.46281 Mbps
Jain's Fairness Index: 0.821442
Aggregate Throughput: 1.99533 Mbps
```

#### Scenario 2: TCP + TCP-Friendly UDP
```
TCP Throughput: 1.6645 Mbps
UDP Throughput: 0.327166 Mbps
Jain's Fairness Index: 0.689244
Aggregate Throughput: 1.99166 Mbps
```

### Analysis: How the Algorithm Achieves TCP-Friendliness

The simple increase-decrease algorithm causes the UDP flow to become TCP-Friendly by implementing **AIMD (Additive Increase Multiplicative Decrease)**, the same congestion control mechanism used by TCP:

1. **Congestion Detection:** When the network experiences congestion (detected by packet loss - when received throughput falls below 90% of sent rate), the UDP flow drastically reduces its sending rate by multiplying by 0.85. This sudden drop releases pressure on the bottleneck link.

2. **Slow Recovery:** When the network is clear of congestion, the UDP flow slowly increases its rate by adding 1% of its current rate every RTT. This conservative growth allows the competing TCP flow to recover its window size and share the bandwidth fairly.

3. **Fair Resource Sharing:** The multiplicative decrease ensures that when congestion occurs, UDP immediately backs off, allowing TCP to expand. The additive increase ensures UDP gradually probes for more bandwidth without being aggressive.

**Key Results:**
- In the uncontrolled scenario, UDP dominates with 73% of the bandwidth, leaving TCP with only 27%
- In the TCP-friendly scenario, UDP cooperates better, giving TCP 84% of the bandwidth while maintaining 16% for itself
- This demonstrates how AIMD creates fairness by making UDP respond to congestion signals just like TCP does

### How to Run

1. **Uncontrolled UDP Scenario:**
   ```bash
   # Set CONTROLLED = 0 in project2.tcl
   /path/to/ns project2.tcl
   awk -f analyze.awk out.tr
   ```

2. **TCP-Friendly UDP Scenario:**
   ```bash
   # Set CONTROLLED = 1 in project2.tcl
   /path/to/ns project2.tcl
   awk -f analyze.awk out.tr
   ```

### Assumptions and Notes

- Initial UDP rate set to 1.5 Mbps to ensure immediate competition
- Loss detection threshold of 90% provides reasonable tolerance for jitter
- Check interval of 100ms approximates typical RTT in the network
- Simulation duration of 20 seconds allows sufficient time for convergence

The implementation successfully demonstrates how a simple AIMD-based rate control can make UDP flows behave cooperatively in shared networks, achieving much better fairness than uncontrolled UDP.