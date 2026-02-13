# 📡 CA_PHASE2_mininet — P4 with Mininet Experiments

[![P4](https://img.shields.io/badge/P4-Programming-blue)](https://p4.org/) [![Mininet](https://img.shields.io/badge/Mininet-Network_Emulator-green)](http://mininet.org/) [![BMv2](https://img.shields.io/badge/BMv2-Behavioral_Model-orange)](https://github.com/p4lang/behavioral-model)

> **🎯 Goal**: Implement In-band Network Telemetry (INT) with cumulative statistics using P4 programmable switches, evaluate queue depths for UDP vs TCP traffic in a Mininet topology.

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

This project implements In-band Network Telemetry (INT) with cumulative statistics using P4 programmable switches. It demonstrates INT by collecting hop-by-hop queue depths, comparing UDP and TCP traffic behavior in a simple topology using Mininet and BMv2.

The implementation includes P4 switch code for INT header insertion, Python scripts for sending/receiving INT packets, and analysis of queue statistics.

## Technologies Used

- **P4 Programming Language**: For switch logic and INT implementation.
- **BMv2 (Behavioral Model)**: Software switch for P4 programs.
- **Mininet**: Network emulator for topology creation.
- **Python 3 with Scapy**: For packet generation and INT parsing.

## Prerequisites

- P4 Virtual Machine with BMv2, Mininet, and p4run installed.
- Python 3 with Scapy.

## Installation/Setup

### Transfer Project

Copy the `Codes/` directory to your P4 VM:

```bash
scp -r Codes/ p4@<VM_IP>:~/simple_int/
```

### Navigate and Verify

```bash
cd ~/simple_int/
ls -la
# Should see: p4app.json, simple_int.p4, send.py, receive.py, s1-runtime.json, s2-runtime.json
```

## Usage/Run Instructions

### Start Network

Launch p4run:

```bash
sudo p4run
```

Expected: Mininet prompt `mininet>`.

### Run Receiver

On h2:

```bash
mininet> h2 python3 receive.py
```

### Send UDP Traffic

From h1:

```bash
mininet> h1 python3 send.py 10.0.2.2 "INT test" 5
```

Observe INT data on h2.

### TCP Traffic

Start iperf server on h2:

```bash
mininet> h2 iperf -s -p 5001
```

Client on h1:

```bash
mininet> h1 iperf -c 10.0.2.2 -p 5001 -t 10
```

Compare queue depths.

### Check Registers

Access switch CLI:

```bash
mininet> sh simple_switch_CLI --thrift-port 9090
RuntimeCmd: register_read pkt_count_reg 0
RuntimeCmd: register_read qdepth_sum_reg 0
```

## Repository Layout

| File | Description |
| ---- | ----------- |
| `p4app.json` | P4 app configuration |
| `simple_int.p4` | P4 switch code with INT logic |
| `send.py` | Python script to send UDP packets |
| `receive.py` | Python script to receive and parse INT packets |
| `s1-runtime.json` | Runtime config for switch 1 |
| `s2-runtime.json` | Runtime config for switch 2 |

## Results/Outputs

- **INT Data**: Hop-by-hop queue depths, average queue depth per packet.
- **Screenshots**: Startup, UDP INT, TCP INT, registers.
- **Registers**: Cumulative packet count and queue depth sum.

UDP shows higher/variable queue depths; TCP shows lower/stable depths.

## Diagrams

**Topology**:

```mermaid
graph LR
    H1[h1] --> S1[Switch 1]
    S1 --> S2[Switch 2]
    S2 --> H2[h2]
```

Simple linear topology with two switches.

## Authors

- Taha Majlesi

## Troubleshooting

- **p4run not found**: Ensure P4 VM with tools installed.
- **Permission denied**: Use sudo for p4run.
- **No INT packets**: Check receive.py running, correct IP/port.
- **Python errors**: Install Scapy with `pip3 install scapy`.

---

This README provides a complete guide to the CA_PHASE2_mininet project. For further assistance, refer to the main repository README.
