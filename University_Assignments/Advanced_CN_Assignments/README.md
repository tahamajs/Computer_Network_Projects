# Advanced Computer Networks Assignments

This directory contains advanced assignments related to computer networks, focusing on topics such as DNS resolution, DNSSEC, network traffic analysis, and network topology/routing.

## Contents:

### HW1_DNS_Resolution_and_DNSSEC

This assignment focuses on DNS resolution and DNSSEC implementation. It includes:

- `assignment1.pdf`: Assignment description.
- `dns_resolver.py`: Python script for DNS resolution.
- `dnssec.py`: Python script for DNSSEC implementation.
- `mydig`, `mydnssec`: Custom tools for DNS queries and DNSSEC validation.
- `utils.py`: Utility functions.
- `DNSSEC Implementation.txt`: Notes or documentation related to DNSSEC implementation.
- Output files (`dnssec_verisigninc_A.out`, `mydig_output.txt`, `mydig_run_output.txt`, `mydnssec_run_output.txt`).
- `PartC.pdf`: Specific part C of the assignment.
- `README.txt`: Additional README for this specific homework.

### HW2_Network_Traffic_Analysis

This assignment involves analyzing network traffic using pcap files. It is divided into several parts:

- `Assignment2_.pdf`: Assignment description.
- **Part A**: Focuses on TCP traffic analysis.
  - `analysis_pcap_tcp.py`: Python script for TCP pcap analysis.
  - `assignment2.pcap`: PCAP file for analysis.
  - `PartA.txt`: Analysis results or notes for Part A.
  - `README.txt`: README for Part A.
- **Part B**: Further TCP traffic analysis.
  - `analysis_pcap_tcp.py`: Python script for TCP pcap analysis.
  - `assignment2.pcap`: PCAP file for analysis.
  - `PartB.txt`: Analysis results or notes for Part B.
  - `README.txt`: README for Part B.
- **Part C**: Focuses on HTTP traffic analysis.
  - `analysis_pcap_http.py`: Python script for HTTP pcap analysis.
  - `http_1080.pcap`, `tcp_1081.pcap`, `tcp_1082.pcap`: PCAP files for analysis.
  - `PartC.txt`: Analysis results or notes for Part C.
  - `README.txt`: README for Part C.
- **Part D**: Additional part of the assignment.
  - `PartD.pdf`: Assignment description for Part D.

### HW3_Network_Topology_and_Routing

This assignment covers network topology setup and routing protocols. It includes:

- `homework3.pdf`: Assignment description.
- **Part A**: Network topology setup with routing configurations.
  - `configs/`: Directory containing router configurations (`ospfd.conf`, `zebra.conf` for R1-R4).
  - `topo.py`: Mininet topology script.
  - `run.py`, `run_noninteractive.py`, `script`: Scripts for running the topology.
  - `PartA.pdf`: Assignment description for Part A.
- **Part B**: Further network topology and routing exercises.
  - `topo.py`: Mininet topology script.
  - `start.py`, `start_noninteractive.py`: Scripts for starting the topology.
  - `PartB.pdf`: Assignment description for Part B.
- **Part C**: Detailed analysis of routing tables and network states.
  - `C1/`, `C2/`, `C3/`: Directories containing host and router output logs, IP configurations, neighbor information, server scripts, and routing tables.
  - `PartC.pdf`: Assignment description for Part C.
- `report.tex`: LaTeX source for the assignment report.
- `results/`: Directory containing various log files from experiments.
- `run_all_hw3.sh`: Shell script to run all parts of HW3.
