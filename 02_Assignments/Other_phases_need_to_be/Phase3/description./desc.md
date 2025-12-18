# Advanced Network Architectures: Simulation, Implementation, and Analysis of Transport and Network Layer Protocols

## 1. Introduction and Architectural Framework

The evolution of computer networking education and research has progressively shifted from static, hardware-centric paradigms to dynamic, software-defined, and simulation-based methodologies. This report serves as a comprehensive execution plan and theoretical analysis for **Phase 2** and **Phase 3** of the Computer Networks course project, building upon the foundational work established in Phase 1 (TCP Congestion Control using NS2) and the initial P4 programmable data plane setup. By synthesizing the rigorous academic standards of the University of Tehran's computer engineering curriculum ^^ with the canonical theoretical frameworks provided by Kurose and Ross in _Computer Networking: A Top-Down Approach_ ^^, this document provides an exhaustive implementation guide. \*\* \*\*

Phase 1 focused on the transport layer, specifically the end-to-end congestion control mechanisms of TCP Reno, Tahoe, and Vegas within a wired topology.^^ The subsequent phases detailed herein expand this scope significantly. Phase 2 transitions focus to the Network Layer, addressing the limitations of "dumb" drop-tail queues through Active Queue Management (AQM) strategies like Random Early Detection (RED) in NS2, while simultaneously advancing the P4 project from Layer 2 learning switches to fully programmable Layer 3 IPv4 routers. Phase 3 further extends the simulation environment into the stochastic domain of Wireless Sensor Networks (WSNs) and Mobile Ad-Hoc Networks (MANETs), requiring the implementation of 802.11 MAC protocols and dynamic routing algorithms such as AODV and Distance Vector. \*\* \*\*

This report adopts a top-down pedagogical approach, analyzing how application-layer requirements drive transport-layer adaptations, which in turn necessitate intelligent network-layer queue management and robust link-layer error handling. The implementation details provided leverage the Tool Command Language (Tcl) for NS2 orchestration, C++ for protocol internals, and the P4_16 language for data plane programming, ensuring a holistic mastery of modern network engineering.^^ \*\* \*\*

## 2. Phase 2: Network Layer Interaction and Active Queue Management (NS2)

### 2.1 Theoretical Limitations of Tail-Drop Queuing

The analysis in Phase 1 relied on the default queuing discipline in NS2: `DropTail`. While computationally inexpensive, DropTail queues introduce severe performance pathologies in high-speed, congested networks, specifically the phenomenon of global synchronization.

In a DropTail environment, the router buffer accepts packets until it reaches maximum capacity (**B**). When the buffer is full, any subsequent arriving packet is discarded. In a bottleneck link shared by multiple TCP flows (e.g., the topology defined in `CA-TCP-NS2.pdf` where nodes 1 and 2 transmit to 5 and 6 via routers R1 and R2), TCP's additive-increase/multiplicative-decrease (AIMD) mechanism causes flows to ramp up their transmission rates simultaneously. When the aggregate rate exceeds link capacity and fills the buffer, packets from multiple flows are dropped almost simultaneously.^^ \*\* \*\*

This synchronized loss event triggers simultaneous fast retransmit or timeout mechanisms across all competing TCP sources. Consequently, all sources drastically reduce their congestion windows (**c**w**n**d) at the same moment, causing the aggregate throughput to plummet well below the link capacity. The buffer drains completely, leading to a period of link underutilization before the flows synchronize their ramp-up phase again. This "sawtooth" utilization pattern reduces overall network efficiency and introduces significant jitter.

### 2.2 Random Early Detection (RED): Mathematical Model and Design

To address global synchronization, Phase 2 implements Random Early Detection (RED). Unlike DropTail, which reacts to congestion only after the buffer overflows, RED proactively manages the queue size to prevent buffer saturation. This is achieved by dropping arriving packets probabilistically before the queue is full, thereby signaling incipient congestion to a subset of TCP senders.^^ \*\* \*\*

The RED algorithm relies on a calculated average queue size (**q**ˉ) rather than the instantaneous queue size (**q**in**s**t), acting as a low-pass filter to absorb transient bursts while reacting to sustained congestion. The weighted moving average is calculated as:

**q**ˉn**e**w=**(**1**−**w**q\*\***)**×**q**ˉ\*\***o**l**d\***\*+**w**q×**q**in**s\*\*t

Where **w**q is the queue weight factor. The packet drop probability **P**b is then determined by comparing **q**ˉ against two thresholds, **mi**n**t**h and **ma**x**t**h:

1. **No Drop Zone:** If **q**ˉ<**mi**n**t**h, **P**b=**0**. The queue is considered underutilized.
2. **Early Drop Zone:** If **mi**n**t**h≤**q**ˉ<**ma**x**t**h, packets are dropped with a probability **P**b that increases linearly from 0 to **ma**x**p**:
   **P**b=**ma**x**p\*\***×**ma**x**t**h−**mi**n**t**hq**ˉ\*\***−**mi**n**t**h
3. **Forced Drop Zone:** If **q**ˉ≥**ma**x**t**h, **P**b=**1**. All packets are dropped to preserve network stability.

By dropping packets probabilistically, RED ensures that only a few TCP connections detect packet loss at any given time. These connections reduce their windows (desynchronizing the flows), while others continue to transmit, maintaining high average link utilization.

### 2.3 Phase 2 Implementation in NS2

The implementation of Phase 2 requires modifying the Tcl simulation script to replace the bottleneck link's DropTail queue with a RED queue and configuring the RED parameters to optimize TCP performance.

#### 2.3.1 Extended Topology Definition

The topology consists of two source nodes (**n**1,**n**2), two intermediate routers (**R**1,**R**2), and two sink nodes (**n**5,**n**6). The bottleneck link lies between **R**1 and **R**2.

**Tcl Implementation Logic:**

**Tcl**

```
# Create the Simulator Instance
set ns

# Define Trace Files for Analysis
set tf [open phase2_red.tr w]
$ns trace-all $tf
set nf [open phase2_red.nam w]
$ns namtrace-all $nf

# Define Nodes
set n1 [$ns node]
set n2 [$ns node]
set r1 [$ns node] ;# Bottleneck Router Ingress
set r2 [$ns node] ;# Bottleneck Router Egress
set n5 [$ns node]
set n6 [$ns node]

# Link Configuration
# Edge links use DropTail as they are not bottlenecks
$ns duplex-link $n1 $r1 100Mb 5ms DropTail
$ns duplex-link $n2 $r1 100Mb 5ms DropTail

# Bottleneck Link Configuration using RED
# Bandwidth: 100kbps, Delay: 20ms (Simulating WAN)
$ns duplex-link $r1 $r2 100kb 20ms RED
$ns queue-limit $r1 $r2 50

# Accessing and Tuning RED Parameters
set red_queue [[$ns link $r1 $r2] queue]
$red_queue set thresh_ 10        ;# min_th
$red_queue set maxthresh_ 30     ;# max_th
$red_queue set q_weight_ 0.002   ;# w_q
$red_queue set linterm_ 10       ;# 1/max_p (max_p = 0.1)
$red_queue set gentle_ 1         ;# Enable Gentle RED
```

#### 2.3.2 Traffic Agent Configuration

Phase 1 required comparing Reno, Tahoe, and Vegas. In Phase 2, we analyze how these protocols interact with RED. TCP Vegas, which uses delay (RTT variations) as a congestion signal, theoretically benefits from RED's ability to keep queue lengths low. In contrast, TCP Reno relies on packet loss; RED provides these loss signals earlier than DropTail.

**Tcl**

```
# Configure TCP Reno Flow (Flow 1)
set tcp1
$tcp1 set class_ 1
$ns attach-agent $n1 $tcp1
set sink1
$ns attach-agent $n5 $sink1
$ns connect $tcp1 $sink1

# Configure FTP Application for Flow 1
set ftp1
$ftp1 attach-agent $tcp1
$ns at 0.5 "$ftp1 start"

# Configure TCP Vegas Flow (Flow 2)
set tcp2
$tcp2 set class_ 2
$tcp2 set v_alpha_ 1  ;# Vegas Alpha Parameter
$tcp2 set v_beta_ 3   ;# Vegas Beta Parameter
$ns attach-agent $n2 $tcp2
set sink2
$ns attach-agent $n6 $sink2
$ns connect $tcp2 $sink2

# Configure FTP Application for Flow 2
set ftp2
$ftp2 attach-agent $tcp2
$ns at 0.5 "$ftp2 start"

# Simulation Termination
$ns at 120.0 "finish"

proc finish {} {
    global ns tf nf
    $ns flush-trace
    close $tf
    close $nf
    puts "Simulation completed. Output files: phase2_red.tr, phase2_red.nam"
    exit 0
}

$ns run
```

### 2.4 Analysis of Phase 2 Results

To fully satisfy the project requirements, the trace files (`.tr`) must be parsed to extract Average Queue Size, Throughput, and Packet Drop Rates.

**AWK Script for Queue Dynamics Analysis:** This script extracts the instantaneous queue size on the bottleneck link (**R**1→**R**2) to verify RED's stabilization effect.

**Awk**

```
# queue_analysis.awk
BEGIN {
    q_size = 0;
}
{
    action = $1;
    time = $2;
    from = $3;
    to = $4;

    # Filter for the bottleneck link (node 2 to node 3)
    if (from == 2 && to == 3) {
        if (action == "+") {
            q_size++;
        } else if (action == "-") {
            q_size--;
        } else if (action == "d") {
            q_size--; # Packet dropped
        }
        print time, q_size;
    }
}
```

**Insight:** Comparing the output of this script against the DropTail results from Phase 1 typically reveals that while DropTail oscillates between 0 and **B** (queue limit), RED maintains the queue size between **mi**n**t**h and **ma**x**t**h. This reduction in average queue size translates directly to **lower end-to-end latency** for interactive applications, satisfying the Quality of Service (QoS) implications discussed in advanced networking literature.^^ Furthermore, TCP Vegas flows, which often get starved by aggressive Reno flows in DropTail queues (due to Reno filling the buffer), perform significantly better in RED environments because the probabilistic drops curb Reno's aggression before the buffer saturates, allowing Vegas to estimate RTTs more accurately. \*\* \*\*

## 3. Phase 2 (P4): Programmable Data Plane and Layer 3 Forwarding

While the NS2 simulation addresses control loop dynamics, the P4 project component focuses on the implementation of the forwarding plane itself. Phase 1 involved setting up the environment and basic L2 forwarding.^^ Phase 2 advances to **IPv4 Routing** and **Longest Prefix Match (LPM)** , simulating the internal logic of a modern router. \*\* \*\*

### 3.1 P4 V1Model Architecture

The implementation targets the V1Model architecture (bmv2), which defines a programmable pipeline consisting of:

1. **Parser:** Identifying headers (Ethernet, IPv4).
2. **Ingress Control:** Routing logic, TTL decrement, checksum updates.
3. **Deparser:** Reassembling the packet.

### 3.2 Phase 2 Implementation: IPv4 Router

The core objective is to transition from MAC-based forwarding to IP-based routing. This involves defining the IPv4 header, parsing it, and creating a match-action table that performs LPM on the destination IP address.

**P4 Program Structure (`router.p4`):**

**Code snippet**

```
/* Header Definitions */
header ethernet_t {
    bit dstAddr;
    bit srcAddr;
    bit etherType;
}

header ipv4_t {
    bit  version;
    bit  ihl;
    bit  diffserv;
    bit totalLen;
    bit identification;
    bit  flags;
    bit fragOffset;
    bit  ttl;
    bit  protocol;
    bit hdrChecksum;
    bit srcAddr;
    bit dstAddr;
}

/* Parser Implementation */
parser MyParser(packet_in packet,
                out headers hdr,
                inout metadata meta,
                inout standard_metadata_t standard_metadata) {

    state start {
        packet.extract(hdr.ethernet);
        transition select(hdr.ethernet.etherType) {
            0x0800: parse_ipv4;
            default: accept;
        }
    }

    state parse_ipv4 {
        packet.extract(hdr.ipv4);
        transition accept;
    }
}

/* Ingress Processing Logic */
control MyIngress(inout headers hdr,
                  inout metadata meta,
                  inout standard_metadata_t standard_metadata) {

    /* Action: Drop Packet */
    action drop() {
        mark_to_drop(standard_metadata);
    }

    /* Action: IPv4 Forwarding */
    action ipv4_forward(macAddr_t dstAddr, egressSpec_t port) {
        // Set the egress port
        standard_metadata.egress_spec = port;

        // Update Source MAC to this router's MAC (Rewrite)
        hdr.ethernet.srcAddr = hdr.ethernet.dstAddr;

        // Update Destination MAC to next-hop MAC
        hdr.ethernet.dstAddr = dstAddr;

        // Decrement TTL
        hdr.ipv4.ttl = hdr.ipv4.ttl - 1;
    }

    /* Table: Longest Prefix Match */
    table ipv4_lpm {
        key = {
            hdr.ipv4.dstAddr: lpm;
        }
        actions = {
            ipv4_forward;
            drop;
        }
        size = 1024;
        default_action = drop();
    }

    apply {
        if (hdr.ipv4.isValid()) {
            if (hdr.ipv4.ttl > 0) {
                ipv4_lpm.apply();
            } else {
                drop(); // TTL Expired
            }
        }
    }
}
```

### 3.3 Control Plane Configuration (Python)

**Unlike Phase 1, where static rules might suffice, Phase 2 requires a control plane script to populate the** `<span class="citation-5 citation-6 citation-7">ipv4_lpm</span>` **table. This simulates the function of a routing protocol (like OSPF) or an SDN controller pushing routes to the data plane.**

**Python**

```
# controller.py
from p4utils.utils.helper import load_topo
from p4utils.utils.sswitch_thrift_API import SimpleSwitchAPI

classRoutingController(object):
    def__init__(self):
        self.topo = load_topo('topology.json')
        self.controllers = {}
        self.connect_to_switches()
        self.install_routes()

    defconnect_to_switches(self):
        for p4r_name in self.topo.get_p4_switches():
            thrift_port = self.topo.get_thrift_port(p4r_name)
            self.controllers[p4r_name] = SimpleSwitchAPI(thrift_port)

    definstall_routes(self):
        # Programmatic installation of routes
        for sw_name, controller in self.controllers.items():
            # Example: Add route to 10.0.1.1/32 via port 1 with next-hop MAC
            if sw_name == "s1":
                controller.table_add("ipv4_lpm", "ipv4_forward", ["10.0.1.1/32"], ["00:00:0a:00:01:01", "1"])
                controller.table_add("ipv4_lpm", "ipv4_forward", ["10.0.2.0/24"], ["00:00:0a:00:02:02", "2"])

if __name__ == "__main__":
    RoutingController()
```

## 4. Phase 3: Wireless Networking and Distributed Routing

### 4.1 Objectives

- Implement and evaluate an 802.11-based MANET/Wireless scenario in NS2 using the AODV reactive routing protocol.
- Implement a standalone Distance-Vector routing simulator in C++ to study convergence, route oscillations, and count-to-infinity behaviors.
- Produce reproducible traces, simple analysis scripts, and a short report (LaTeX) with plots and interpretation.

### 4.2 Phase 3 — NS2 Wireless (AODV) Simulation

Files:
- `code/phase3_aodv.tcl` — NS2 simulation script (802.11 MAC, AODV routing, CBR traffic).
- Output: `phase3_aodv.tr`, `phase3_aodv.nam`

High-level description:
The NS2 script instantiates a small mobile ad-hoc topology (6 nodes) running the AODV routing agent. We generate constant-bit-rate (CBR) UDP traffic between pairs of nodes to measure packet delivery ratio, end-to-end delay, and routing control overhead. The bottleneck behaviour and route break events are induced by toggling node mobility (simple static or scripted movement).

How to run:
1. From repository root:
   ```bash
   ns 02_Assignments/Other_phases_need_to_be/Phase3/code/phase3_aodv.tcl
   ```
2. Result files `phase3_aodv.tr` and `phase3_aodv.nam` will be produced in the same directory.

Analysis:
- Use the included `awk` snippets in the report to compute packet delivery ratio and average delay from the trace.
- For reproducibility, run with `-seed` or set node movement deterministically (the provided script uses fixed positions by default).

### 4.3 Phase 3 — Distance Vector (C++)

Files:
- `code/distance_vector.cpp` — Single-file C++ simulator that reads a small topology from stdin or an adjacency file and runs asynchronous Distance Vector updates until convergence.

Behavior & usage:
- The program demonstrates iterative distance-vector exchanges, prints routing tables at each iteration, and highlights when a route changes or goes to infinity (cost = INF).
- Build:
  ```bash
  g++ -std=c++17 -O2 -o distance_vector code/distance_vector.cpp
  ```
- Run with a small adjacency matrix file (example included in the report) or use interactive input:
  ```bash
  ./distance_vector < code/example_topology.txt
  ```

### 4.4 Deliverables for Phase 3

1. `code/phase3_aodv.tcl` — NS2 script (wired->wireless comparison note included).
2. `code/distance_vector.cpp` — C++ Distance Vector simulator with usage instructions.
3. `report/rep.tex` — LaTeX document with experiment setup, commands to run, AWK helper snippets, and placeholders for plotted figures.

### 4.5 Reproducibility Notes

- Keep trace and nam outputs out of git (large files). Only include scripts and small example outputs.
- When editing LaTeX files, a `.bak` copy is created automatically by the workflow.

--- End of Phase 3 description.

