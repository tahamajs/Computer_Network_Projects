# Assignment 2: Advanced Congestion Control & Programmable Data Plane Logic

**Course:** CS401: Advanced Computer Networks
**Weight:** 20% of Final Grade
**Deadline:** October 25th, 23:59
**Tools Required:** NS-2.35, Mininet, P4 (bmv2/V1Model)

---

## 1. Learning Objectives

By completing this assignment, you will be able to:

1. **Diagnose TCP Pathologies:** Identify "Global Synchronization" in DropTail queues and quantify its impact on link utilization.
2. **Tune Active Queue Management:** Mathematically model and tune Random Early Detection (RED) parameters to stabilize high-speed TCP flows.
3. **Implement Layer 3 Forwarding:** Program a P4 switch to parse, match, and forward IPv4 packets.
4. **Engineer Traffic Load Balancing:** Implement Equal-Cost Multi-Path (ECMP) routing logic in the data plane to resolve flow collisions.

---

## Part A: Network Simulation (NS2) – The Stability of AQM

### 1.1 Context and Theory

In high-speed networks, **DropTail** queuing creates a "sawtooth" utilization pattern. When the buffer fills (**B**), all TCP flows lose packets simultaneously, entering Fast Recovery together. This is **Global Synchronization** .

To solve this, **Random Early Detection (RED)** acts as a congestion avoidance mechanism. However, RED is notoriously difficult to tune. If the queue weight (**w**q) is too small, the average queue size (**q**ˉ) lags behind reality, failing to detect bursts. If **ma**x**p** is too high, the link underutilizes.

Your task is not just to run a simulation, but to perform a **Sensitivity Analysis** to find the "Stability Region" of RED for a mixed-traffic environment.

### 1.2 The Topology (Hard Mode)

You must create a "Dumbbell" topology in Tcl with the following constraints:

- **Bottleneck:** Nodes **R**1**↔**R**2** (Bandwidth: **2**Mbps, Delay: **50**ms).
- **Sources:** 4 TCP Reno nodes (long-lived FTP) and **2 UDP CBR nodes** (bursty video traffic).
  - _Note:_ The addition of UDP traffic makes this "Hard" because UDP does not back off. It will destabilize your RED queue if not tuned correctly.
- **Queue Management:** The bottleneck link must use **RED** .

### 1.3 Implementation Tasks

#### Task A1: The Control Script

Write a Tcl script (`red_instability.tcl`) that sets up the topology. You must explicitly configure the RED parameters on the bottleneck link:

**Tcl**

```
# Access the bottleneck link queue
set redq [[$ns link $r1 $r2] queue]

# Configuration Variables (to be swept in Task A2)
$redq set thresh_ 5      ;# min_th
$redq set maxthresh_ 15  ;# max_th
$redq set q_weight_ 0.002
$redq set linterm_ 10    ;# 1/max_p
$redq set gentle_ 0      ;# Disable "Gentle" mode to see hard drops
```

#### Task A2: Parameter Sensitivity Sweep (Novelty Challenge)

A single run is insufficient. You must write a wrapper script (Bash or Python) to run the NS2 simulation **20 times** , varying the `max_p` parameter from **0.01** to **0.5**.

For each run, calculate the **Jain’s Fairness Index** (**J**) for the 4 TCP flows:

**J**(**x**1,**x**2,**...**,**x**n)**=**n**⋅**∑**i**=**1**nx**i**2(**∑**i**=**1**n\*\***x**i\*\***)**2**

Where **x**i is the throughput of flow **i**.

### 1.4 Deliverables (Part A)

1. **Graph:** Plot `max_p` (x-axis) vs. `Jain's Fairness Index` (y-axis).
2. **Analysis:** Explain why very high `max_p` values might actually _increase_ fairness but _decrease_ total link utilization (Goodput).

---

## Part B: P4 Programmable Data Plane – Implementing ECMP

### 2.1 Context and Theory

Basic IPv4 forwarding involves a simple table lookup. However, modern Data Center networks use **Clos topologies** where multiple paths exist between two points. To utilize this bandwidth, switches use **Equal-Cost Multi-Path (ECMP)** routing.

ECMP requires the switch to calculate a hash of the packet's "5-tuple" (SrcIP, DstIP, Protocol, SrcPort, DstPort) and use that hash to select one of several output ports. This ensures that packets from the _same_ flow always take the _same_ path (preventing packet reordering), while different flows are balanced across links.

### 2.2 The Architecture (V1Model)

You will implement this in `ecmp.p4`. The pipeline must include:

1. **Parser:** Extract Ethernet and IPv4 headers.
2. **Checksum Verification:** Verify the IPv4 checksum; drop if invalid.
3. **Ingress Processing (The Hard Part):**
   - LPM lookup to find the "Next Hop Group".
   - Hash calculation.
   - Selection of the specific egress port based on the hash.

### 2.3 Implementation Tasks

#### Task B1: Header & Parser Definition

Define the headers as per standard. Add a metadata field to store the ECMP group ID and the computed hash.

**C**

```
struct metadata {
    bit<14> ecmp_group_id; // Which group of paths to use?
    bit<32> flow_hash;     // The hash result
}
```

#### Task B2: The ECMP Hashing Logic (Novelty Challenge)

You cannot simply use a table. You must use the `hash` extern provided by the V1Model.
Inside your `MyIngress` control block:

1. **LPM Table:** Matches `hdr.ipv4.dstAddr`. Instead of setting the port directly, the action should set `meta.ecmp_group_id` and the number of paths (e.g., 2).
2. **Hash Calculation:** Use the `hash` algorithm (CRC16 or CRC32) on the 5-tuple fields.
3. **Modulo Operation:** Calculate `index = meta.flow_hash % num_paths`.
4. **ECMP Table:** Matches `{meta.ecmp_group_id, index}` to set the actual `standard_metadata.egress_spec`.

**Pseudocode Logic:**

**index**=**hash**(**I**P**src\*\***,**I**P**d**s**t\*\***,**…**)**(**mod**N**)

Where **N** is the size of the ECMP group.

#### Task B3: TTL & Checksum

- Decrement TTL. If **TT**L**=**0, drop the packet and (Bonus) clone it to the CPU controller (simulating an ICMP Time Exceeded generation).
- Update the IPv4 Checksum in the deparser.

### 2.4 Control Plane (Python)

Write a controller script `controller.py` that populates the tables:

- `ipv4_lpm`: Maps `10.0.0.1/32` to `ecmp_group=1, num_paths=2`.
- `ecmp_group`: Maps `{group=1, index=0} -> port 1`, `{group=1, index=1} -> port 2`.

### 2.5 Deliverables (Part B)

1. **Code:** `ecmp.p4` and `controller.py`.
2. **Screenshot:** Use `tcpdump` on the receiving hosts to show that Flow A (Flow 1) arrives at Host 2 via Port 1, while Flow B (Flow 2) arrives via Port 2, proving the hash distribution works.

---

## 3. Grading Rubric & Assessment Criteria

This assignment is graded on **rigor** and **correctness** .

| Component             | Weight | Criteria                                                                                                                              |
| --------------------- | ------ | ------------------------------------------------------------------------------------------------------------------------------------- |
| **NS2: Scripting**    | 20%    | Correct topology, RED configuration, and mixed TCP/UDP traffic generation.                                                            |
| **NS2: Analysis**     | 30%    | **(Hard)**Quality of the Sensitivity Analysis. Did you find the "sweet spot" for `max_p`? Is the Fairness Index calculation accurate? |
| **P4: Logic**         | 20%    | **(Hard)**Correct implementation of the Hash algorithm and Modulo arithmetic in P4 (handling bit-widths correctly).                   |
| **P4: Control Plane** | 20%    | The Python script correctly installs the*two-stage*table entries (LPM**→**ECMP).                                                      |
| **Report Quality**    | 10%    | Clarity of graphs, proper LaTeX formatting of equations, and depth of explanation regarding the "Why".                                |

Export to Sheets

---

## 4. Tips for Success

1. **NS2:** When running the sensitivity sweep, use `awk` to parse the trace files automatically. Do not manually open 20 trace files. Look for the `r` (receive) events at the sink nodes to calculate throughput.
2. **P4:** Debugging P4 is difficult. Use `puts()` or `log_msg` in the simulation logs to print out your calculated hash values to ensure they are varying as expected.
3. **Bit-widths:** In P4, be careful when performing modulo operations on differing bit-widths (e.g., 32-bit hash vs 16-bit counts). You may need to cast variables explicitly.

---

## Part C: Routing Algorithms & Wireless AODV (Phase 3)

### 3.1 Context and Theory

This phase has two complementary components:

- A wireless simulation using NS-2 with the AODV routing protocol to study route discovery latency, packet delivery ratio (PDR) and performance under mobility.
- A classical Distance-Vector routing implementation in C++ to demonstrate convergence properties, count-to-infinity behavior and route poisoning techniques.

Both components are graded on correctness, documentation, and the depth of analysis.

### 3.2 Wireless Simulation (NS-2) — AODV

Topology & Constraints:

- Create an ad-hoc wireless scenario with 15 mobile nodes in a 1000m x 1000m area.
- Use AODV as the routing protocol for all nodes.
- Simulate 3 CBR (UDP) flows and 2 TCP flows running concurrently to stress the ad-hoc routing layer.
- Mobility: Use the random waypoint model with speeds uniformly sampled from 0–20 m/s and a pause time of 10s.

Tasks:

1. Write `phase3_aodv.tcl` that:

   - Configures the wireless channel, propagation model, and physical/link parameters reasonably (e.g., TwoRayGround propagation).
   - Installs AODV agents and traffic sources/sinks.
   - Writes `.tr` and `.nam` traces for post-processing.

2. Measure:

   - Packet Delivery Ratio (PDR) for each flow.
   - Average end-to-end delay.
   - Routing overhead (# of control packets per data packet delivered).

3. Run experiments varying node speed (0, 5, 10, 20 m/s) and plot PDR vs speed.

Deliverables (Wireless):

- `phase3_aodv.tcl` placed in `Phase3/code/`.
- Analysis plots (PDR vs speed, delay vs speed).
- Short discussion (1 page) explaining the observed effect of mobility on AODV performance.

### 3.3 Distance Vector (C++) — Algorithmic Study

Goals:

- Implement a console program `distance_vector.cpp` that:
  - Reads a weighted directed graph (adjacency matrix or edge list).
  - Runs the Distance-Vector update iterations until convergence or until a user-specified iteration cap.
  - Prints per-node routing tables after each iteration and reports convergence time (iterations).
  - Demonstrates route poisoning (split horizon with poison reverse) as an optional mode.

Interface (recommended):

- Input file format (edge list):
  - First line: N M (#nodes, #edges)
  - Next M lines: u v w (edge from u to v with weight w)
  - Example:
    4 5
    0 1 1
    1 2 2
    2 3 1
    3 1 5
    0 2 4

Usage:

./distance_vector topofile.txt --max-iter 50 --poison

Tasks:

1. Implement classic Bellman-Ford-style DV updates where each node keeps a vector of distances to all destinations and exchanges them with neighbors each round (synchronous rounds).
2. Provide a sample topology that demonstrates a count-to-infinity scenario and show how route poisoning mitigates it.
3. Include clear build/run instructions in `Phase3/README.md`.

Deliverables (Distance Vector):

- `distance_vector.cpp` in `Phase3/code/`.
- A `sample_topo.txt` demonstrating count-to-infinity and a short log of program output showing convergence with and without poison reverse.

### 3.4 Grading (Phase 3)

| Component                      | Weight | Criteria                                                              |
| ------------------------------ | ------ | --------------------------------------------------------------------- |
| NS-2 AODV simulation           | 40%    | Correct NS-2 script, proper trace collection, clear PDR/delay plots   |
| Distance Vector implementation | 40%    | Correctness, clear output logs, poison reverse implementation (bonus) |
| Report & Analysis              | 20%    | Clarity, plots, explanation of phenomena and mitigation strategies    |

### 3.5 Submission Checklist (Phase 3)

1. `Phase3/code/phase3_aodv.tcl`
2. `Phase3/code/distance_vector.cpp`
3. `Phase3/code/sample_topo.txt`
4. `Phase3/report/rep.tex` (LaTeX source)
5. Exported `rep.pdf` (optional; include if generated)

---

End of Phase 3 description.
