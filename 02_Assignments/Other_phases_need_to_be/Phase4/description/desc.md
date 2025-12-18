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
