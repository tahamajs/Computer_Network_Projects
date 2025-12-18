# AODV & Distance Vector Routing: Comprehensive Learning Guide

## Table of Contents

1. [Introduction to Mobile Ad-hoc Networks](#introduction)
2. [AODV Protocol Deep Dive](#aodv-protocol)
3. [Distance Vector Routing Fundamentals](#dv-routing)
4. [Performance Analysis Framework](#performance-analysis)
5. [Hands-on Experiments](#hands-on-experiments)
6. [Advanced Topics](#advanced-topics)
7. [Troubleshooting Guide](#troubleshooting)

## Introduction to Mobile Ad-hoc Networks <a name="introduction"></a>

### What is a MANET?

A **Mobile Ad-hoc Network (MANET)** is a wireless network that:

- Has no fixed infrastructure
- Nodes can move freely
- Nodes act as routers
- Dynamic topology changes frequently

### Key Challenges in MANETs

1. **Dynamic Topology**: Links break and form constantly
2. **Limited Bandwidth**: Wireless medium constraints
3. **Energy Constraints**: Battery-powered nodes
4. **Security Issues**: Open wireless medium
5. **Quality of Service**: Maintaining performance guarantees

## AODV Protocol Deep Dive <a name="aodv-protocol"></a>

### Protocol Overview

**Ad hoc On-Demand Distance Vector (AODV)** is a reactive routing protocol that:

- Discovers routes only when needed
- Uses sequence numbers to prevent routing loops
- Maintains active routes through periodic hello messages
- Handles route breaks with Route Error (RERR) messages

### Route Discovery Process

#### Step 1: Route Request (RREQ)

```
Source Node → Broadcast RREQ
RREQ Format: [src_ip, src_seq, dst_ip, dst_seq, hop_count, broadcast_id]
```

#### Step 2: Route Reply (RREP)

```
Intermediate/Destination Node → Unicast RREP
RREP Format: [src_ip, dst_ip, dst_seq, hop_count, lifetime]
```

#### Step 3: Route Maintenance

```
Hello Messages: Periodic beacons to detect link breaks
RERR Messages: Notify route breaks to active sources
```

### AODV Message Types

| Message Type | Purpose              | Direction |
| ------------ | -------------------- | --------- |
| RREQ         | Route Discovery      | Broadcast |
| RREP         | Route Reply          | Unicast   |
| RERR         | Route Error          | Unicast   |
| RREP-ACK     | Reply Acknowledgment | Unicast   |

### Sequence Number Management

```python
# AODV Sequence Number Rules
def update_sequence_number(node, received_seq):
    if received_seq > node.sequence_number:
        node.sequence_number = received_seq
        return True  # Valid update
    elif received_seq == node.sequence_number:
        return True  # Valid (equal)
    else:
        return False  # Stale information
```

## Distance Vector Routing Fundamentals <a name="dv-routing"></a>

### Basic Principle

Each node maintains a **distance vector** containing:

- Distance to all known destinations
- Next hop for each destination
- Last update timestamp

### Bellman-Ford Equation

```
D_x(y) = min { c(x,v) + D_v(y) } for all neighbors v of x
```

Where:

- `D_x(y)`: Distance from node x to destination y
- `c(x,v)`: Cost of link from x to neighbor v
- `D_v(y)`: Distance from neighbor v to destination y

### Convergence Process

```python
# Synchronous Distance Vector Update
def distance_vector_update(node):
    for neighbor in node.neighbors:
        # Send current distance vector to neighbor
        send_distance_vector(node.distance_vector, neighbor)

    # Receive updates from all neighbors
    for neighbor in node.neighbors:
        neighbor_vector = receive_distance_vector(neighbor)
        update_routes_from_neighbor(neighbor_vector, neighbor)
```

### Count-to-Infinity Problem

**Problem**: Routing loops cause distance to infinity

```
Node A → Node B → Node C → Node A (loop)
Distance keeps increasing: 1 → 2 → 3 → ∞
```

**Solutions**:

1. **Split Horizon**: Don't advertise routes back to sender
2. **Poison Reverse**: Advertise infinity to sender
3. **Hold-Down Timers**: Temporarily suppress route updates

### Split Horizon with Poison Reverse

```python
def get_advertisement(to_neighbor):
    advertisement = {}

    for destination, (distance, next_hop) in distance_table.items():
        if next_hop == to_neighbor:
            # Poison Reverse: Advertise infinity
            advertisement[destination] = INFINITY
        else:
            # Split Horizon: Don't advertise
            advertisement[destination] = distance

    return advertisement
```

## Performance Analysis Framework <a name="performance-analysis"></a>

### Key Performance Metrics

#### Packet Delivery Ratio (PDR)

```
PDR = (Packets Received / Packets Sent) × 100%
```

#### End-to-End Delay

```
Average Delay = Σ(packet_delays) / num_packets
Jitter = √[Σ(packet_delay_variations²) / (n-1)]
```

#### Routing Overhead

```
Normalized Routing Load = Routing Packets / Data Packets
Routing Efficiency = Data Bytes / (Data Bytes + Routing Bytes)
```

### Statistical Analysis Methods

#### Confidence Intervals

```python
def confidence_interval(data, confidence=0.95):
    mean = statistics.mean(data)
    std_err = statistics.stdev(data) / math.sqrt(len(data))
    margin = std_err * scipy.stats.t.ppf((1 + confidence) / 2, len(data) - 1)
    return mean - margin, mean + margin
```

#### Effect Size Calculation

```python
def cohen_d(group1, group2):
    mean1, mean2 = statistics.mean(group1), statistics.mean(group2)
    std1, std2 = statistics.stdev(group1), statistics.stdev(group2)
    pooled_std = math.sqrt(((len(group1)-1)*std1**2 + (len(group2)-1)*std2**2) /
                           (len(group1) + len(group2) - 2))
    return (mean1 - mean2) / pooled_std
```

## Hands-on Experiments <a name="hands-on-experiments"></a>

### Experiment 1: AODV Mobility Impact

```bash
# Run AODV simulation with different speeds
./run_aodv_experiment.py --speeds 0 5 10 20 --repetitions 3
```

**Expected Results**:

- PDR decreases exponentially with speed
- Delay increases linearly with speed
- Routing overhead increases significantly

### Experiment 2: DV Convergence Analysis

```bash
# Test DV algorithms on different topologies
./run_dv_experiment.py --topologies line star ring mesh --algorithms basic split_horizon poison_reverse
```

**Expected Results**:

- Different convergence times per topology
- Split horizon reduces routing updates
- Poison reverse prevents count-to-infinity

### Experiment 3: Comparative Protocol Analysis

```bash
# Compare AODV vs DSR vs OLSR
./protocol_comparison.py --protocols aodv dsr olsr --scenarios static mobile high_mobile
```

## Advanced Topics <a name="advanced-topics"></a>

### Cross-Layer Optimization

#### Transport Layer Interactions

- TCP congestion control in wireless environments
- UDP performance in lossy networks
- QoS-aware routing integration

#### Physical Layer Considerations

- Link quality metrics
- Power control mechanisms
- Interference-aware routing

### Security in MANET Routing

#### AODV Security Threats

1. **Black Hole Attack**: Malicious node drops packets
2. **Wormhole Attack**: Tunneling packets between distant nodes
3. **Rushing Attack**: Quick RREQ forwarding to disrupt discovery

#### Defense Mechanisms

```python
def detect_black_hole(node, suspicious_activity):
    # Monitor packet forwarding ratios
    forward_ratio = node.packets_forwarded / node.packets_received

    if forward_ratio < THRESHOLD:
        # Mark node as suspicious
        quarantine_node(node)
        # Broadcast alert to neighbors
        alert_neighbors(node, "BLACK_HOLE_SUSPECTED")
```

### Energy-Aware Routing

#### Energy Metrics

```
Residual Energy = Current Battery Level
Energy Consumption Rate = Power Used per Second
Network Lifetime = min(Node Lifetimes)
```

#### Energy-Aware AODV Modifications

```python
def select_route_energy_aware(routes, energy_threshold):
    # Filter routes by energy constraints
    viable_routes = [
        route for route in routes
        if all(node.energy > energy_threshold for node in route.path)
    ]

    if not viable_routes:
        return None

    # Select route with maximum minimum residual energy
    return max(viable_routes,
              key=lambda r: min(node.energy for node in r.path))
```

## Troubleshooting Guide <a name="troubleshooting"></a>

### Common AODV Issues

#### Problem: Poor PDR in High Mobility

**Symptoms**: PDR < 50%, frequent route breaks
**Solutions**:

1. Increase hello interval: `HELLO_INTERVAL = 2.0`
2. Reduce route timeout: `ROUTE_TIMEOUT = 5.0`
3. Enable local repair: `LOCAL_REPAIR = True`

#### Problem: High Routing Overhead

**Symptoms**: NRL > 0.5, network congestion
**Solutions**:

1. Increase route cache size
2. Implement route aggregation
3. Use expanding ring search

### Common DV Issues

#### Problem: Slow Convergence

**Symptoms**: Takes many iterations to converge
**Solutions**:

1. Enable triggered updates
2. Reduce update intervals
3. Use hold-down timers appropriately

#### Problem: Routing Loops

**Symptoms**: Count-to-infinity behavior
**Solutions**:

1. Always use split horizon
2. Enable poison reverse
3. Implement route poisoning

### Performance Tuning

#### AODV Optimization Checklist

- [ ] Hello interval matches mobility patterns
- [ ] Route cache size sufficient for network size
- [ ] RREQ rate limiting enabled
- [ ] Local repair mechanisms active
- [ ] Gratuitous RREP disabled in high density

#### DV Optimization Checklist

- [ ] Split horizon with poison reverse enabled
- [ ] Triggered updates active
- [ ] Hold-down timers configured
- [ ] Route aggregation implemented
- [ ] Convergence monitoring enabled

## Learning Exercises

### Exercise 1: AODV Route Discovery

**Task**: Manually trace AODV route discovery in a 5-node network
**Objective**: Understand RREQ/RREP propagation
**Tools**: Paper and pencil simulation

### Exercise 2: DV Convergence Analysis

**Task**: Calculate DV convergence steps for given topology
**Objective**: Understand Bellman-Ford iterations
**Tools**: Spreadsheet or Python script

### Exercise 3: Performance Trade-offs

**Task**: Analyze PDR vs Delay vs Overhead trade-offs
**Objective**: Understand network optimization challenges
**Tools**: Provided analysis framework

### Exercise 4: Protocol Comparison

**Task**: Compare AODV, DSR, and OLSR in different scenarios
**Objective**: Understand protocol selection criteria
**Tools**: Simulation framework

## Further Reading

### Key Papers

1. Perkins, C. E., & Royer, E. M. (1999). Ad-hoc on-demand distance vector routing
2. Johnson, D. B., et al. (2001). DSR: The dynamic source routing protocol
3. Clausen, T., & Jacquet, P. (2003). Optimized link state routing protocol

### Online Resources

- [MANET Working Group](https://www.ietf.org/html.charters/manet-charter.html)
- [NS-2 Documentation](https://www.isi.edu/nsnam/ns/)
- [Network Simulator Comparisons](https://www.nsnam.org/)

### Books

1. Toh, C. K. (2001). Ad Hoc Mobile Wireless Networks
2. Perkins, C. E. (2000). Ad Hoc Networking
3. Boukerche, A. (2005). Algorithms and Protocols for Wireless Ad Hoc Networks

---

_This learning guide provides comprehensive coverage of AODV and Distance Vector routing concepts, implementation details, and performance analysis techniques. Use it alongside the provided simulation framework for hands-on learning._
