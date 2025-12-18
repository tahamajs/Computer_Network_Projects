# Assignment 3: Advanced Mobile Architectures & Distributed Control Planes (Extended)

Course: CS701: Network Systems & Infrastructure

Difficulty Level: Doctoral / Capstone

Estimated Workload: 40+ Hours

Prerequisites: Graph Algorithms (Dijkstra vs. Bellman-Ford), Stochastic Processes, C++17

Tools: NS-2.35, Awk, Gnuplot, C++ Compiler

---

## 1. Executive Summary

This project simulates the "hostile" environments of modern networking: energy-constrained sensor networks, high-interference wireless channels, and massive scale distributed routing. You will move beyond simple connectivity to optimizing for **Network Lifetime** and **Convergence Speed** .

**New Objectives:**

1. **MAC Layer Optimization:** Analyze the **Hidden Terminal Problem** and the trade-offs of the RTS/CTS handshake mechanism.
2. **Energy-Aware Routing:** Implement energy models in NS2 to simulate node death (battery depletion) and analyze how AODV copes with "dying" topologies.
3. **Algorithmic Contrast:** Implement a **Link State (OSPF-like)** routing daemon in C++ (using Dijkstra) to empirically compare convergence time against your Distance Vector (RIP-like) implementation from Part B.

---

## Part A: Wireless Transport & MAC Layer Dynamics (NS2)

### 1.1 The "Hidden Terminal" & RTS/CTS

Standard CSMA/CA (Carrier Sense Multiple Access) fails when Node A transmits to Node B, and Node C (hidden from A) also transmits to B, causing a collision at B.

#### Task A1: The RTS/CTS Threshold Sweep

Modify your `wireless_mobility.tcl`. You must enable/disable the Request-to-Send / Clear-to-Send (RTS/CTS) mechanism by manipulating the `RTSThreshold`.

- **Experiment 1 (Hidden Terminal):** Place 3 static nodes in a line: **$A \leftrightarrow B \leftrightarrow C$**. Ensure **$A$** and **$C$** cannot hear each other (distance **$> 250m$**). Have **$A$** and **$C$** both send UDP traffic to **$B$** simultaneously.
- **Measurement:** Measure the **Packet Delivery Ratio (PDR)** at Node B.
- **Requirement:** Run this with `RTSThreshold = 3000` (Disabled) and `RTSThreshold = 0` (Enabled).
- **Hypothesis Validation:** You must prove that enabling RTS/CTS increases PDR in this topology, despite the control overhead.

---

## Part B: Distance Vector Daemon (Refined)

_(Retain the Bellman-Ford tasks from the previous version, but add the following advanced constraint)_

#### Task B4: Route Flapping & Hold-Down Timers

Real networks suffer from "flapping" (a link goes up/down rapidly).

- **Requirement:** Implement a **Hold-Down Timer** in your C++ Router class.
- **Logic:** If a route to Destination **$D$** becomes unreachable (Cost = **$\infty$**), the router must enter a "Hold-Down" state for **$D$** for 3 update cycles. During this time, it **refuses** to accept new routes to **$D$** with higher metrics (preventing loops from old information).

---

## Part C: Energy-Constrained Ad-Hoc Networks (NS2)

### 3.1 Context: The "Green" Network

In Sensor Networks (WSN) or MANETs, nodes run on batteries. Routing protocols that pick the "shortest path" often deplete the batteries of central nodes, splitting the network in two (Network Partitioning).

### 3.2 Implementation Tasks

#### Task C1: The Energy Model

Modify your Tcl script to include the NS2 Energy Model.

**Tcl**

```
# Energy Model Parameters (Simulating standard AA batteries)
$ns node-config -energyModel "EnergyModel" \
                -initialEnergy 100.0 \
                -rxPower 0.3 \
                -txPower 0.6 \
                -idlePower 0.05 \
                -sleepPower 0.001
```

#### Task C2: The "Death" Simulation

- **Setup:** 20 Nodes, random motion.
- **Traffic:** 5 parallel TCP flows crossing the center of the map.
- **Observation:** As central nodes forward packets, their energy decreases. When Energy **$\le 0$**, the node dies (shuts down).
- **Metric:** Plot **Alive Nodes vs. Time** .
- **Hard Analysis:** Identify the exact moment the network becomes **Partitioned** (no path exists from Source to Sink). Does AODV generate massive routing overhead (RREQ floods) trying to find a path that no longer exists?

---

## Part D: Link State Routing Daemon (C++ - The Heavy Lifter)

### 4.1 Context and Theory

Distance Vector (Part B) is simple but slow to converge (Count-to-Infinity). **Link State (LS)** protocols (like OSPF) converge faster but require every router to have a full map of the network (Link State Database - LSDB).

**The Challenge:** You must implement a second routing engine in C++ based on **Dijkstra’s Algorithm** .

### 4.2 Implementation Tasks

#### Task D1: The Link State Packet (LSP)

Define a struct for the LSP. Unlike Distance Vector, this packet contains only the sender's _direct neighbors_ .

**C++**

```
struct LinkStatePacket {
    int router_id;
    int sequence_number; // Critical for versioning
    std::map<int, int> neighbors; // NeighborID -> Cost
};
```

#### Task D2: The Controlled Flood

Implement the flooding mechanism. When a Router receives an LSP:

1. **Check Sequence Number:** If the LSP is older than one I already have from that Router, ignore it.
2. **Update LSDB:** Store the new neighbor list for that Router.
3. **Re-flood:** Send this LSP to all my neighbors (except the one I got it from).

#### Task D3: Dijkstra’s Shortest Path First (SPF)

Implement `run_dijkstra()`.

- Input: The LSDB (Global view of the graph).
- Output: The `routing_table` (Next Hop for every destination).
- **Logic:** Use a `std::priority_queue` to find the shortest path from `self` to all other nodes.

#### Task D4: The "Head-to-Head" Battle

Create a simulation harness that runs **both** algorithms (Part B Distance Vector vs. Part D Link State) on the same 10-node ring topology.

- **Event:** Cut a link at **$T=10s$**.
- **Metric:** Measure **Wall-Clock Time** (in simulation steps) until all routers have the correct new path.
- **Expected Result:** Link State should converge in **$O(Diameter)$** steps, while Distance Vector takes **$O(N)$** (or longer depending on counting-to-infinity).

---

## 5. Master Grading Rubric (100 Points)

| **Section** | **Component**            | **Difficulty** | **Points** | **Description**                                                                           |
| ----------- | ------------------------ | -------------- | ---------- | ----------------------------------------------------------------------------------------- |
| **A (NS2)** | **Wireless MAC**         | Med            | 15         | Demonstrating PDR improvement using RTS/CTS in Hidden Terminal scenario.                  |
| **B (C++)** | **Distance Vector**      | High           | 20         | Correct Split-Horizon/Poison-Reverse and Hold-Down Timer logic.                           |
| **C (NS2)** | **Energy Model**         | High           | 20         | Correctly simulating node death and plotting the "Network Partition" cliff.               |
| **D (C++)** | **Link State Logic**     | **Extreme**    | 30         | Implementing LSP Flooding + Dijkstra + Sequence Number validation from scratch.           |
| **D (C++)** | **Comparative Analysis** | High           | 10         | The Head-to-Head convergence graph (DV vs. LS).                                           |
| **Rep**     | **Synthesis Report**     | Med            | 5          | Professional formatting, LaTeX math, and deep insight into the "Control Plane Trade-off". |

---

## 6. Implementation Hints for the "Extreme" Parts

### Hint: Implementing Dijkstra in C++

Don't write a raw heap. Use the STL:

**C++**

```
using pii = std::pair<int, int>; // {current_cost, router_id}
std::priority_queue<pii, std::vector<pii>, std::greater<pii>> pq;

pq.push({0, my_id});
dist[my_id] = 0;

while (!pq.empty()) {
    int u = pq.top().second;
    pq.pop();

    // Iterate over neighbors of u (from the LSDB, not just physical neighbors!)
    for (auto& neighbor : LSDB[u].neighbors) {
        int v = neighbor.first;
        int weight = neighbor.second;
        if (dist[u] + weight < dist[v]) {
            dist[v] = dist[u] + weight;
            pq.push({dist[v], v});
            // Update Next Hop logic here...
        }
    }
}
```

### Hint: The "Sequence Number" Trap

In Link State flooding, if Router A reboots, its sequence number might reset. The network might reject its new LSPs thinking they are "old" (if the old sequence number was high).

- **Hard Implementation Detail:** Implement a "Lollipop Sequence Number" or a "Max Age" flush mechanism to handle this edge case for full credit.

---

## Part E: Path Vector Routing (BGP-like Protocol)

### 5.1 Context: Internet-Scale Routing

Distance Vector and Link State work well for small networks, but the Internet uses **Path Vector** routing (BGP). Instead of just advertising costs, routers advertise the **entire path** to prevent loops in complex topologies.

### 5.2 Implementation Tasks

#### Task E1: The Path Vector Update Structure

Implement a path vector update that includes the complete AS path.

**C++**

```
struct PathVectorUpdate {
    int origin_as;
    std::vector<int> as_path;  // Complete path of AS numbers
    std::vector<int> communities;  // BGP communities for policy
    int local_pref;  // Local preference
    int med;  // Multi-Exit Discriminator
};
```

#### Task E2: Loop Detection and Policy-Based Routing

- **Loop Prevention:** Reject updates where your AS is already in the path.
- **Policy Engine:** Implement simple policies (e.g., prefer shorter paths, avoid certain ASes).
- **Best Path Selection:** Implement BGP's complex best-path algorithm.

#### Task E3: Inter-Domain Simulation

Create a multi-AS topology and demonstrate how path vector prevents loops that DV would create.

---

## Part F: Network Simulation Framework

### 6.1 Building a Comprehensive Simulator

#### Task F1: Event-Driven Network Simulator

Extend your C++ code into a full network simulator with:

- **Event Queue:** Priority queue for scheduled events (link failures, packet arrivals).
- **Packet Forwarding:** Implement actual packet routing through the network.
- **Traffic Generation:** Poisson arrival processes for realistic traffic patterns.

#### Task F2: Multi-Protocol Support

- **Protocol Stack:** Support multiple routing protocols simultaneously.
- **Hybrid Routing:** Implement scenarios where different parts of the network use different protocols.
- **Protocol Interactions:** Study how protocols interact when they coexist.

#### Task F3: Performance Metrics Collection

Implement comprehensive metrics:

- **Convergence Time:** Time to reach stable routing state.
- **Message Overhead:** Control plane bandwidth usage.
- **Route Stability:** How often routes change unnecessarily.

---

## Part G: Advanced Wireless Scenarios (NS-2)

### 7.1 Beyond Basic MANETs

#### Task G1: Multi-Channel Wireless Networks

Implement scenarios with multiple radio channels:

- **Channel Assignment:** Static and dynamic channel allocation.
- **Interference Analysis:** Study cross-channel interference.
- **Throughput Optimization:** Multi-channel MAC protocols.

#### Task G2: Directional Antennas and Beamforming

- **Directional Transmission:** Model directional antennas with beamwidth control.
- **Beamforming Gains:** Analyze throughput improvements with directional communication.
- **Hidden Terminal Revisited:** How directional antennas affect the hidden terminal problem.

#### Task G3: Cognitive Radio Networks

- **Spectrum Sensing:** Implement spectrum availability detection.
- **Dynamic Spectrum Access:** Adaptive channel selection based on interference.
- **Opportunistic Routing:** Route through temporarily available spectrum.

---

## Part H: Quality of Service and Traffic Engineering

### 8.1 QoS-Aware Routing

#### Task H1: Differentiated Services Routing

Implement routing that considers QoS requirements:

- **Traffic Classes:** Gold, Silver, Bronze service levels.
- **Constraint-Based Routing:** Find paths that satisfy bandwidth/delay constraints.
- **Admission Control:** Reject flows that cannot be supported.

#### Task H2: MPLS Traffic Engineering

- **Label Switched Paths (LSPs):** Implement MPLS forwarding.
- **Explicit Routing:** Compute paths that avoid congested links.
- **Load Balancing:** Distribute traffic across multiple paths.

---

## Part I: Mathematical Analysis and Optimization

### 9.1 Theoretical Foundations

#### Task I1: Convergence Analysis

Prove convergence properties of your routing algorithms:

- **DV Convergence Time:** Analyze worst-case counting-to-infinity scenarios.
- **LS Flooding Efficiency:** Calculate optimal flooding intervals.
- **Stability Analysis:** Study when protocols become unstable.

#### Task I2: Complexity Analysis

Analyze algorithmic complexity:

- **Time Complexity:** Per-router computation time.
- **Space Complexity:** Memory requirements for routing tables.
- **Communication Complexity:** Control message overhead.

#### Task I3: Optimization Problems

Formulate routing as optimization problems:

- **Minimum Cost Routing:** Standard shortest path.
- **Load Balancing:** Minimize maximum link utilization.
- **Energy Efficiency:** Maximize network lifetime.

---

## Part J: Real-World Protocol Extensions

### 10.1 OSPF Areas and Hierarchical Routing

#### Task J1: Area-Based Link State

Implement OSPF-like area hierarchy:

- **Area Border Routers:** Summarize routes between areas.
- **Inter-Area Routing:** Route between different areas.
- **Area Flooding:** Limit flooding scope to areas.

#### Task J2: IS-IS Multi-Level Routing

- **Level 1 Routing:** Intra-area routing.
- **Level 2 Routing:** Inter-area backbone routing.
- **Route Leaking:** Controlled information sharing between levels.

---

## Part K: Security and Robustness

### 11.1 Secure Routing Protocols

#### Task K1: Secure Neighbor Discovery

Implement secure neighbor authentication:

- **Cryptographic Authentication:** Digital signatures for routing updates.
- **Replay Protection:** Sequence numbers and timestamps.
- **Man-in-the-Middle Prevention:** Secure key exchange.

#### Task K2: Byzantine Fault Tolerance

- **Byzantine Agreement:** Handle malicious routers.
- **Majority Voting:** Consensus-based routing decisions.
- **Fault Detection:** Identify and isolate faulty nodes.

---

## Part L: Performance Evaluation and Benchmarking

### 12.1 Comparative Protocol Analysis

#### Task L1: Protocol Benchmark Suite

Create a comprehensive benchmark comparing all implemented protocols:

- **Convergence Metrics:** Time to convergence, number of messages.
- **Scalability:** Performance vs. network size.
- **Robustness:** Behavior under failures and attacks.

#### Task L2: Real-World Trace Analysis

- **Capture Analysis:** Analyze real routing protocol traces.
- **Anomaly Detection:** Identify unusual routing behavior.
- **Performance Prediction:** Model real network performance.

---

## Advanced Learning Resources

### Mathematical Background

#### Graph Theory Essentials

- **Shortest Path Algorithms:** Dijkstra vs Bellman-Ford vs Floyd-Warshall
- **Network Flow:** Max-flow min-cut, multicommodity flow
- **Graph Connectivity:** Biconnectivity, articulation points

#### Stochastic Processes

- **Markov Chains:** Modeling protocol state transitions
- **Queueing Theory:** M/M/1, M/G/1 queue analysis
- **Random Graphs:** Erdős–Rényi model for network topology

### Implementation Best Practices

#### Code Organization

- **Modular Design:** Separate protocol logic from simulation framework
- **Event-Driven Architecture:** Proper event scheduling and handling
- **Logging and Debugging:** Comprehensive logging for protocol analysis

#### Performance Optimization

- **Data Structures:** Efficient implementations of priority queues, hash tables
- **Algorithm Tuning:** Optimize for memory and CPU usage
- **Parallel Processing:** Multi-threaded simulation where applicable

### Troubleshooting Guide

#### Common Issues

- **Non-Convergence:** Debugging routing loops and black holes
- **Performance Problems:** Identifying bottlenecks in protocol implementation
- **Correctness Issues:** Verifying algorithm implementations against specifications

#### Debugging Techniques

- **State Visualization:** Tools for visualizing routing table evolution
- **Packet Tracing:** Following packet paths through the network
- **Invariant Checking:** Asserting protocol correctness properties

---

## Part M: Advanced Security and Byzantine Fault Tolerance

### 12.1 Secure Routing Protocols

#### Task M1: Cryptographic Neighbor Authentication

Implement secure neighbor discovery with digital signatures:

**C++ Implementation:**
```cpp
struct SecureNeighbor {
    std::string public_key;
    std::vector<uint8_t> signature;
    std::chrono::system_clock::time_point timestamp;
    int router_id;
};

class SecureRouter : public Router {
private:
    CryptoPP::RSA::PrivateKey private_key;
    std::map<int, CryptoPP::RSA::PublicKey> neighbor_keys;

public:
    bool authenticate_neighbor(int neighbor_id, const std::vector<uint8_t>& challenge) {
        // Challenge-response authentication with digital signatures
        // Prevent man-in-the-middle attacks
    }

    void sign_routing_update(RoutingUpdate& update) {
        // Cryptographically sign routing messages
        // Ensure message integrity and authenticity
    }
};
```

#### Task M2: Byzantine Agreement for Routing

Implement Byzantine fault-tolerant routing decisions:

**Theoretical Foundation:**
- **Byzantine Generals Problem:** n generals, up to t traitors, must agree on attack time
- **Routing Context:** Malicious routers may advertise false routes
- **Solution:** Consensus-based route validation

**Implementation Requirements:**
- Majority voting on route advertisements
- Digital signature validation
- Suspicious router isolation
- Recovery mechanisms for compromised nodes

---

## Part N: Machine Learning-Enhanced Routing

### 13.1 Traffic Prediction and Optimization

#### Task N1: Reinforcement Learning for Route Selection

Implement Q-learning for adaptive routing decisions:

**Mathematical Framework:**
- **State Space:** Current network topology, traffic patterns, QoS requirements
- **Action Space:** Available routing paths, protocol switching
- **Reward Function:** Packet delivery ratio, latency, energy efficiency
- **Q-Learning Update:** $Q(s,a) \leftarrow Q(s,a) + \alpha[r + \gamma\max_{a'}Q(s',a') - Q(s,a)]$

#### Task N2: Neural Network Traffic Prediction

Use LSTM networks for traffic forecasting:

**Architecture:**
```python
# LSTM for traffic prediction
model = tf.keras.Sequential([
    tf.keras.layers.LSTM(64, input_shape=(timesteps, features)),
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(1, activation='sigmoid')  # Predicted traffic load
])
```

**Integration with Routing:**
- Proactive route establishment for predicted traffic
- Dynamic bandwidth allocation
- Congestion avoidance through prediction

---

## Part O: Blockchain-Based Routing Consensus

### 14.1 Distributed Routing Ledger

#### Task O1: Consensus-Based Route Updates

Implement blockchain principles for routing:

**Block Structure:**
```cpp
struct RouteBlock {
    std::vector<RouteUpdate> transactions;
    std::string previous_hash;
    uint64_t timestamp;
    uint32_t nonce;
    std::string hash;
    std::vector<std::string> validator_signatures;
};
```

#### Task O2: Smart Contracts for Routing Policies

Implement programmable routing policies:

**Policy Contract Example:**
```solidity
contract RoutingPolicy {
    mapping(address => uint256) public trust_scores;
    mapping(bytes32 => Route) public approved_routes;

    function validateRoute(bytes32 route_hash, Route memory route) public {
        require(trust_scores[msg.sender] > THRESHOLD, "Low trust score");
        require(!route.contains_loop(), "Route contains loop");
        approved_routes[route_hash] = route;
        emit RouteApproved(route_hash, msg.sender);
    }
}
```

---

## Part P: Quantum-Safe Cryptographic Routing

### 15.1 Post-Quantum Security

#### Task P1: Lattice-Based Key Exchange

Implement Kyber key encapsulation for secure neighbor authentication:

**Mathematical Foundation:**
- **Learning With Errors (LWE):** Hardness based on worst-case lattice problems
- **Key Exchange Protocol:** IND-CCA2 secure key encapsulation
- **Integration:** Secure routing message encryption

#### Task P2: Quantum-Resistant Signatures

Use Dilithium digital signatures:

**Algorithm Properties:**
- **Security Level:** 128-bit quantum security
- **Signature Size:** ~2KB
- **Verification Time:** Fast enough for routing protocols
- **Key Sizes:** Public: 1.3KB, Secret: 2.5KB

---

## Part Q: Advanced Simulation and Analytics

### 16.1 Multi-Scale Network Simulation

#### Task Q1: Hierarchical Simulation Framework

Implement multi-resolution simulation:

**Architecture:**
- **Macro Level:** Inter-domain routing (BGP-like)
- **Meso Level:** Intra-domain routing (OSPF-like)
- **Micro Level:** Link-level protocols (MAC, PHY)
- **Nano Level:** Packet processing details

#### Task Q2: Real-Time Analytics Dashboard

Create live monitoring and analytics:

**Metrics Dashboard:**
- Real-time convergence tracking
- Message overhead visualization
- Network topology evolution
- Performance anomaly detection

---

## Part R: Cloud-Native Networking (SDN/NFV)

### 17.1 Software-Defined Networking Integration

#### Task R1: OpenFlow Controller Interface

Implement SDN control plane integration:

**Controller Architecture:**
```python
class SDNController:
    def __init__(self, topology):
        self.topology = topology
        self.flow_table = {}
        self.routing_engines = {
            'dv': DistanceVectorEngine(),
            'ls': LinkStateEngine(),
            'qos': QoSEngine()
        }

    def install_flow(self, src, dst, path, priority=100):
        # Install flow rules along computed path
        for switch in path:
            flow_rule = self.create_flow_rule(src, dst, priority)
            self.flow_table[switch].append(flow_rule)

    def adaptive_routing(self, traffic_pattern):
        # Dynamically switch routing algorithms based on traffic
        if traffic_pattern.is_congested():
            return self.routing_engines['qos']
        elif traffic_pattern.is_mobile():
            return self.routing_engines['ls']
        else:
            return self.routing_engines['dv']
```

#### Task R2: Network Function Virtualization

Implement virtual routing functions:

**VNF Architecture:**
- Containerized routing protocol implementations
- Service chaining for advanced networking features
- Elastic scaling based on traffic demands
- Fault isolation and recovery

---

## Part S: IoT and Constrained Device Networking

### 18.1 Low-Power Routing Protocols

#### Task S1: RPL (IPv6 Routing Protocol for LLNs)

Implement RPL for IoT networks:

**DODAG Construction:**
```cpp
struct RPLNode {
    uint16_t rank;              // Position in DODAG
    uint16_t rank_increment;    // Step size
    RPLNode* preferred_parent;
    std::vector<RPLNode*> children;
    std::set<uint16_t> known_ranks;

    void update_rank() {
        if (preferred_parent) {
            rank = preferred_parent->rank + rank_increment;
        }
    }
};
```

#### Task S2: Energy-Aware Objective Functions

Implement OF0 (hop count) and OF1 (energy) metrics:

**Objective Functions:**
- **OF0:** Minimize hop count
- **OF1:** Minimize energy consumption while maintaining connectivity
- **Custom OF:** Application-specific optimization (latency, reliability, etc.)

---

## Part T: Advanced Wireless Technologies

### 19.1 5G/6G Network Features

#### Task T1: Network Slicing Implementation

Implement 5G network slicing:

**Slice Architecture:**
```cpp
struct NetworkSlice {
    SliceID id;
    QoSProfile qos_profile;
    ResourceAllocation resources;
    RoutingPolicy routing_policy;
    SecurityProfile security;

    bool admit_flow(FlowRequest request) {
        return resources.available() &&
               qos_profile.satisfies(request) &&
               security.allows(request);
    }
};
```

#### Task T2: mmWave and Terahertz Communications

Model directional high-frequency wireless:

**Propagation Model:**
```cpp
struct mmWaveLink {
    double frequency;       // 30-300 GHz
    double beamwidth;       // Narrow beam angles
    double path_loss;       // High path loss
    bool line_of_sight;     // LOS requirements

    double calculate_path_loss(double distance) {
        // Frequency-dependent path loss model
        // Atmospheric absorption
        // Rain attenuation
        return fspl + atmospheric_loss + rain_loss;
    }
};
```

---

## Part U: Performance Optimization and Parallelization

### 20.1 GPU-Accelerated Routing Computation

#### Task U1: CUDA-Based Dijkstra

Implement parallel shortest path computation:

**GPU Kernel:**
```cpp
__global__ void dijkstra_kernel(int* dist, int* prev, bool* visited,
                               int* adj_matrix, int n, int source) {
    int tid = blockIdx.x * blockDim.x + threadIdx.x;

    if (tid >= n) return;

    // Parallel relaxation step
    int u = source;  // Current minimum distance node
    visited[u] = true;

    // Process neighbors in parallel
    for (int v = tid; v < n; v += blockDim.x * gridDim.x) {
        if (!visited[v] && adj_matrix[u * n + v] > 0) {
            int weight = adj_matrix[u * n + v];
            if (dist[u] + weight < dist[v]) {
                atomicMin(&dist[v], dist[u] + weight);
                prev[v] = u;
            }
        }
    }
}
```

#### Task U2: Distributed Computing

Implement MapReduce-style routing computation:

**Map Phase:** Process local routing information
**Reduce Phase:** Aggregate global routing state
**Shuffle Phase:** Exchange routing updates between nodes

---

## Part V: Research Contributions and Novel Algorithms

### 21.1 Adaptive Protocol Switching

#### Task V1: Context-Aware Protocol Selection

Implement intelligent protocol switching based on network conditions:

**Decision Engine:**
```cpp
class AdaptiveRouter {
private:
    std::map<NetworkCondition, RoutingProtocol*> protocols;
    NetworkMonitor* monitor;

public:
    RoutingProtocol* select_protocol() {
        auto condition = monitor->assess_condition();

        if (condition.congestion > 0.8) {
            return protocols[NetworkCondition::CONGESTED];
        } else if (condition.mobility > 0.7) {
            return protocols[NetworkCondition::MOBILE];
        } else if (condition.energy_critical) {
            return protocols[NetworkCondition::ENERGY_CONSTRAINED];
        } else {
            return protocols[NetworkCondition::NORMAL];
        }
    }
};
```

#### Task V2: Novel Routing Algorithms

Implement research-grade routing algorithms:

**Algorithm Categories:**
- **Bio-Inspired:** Ant colony optimization, particle swarm routing
- **Game Theory:** Cooperative routing games, Nash equilibrium routing
- **Machine Learning:** Deep reinforcement learning for routing
- **Quantum Computing:** Quantum annealing for optimization problems

---

## Part W: Satellite and Space Networking

### 22.1 Inter-Satellite Routing

#### Task W1: LEO Satellite Constellation Routing

Implement routing for Low Earth Orbit satellite networks:

**Orbital Dynamics:**
```cpp
struct Satellite {
    Vector3D position;
    Vector3D velocity;
    double inclination;     // Orbital plane
    double altitude;        // Orbital height
    std::vector<Satellite*> visible_satellites;

    void update_position(double time) {
        // Keplerian orbital mechanics
        // Calculate new position based on time
    }

    std::vector<Satellite*> get_neighbors() {
        // Find satellites within communication range
        // Consider orbital dynamics and antenna constraints
    }
};
```

#### Task W2: Delay-Tolerant Networking (DTN)

Implement store-carry-forward routing for intermittent connectivity:

**DTN Bundle Protocol:**
```cpp
struct Bundle {
    std::string source_eid;
    std::string destination_eid;
    std::vector<uint8_t> payload;
    std::chrono::system_clock::time_point creation_time;
    std::chrono::system_clock::time_point expiration_time;
    uint32_t priority;
    std::vector<std::string> custody_chain;

    bool is_expired() {
        return std::chrono::system_clock::now() > expiration_time;
    }

    void transfer_custody(std::string new_custodian) {
        custody_chain.push_back(new_custodian);
    }
};
```

---

## Implementation Complexity Assessment

| Part | Difficulty Level | Lines of Code | Research Depth |
|------|------------------|---------------|----------------|
| A (MAC) | Medium | ~500 | Standard |
| B (DV) | High | ~800 | Advanced |
| C (Energy) | High | ~400 | Standard |
| D (LS) | Extreme | ~1000 | Advanced |
| E (Path Vector) | High | ~600 | Advanced |
| F (Simulation) | Extreme | ~1200 | Research |
| G (Wireless) | Medium | ~600 | Standard |
| H (QoS) | High | ~700 | Advanced |
| I (Math) | Extreme | ~500 | Theoretical |
| J (OSPF Areas) | Extreme | ~900 | Research |
| K (Security) | Extreme | ~1000 | Research |
| L (Benchmarking) | High | ~800 | Standard |
| M (Byzantine) | Doctoral | ~1500 | Research |
| N (ML) | Doctoral | ~2000 | Research |
| O (Blockchain) | Doctoral | ~1800 | Research |
| P (Quantum) | Doctoral | ~1300 | Research |
| Q (Analytics) | Extreme | ~1000 | Research |
| R (SDN) | Doctoral | ~1600 | Research |
| S (IoT) | High | ~900 | Advanced |
| T (5G/6G) | Doctoral | ~1400 | Research |
| U (GPU) | Doctoral | ~1200 | Research |
| V (Novel) | Doctoral | ~2500 | Research |
| W (Space) | Doctoral | ~1100 | Research |
| **Total** | **Doctoral** | **~25,000** | **Research** |

This extended framework provides a comprehensive research platform covering the entire spectrum of modern networking challenges, from traditional protocols to cutting-edge technologies.
