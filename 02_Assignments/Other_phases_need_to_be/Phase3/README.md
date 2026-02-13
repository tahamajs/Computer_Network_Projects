# 📶 Phase3 — Wireless AODV & Distance Vector

[![NS-2](https://img.shields.io/badge/NS--2-2.36-orange)](https://www.isi.edu/nsnam/ns/) [![C++](https://img.shields.io/badge/C++-17-blue)](https://isocpp.org/) [![LaTeX](https://img.shields.io/badge/LaTeX-Typesetting-red)](https://www.latex-project.org/)

> **🎯 Goal**: Implement and analyze Distance Vector routing with poison reverse, and simulate AODV protocol in wireless NS-2 scenarios, documenting results in a LaTeX report.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Technologies Used](#technologies-used)
- [Prerequisites](#prerequisites)
- [Installation/Setup](#installationsetup)
- [Usage/Run Instructions](#usagerun-instructions)
- [Repository Layout](#repository-layout)
- [Results/Outputs](#resultsoutputs)
- [Diagrams](#diagrams)
- [Authors](#authors)
- [Troubleshooting](#troubleshooting)

---

## Overview

This phase explores wireless networking through implementation of Distance Vector routing with advanced features like poison reverse, and simulation of AODV (Ad-hoc On-Demand Distance Vector) protocol in NS-2 for mobile ad-hoc networks.

The assignment includes C++ implementation of DV algorithm and TCL scripts for NS-2 wireless simulations with mobility patterns.

## Technologies Used

- **NS-2**: For wireless network simulations and AODV protocol.
- **C++17**: For Distance Vector routing implementation.
- **LaTeX**: For report generation.

## Prerequisites

- NS-2 installed.
- g++ with C++17 support.
- LaTeX toolchain.

## Installation/Setup

### NS-2

Install ns-allinone-2.36 or similar.

### C++

Ensure g++ supports C++17:

```bash
g++ --version
```

### LaTeX

```bash
sudo apt install texlive-latex-recommended
```

## Usage/Run Instructions

### Build Distance Vector

```bash
cd code
g++ -std=c++17 distance_vector.cpp -o distance_vector
./distance_vector sample_topo.txt --max-iter 50 --poison
```

### Run AODV Simulation

```bash
ns phase3_aodv.tcl
```

For mobility, use setdest to generate scenarios.

### Build Report

```bash
cd ../report
pdflatex rep.tex
```

## Repository Layout

| Folder | Description |
| ------ | ----------- |
| `code/` | C++ DV code, NS-2 TCL scripts |
| `report/` | LaTeX report source |
| `description/` | Assignment description |

## Results/Outputs

- **DV Output**: Routing tables, convergence with/without poison reverse.
- **AODV Traces**: NS-2 simulation logs, throughput, delay metrics.
- **Report PDF**: Analysis of routing behavior and wireless performance.

## Diagrams

**Wireless Topology**:

```mermaid
graph TD
    N1[Node 1] --> AODV[AODV Protocol]
    N2[Node 2] --> AODV
    N3[Node 3] --> AODV
    AODV --> Wireless[Wireless Links]
```

Mobile nodes with AODV routing.

## Authors

- Taha Majlesi

## Troubleshooting

- **Compilation errors**: Ensure C++17 flag and correct includes.
- **NS-2 not found**: Add to PATH.
- **Mobility issues**: Check setdest output for movement files.

---

This README provides a complete guide to Phase3. For further assistance, refer to the main repository README.


















