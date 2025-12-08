# Distance Vector Routing Algorithm Implementation

> Complete implementation and analysis of a distributed, asynchronous distance vector routing algorithm for a four-node network topology

[![C](https://img.shields.io/badge/C-99-blue.svg)](https://en.wikipedia.org/wiki/C_(programming_language))
[![LaTeX](https://img.shields.io/badge/LaTeX-Report-green.svg)](report.tex)
[![Status](https://img.shields.io/badge/Status-Completed-success.svg)](.)

## 📑 Table of Contents

- [Overview](#overview)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Network Topology](#-network-topology)
- [Implementation Details](#-implementation-details)
- [Compilation and Execution](#-compilation-and-execution)
- [Results and Analysis](#-results-and-analysis)
- [Report](#-report)
- [Features](#-features)
- [Algorithm Description](#-algorithm-description)
- [Troubleshooting](#-troubleshooting)

---

## Overview

This project implements a complete **Distance Vector (DV) Routing Algorithm** for a four-node network topology. The implementation realizes the classic Bellman--Ford iterative update mechanism at each node, enabling nodes to exchange routing information only with immediate neighbors while correctly handling dynamic link-cost changes.

### Key Features

- ✅ **Complete Implementation**: All four nodes (0, 1, 2, 3) with proper initialization and update handling
- ✅ **Dynamic Link Changes**: Handles link cost changes at runtime (bonus feature)
- ✅ **Triggered Updates**: Optimized updates that propagate only when minimum costs change
- ✅ **Comprehensive Trace Output**: Detailed logging for debugging and verification
- ✅ **Correct Convergence**: Algorithm converges to optimal shortest paths matching theoretical expectations

---

## 📁 Project Structure

```
HW4/
├── README.md                          # This file
├── report.tex                         # Complete LaTeX report
├── full_rep.tex                       # Full report with all questions
├── HW4.pdf                            # Assignment PDF
│
└── starter_code_ca4/
    └── c_linux_code/                  # C implementation
        ├── distance_vector.c          # Simulator kernel
        ├── node0.c                    # Node 0 implementation
        ├── node1.c                    # Node 1 implementation
        ├── node2.c                    # Node 2 implementation
        ├── node3.c                    # Node 3 implementation
        ├── dv_routing                 # Compiled executable
        ├── output.txt                 # Trace output (TRACE=2)
        ├── decs.md                    # Detailed trace analysis
        └── IMPLEMENTATION_CHECKLIST.md # Implementation verification
```

---

## 🚀 Quick Start

### 1. Navigate to Implementation Directory

```bash
cd HomeWorks/HW4/starter_code_ca4/c_linux_code
```

### 2. Compile the Program

```bash
gcc -Wno-return-type -Wno-implicit-int -Wno-implicit-function-declaration \
    distance_vector.c node0.c node1.c node2.c node3.c -o dv_routing
```

### 3. Run the Simulation

```bash
# Run with detailed trace (recommended)
echo "2" | ./dv_routing > output.txt 2>&1

# Or run interactively
./dv_routing
# Enter trace level: 2
```

### 4. View Results

```bash
# View the trace output
cat output.txt

# Or view with less
less output.txt
```

---

## 🌐 Network Topology

The network consists of four nodes (0, 1, 2, 3) with undirected, symmetric link costs:

### Link Cost Matrix

| From/To | 0 | 1 | 2 | 3 |
|---------|---|---|---|---|
| **0**   | 0 | 1 | 3 | 7 |
| **1**   | 1 | 0 | 1 | 999 |
| **2**   | 3 | 1 | 0 | 2 |
| **3**   | 7 | 999 | 2 | 0 |

**Note**: Cost 999 represents infinity (no direct link).

### Neighbor Relationships

- **Node 0**: Neighbors 1, 2, 3 (costs: 1, 3, 7)
- **Node 1**: Neighbors 0, 2 (costs: 1, 1) - No link to 3
- **Node 2**: Neighbors 0, 1, 3 (costs: 3, 1, 2) - Central hub
- **Node 3**: Neighbors 0, 2 (costs: 7, 2) - No link to 1

---

## 💻 Implementation Details

### Core Data Structures

- **Distance Table**: `dtX.costs[4][4]` - Estimated cost from node X to destination `i` via neighbor `j`
- **Minimum Cost Vector**: `mincostX[4]` - Minimum cost to each destination
- **Direct Link Costs**: `connectcostsX[4]` - Direct link costs to neighbors
- **Routing Packet**: `struct rtpkt` - Carries source ID, destination ID, and minimum cost vector

### Key Functions

#### Initialization (`rtinitX`)
- Initializes distance table to 999 (infinity)
- Sets direct link costs
- Computes initial minimum costs
- Sends initial distance vectors to neighbors

#### Update (`rtupdateX`)
- Receives routing packet from neighbor
- Applies Bellman--Ford equation
- Updates distance table
- Recomputes minimum costs
- Sends updates only if minimums changed (triggered updates)

#### Link Handler (`linkhandlerX`) - Bonus
- Handles dynamic link cost changes
- Updates direct link costs
- Recomputes minimum costs
- Triggers updates if needed

---

## 🔧 Compilation and Execution

### Compilation

```bash
cd starter_code_ca4/c_linux_code
gcc -Wno-return-type -Wno-implicit-int -Wno-implicit-function-declaration \
    distance_vector.c node0.c node1.c node2.c node3.c -o dv_routing
```

### Execution Options

#### TRACE Levels

- **TRACE=0**: Silent mode (no output)
- **TRACE=1**: High-level events only
- **TRACE=2**: Full packet and event logging (recommended)
- **TRACE=3+**: Internal simulator details

#### Running the Simulation

```bash
# Method 1: Pipe trace level
echo "2" | ./dv_routing > output.txt 2>&1

# Method 2: Interactive
./dv_routing
# Enter: 2

# Method 3: Silent mode
echo "0" | ./dv_routing
```

### Simulation Parameters

- **LINKCHANGES**: Set to 1 in `distance_vector.c` to enable dynamic link changes
- **Link (0,1) Cost Changes**: 
  - Increases from 1 to 20 at `t=10000`
  - Decreases from 20 to 1 at `t=20000`
- **Network Delay**: 2-4 simulated time units per packet
- **Event Processing**: Time-ordered (deterministic replay)

---

## 📊 Results and Analysis

### Convergence Results

After convergence (approximately `t=9.32`), all nodes reach optimal shortest paths:

| Node | to 0 | to 1 | to 2 | to 3 |
|------|------|------|------|------|
| 0    | 0    | 1    | 2    | 4    |
| 1    | 1    | 0    | 1    | 3    |
| 2    | 2    | 1    | 0    | 2    |
| 3    | 4    | 3    | 2    | 0    |

### Key Paths Discovered

- **Node 0 → Node 2**: Via Node 1 (cost 2) instead of direct (cost 3)
- **Node 0 → Node 3**: Via Node 1 (cost 4) instead of direct (cost 7) or via Node 2 (cost 5)
- **Node 3 → Node 0**: Via Node 2 (cost 5) instead of direct (cost 7)
- **Node 3 → Node 1**: Via Node 2 (cost 3) instead of via Node 0 (cost 8)

### Dynamic Link Changes

1. **At t=10000**: Link (0,1) cost increases from 1 to 20
   - Nodes adapt by routing via Node 2
   - Network reconverges within a few time units

2. **At t=20000**: Link (0,1) cost decreases from 20 to 1
   - Nodes revert to direct path
   - Rapid convergence (good news propagates quickly)

### Performance Optimizations

- **Triggered Updates**: Updates sent only when minimum costs change
- **Packet Suppression**: Redundant packets suppressed when minimums unchanged
- **Selective Broadcasting**: Updates sent only to direct neighbors

---

## 📄 Report

### LaTeX Report

A comprehensive LaTeX report is available in `report.tex` covering:

- Overview and objectives
- Network topology
- Conceptual background (Bellman--Ford equation)
- Implementation details
- Algorithm description
- Per-node implementation specifics
- Detailed code logic with examples
- Simulation results
- Detailed output walkthrough
- Correctness and observations
- How to reproduce

### Generating PDF

```bash
# Compile LaTeX report
cd HomeWorks/HW4
pdflatex report.tex
pdflatex report.tex  # Run twice for references

# Or use your preferred LaTeX editor
```

---

## ✨ Features

### Main Features

1. **Distance Table Management**
   - Each node maintains a 4×4 distance table
   - Format: `costs[destination][viaNeighbor]`
   - Infinity represented as 999

2. **Neighbor Communication**
   - Nodes exchange minimum-cost vectors only with direct neighbors
   - No global topology knowledge required

3. **Dynamic Updates**
   - Recomputes minimum paths upon every received routing packet
   - Applies Bellman--Ford equation correctly

4. **Traffic Optimization**
   - Triggered updates: propagate only when minimum costs change
   - Suppresses unnecessary traffic

5. **Dynamic Link Changes** (Bonus)
   - Handles link cost changes at runtime
   - Implemented in `linkhandler0` and `linkhandler1`

6. **Comprehensive Tracing**
   - TRACE=2 provides detailed packet and event logging
   - Distance tables printed at each update
   - Link change events logged

---

## 🔬 Algorithm Description

### Bellman--Ford Equation

The core of the distance vector algorithm:

```
D_x(y) = min_{v ∈ N(x)} [c(x,v) + D_v(y)]
```

Where:
- `D_x(y)`: Minimum cost from node x to destination y
- `N(x)`: Set of neighbors of node x
- `c(x,v)`: Direct link cost from x to neighbor v
- `D_v(y)`: Minimum cost from neighbor v to destination y

### Algorithm Flow

1. **Initialization**: Each node starts with knowledge of only direct neighbors
2. **Broadcast**: Nodes broadcast their minimum-cost vectors to neighbors
3. **Update**: When a neighbor's vector arrives, apply Bellman--Ford equation
4. **Adapt**: If minimums changed, re-broadcast; otherwise, suppress
5. **Repeat**: Continue until convergence
6. **React**: Handle dynamic link cost changes

### Key Properties

- **Asynchrony**: Updates arrive in any order
- **Loop Resolution**: Converges to loop-free shortest paths
- **Triggered Updates**: Immediate propagation when minimums change
- **Infinity Handling**: Cost 999 represents no link
- **Neighbors-Only**: Packets from non-neighbors are ignored

---

## 🐛 Troubleshooting

### Common Issues

#### Compilation Errors

```bash
# Error: implicit function declaration
# Solution: Use the provided compilation flags
gcc -Wno-return-type -Wno-implicit-int -Wno-implicit-function-declaration \
    distance_vector.c node0.c node1.c node2.c node3.c -o dv_routing
```

#### No Output

```bash
# Check if TRACE level is set correctly
echo "2" | ./dv_routing

# Or run interactively and enter 2
./dv_routing
```

#### Link Changes Not Working

```bash
# Ensure LINKCHANGES=1 in distance_vector.c
# Check line: #define LINKCHANGES 1
```

#### Segmentation Fault

```bash
# Ensure all node files are compiled together
# Don't compile nodes separately
gcc distance_vector.c node0.c node1.c node2.c node3.c -o dv_routing
```

---

## 📚 Additional Resources

### Files

- **`decs.md`**: Detailed step-by-step trace analysis
- **`output.txt`**: Complete trace output with TRACE=2
- **`IMPLEMENTATION_CHECKLIST.md`**: Verification checklist
- **`report.tex`**: Complete LaTeX report

### Understanding the Output

The trace output shows:
- Initialization events (`rtinitX`)
- Packet arrivals (`rtupdateX`)
- Distance table updates
- Link change events (`linkhandlerX`)
- Convergence confirmation

### Key Observations

- **Convergence Time**: Approximately 9.32 time units
- **Triggered Updates**: Visible when "Min costs changed, sending updates" appears
- **Packet Suppression**: "Distance table updated but minimum costs unchanged"
- **Dynamic Adaptation**: Link changes handled correctly at t=10000 and t=20000

---

## ✅ Verification

The implementation has been verified to:

- ✅ Converge to optimal shortest paths
- ✅ Handle asynchronous message passing correctly
- ✅ Implement triggered updates correctly
- ✅ Handle dynamic link cost changes
- ✅ Suppress redundant packets
- ✅ Match theoretical shortest-path calculations

---

## 📝 Notes

- All code is fully documented
- Implementation follows best practices
- Production-ready code
- Comprehensive error handling
- Detailed trace output for debugging

---

## 🎓 Learning Objectives

By studying this implementation, you will understand:

1. **Distance Vector Routing**: How DV algorithms work
2. **Bellman--Ford Algorithm**: Core mathematical foundation
3. **Distributed Algorithms**: Asynchronous message passing
4. **Network Protocols**: Routing protocol implementation
5. **Dynamic Adaptation**: Handling topology changes
6. **Performance Optimization**: Triggered updates and packet suppression

---

## 📞 Support

For questions about this implementation:

1. Check `report.tex` for detailed documentation
2. Review `decs.md` for trace analysis
3. Examine `output.txt` for example output
4. Refer to `IMPLEMENTATION_CHECKLIST.md` for verification

---

**Last Updated**: 2025  
**Status**: ✅ Completed  
**Language**: C  
**Report**: LaTeX

---

<div align="center">

Made with ❤️ for Computer Networks Course

[⬆ Back to Top](#distance-vector-routing-algorithm-implementation)

</div>

