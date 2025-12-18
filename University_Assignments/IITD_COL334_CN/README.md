# IITD COL334 Computer Networks Course Materials

This directory contains assignments and course materials for the COL334 Computer Networks course at IIT Delhi. The assignments cover fundamental networking concepts, including internet architecture, distributed file transfer, and reliable data transfer with congestion control.

## Contents:

### Assignments

This subdirectory holds all the graded assignments for the course.

#### Assignment1 - Internet Architecture

This assignment explores various aspects of internet architecture, including network measurement and packet analysis.

- `1_internet_architecture.pdf`: Problem statement for Assignment 1.
- `maxping.py`: Python script for conducting maximum ping experiments.
- `Peering Experiments/`: Contains data files (`.txt`) from peering experiments with various global locations (e.g., Beijing, Lagos, Luxembourg, Manama) and major services (Facebook, Google).
- `Report/`: LaTeX source and compiled PDF (`main.pdf`) for the assignment report.
  - `InternetArchitecture.tex`, `NetworkAnalysis.tex`, `PacketAnalysis.tex`: LaTeX sections of the report.
  - `images/`: Contains various PNG images illustrating network analysis results (e.g., DNS, HTTP, TCP traces for different locations).
  - `Makefile`: For compiling the LaTeX report.
- `traceroute.py`: Python script for performing traceroute experiments.
- `Wireshark/`: Contains Wireshark capture files (`.pcapng`) for network traffic analysis (e.g., `act4d.pcapng`, `iitd.pcapng`, `indianexpress.pcapng`).

#### Assignment2 - Distributed File Transfer

This assignment focuses on implementing a distributed file transfer system.

- `2_distributed_file_download_-_changes.pdf`, `2_distributed_file_download.pdf`: Problem statements for Assignment 2 (including updates).
- `Graphs/`: Contains various PNG images and text files (`.txt`) visualizing the performance and behavior of the distributed file transfer system under different configurations and with different numbers of participants (e.g., `All_Members.png`, `Anish.png`, `Comparison.png`).
- `Master Final.py`: Python script for the master component of the distributed system.
- `mock_vayu_server.py`: A mock server script, possibly for testing.
- `Report.pdf`: The report for Assignment 2.
- `Slave Final.py`, `Slave_Final_0.py`, `Slave_Final_1.py`: Python scripts for slave components of the distributed system.

#### Assignment3 - Reliable Data Transfer with Congestion Control

This assignment involves implementing a reliable data transfer protocol with congestion control mechanisms.

- `Assignment3.pdf`: Problem statement for Assignment 3.
- `Checkpoint1/`: First checkpoint of the assignment.
  - `Graphs/`: Contains text files (`receivetime.txt`, `receivetimemain.txt`, `sendtime.txt`, `sendtimemain.txt`) and PNG images (`Sequence Number Trace.png`, `Zoomed in Sequence Number Trace.png`) for plotting and visualizing sequence number traces.
  - `main4final.py`: Python script for the main implementation.
  - `plotting.py`: Python script for generating plots.
  - `Report.pdf`: Report for Checkpoint 1.
- `Checkpoint2/`: Second checkpoint of the assignment, focusing on congestion control.
  - `AIMD6.py`: Python script implementing an AIMD (Additive Increase, Multiplicative Decrease) congestion control algorithm.
  - `Graphs/`: Contains various JPG images (`local burst.jpg`, `local SNT zoomed.jpg`, etc.) visualizing congestion control behavior.
  - `plotting.py`: Python script for generating plots.
  - `Reliable_Data_Transfer.pdf`: Documentation or report for reliable data transfer.
- `Checkpoint3/`: Third checkpoint, continuing with congestion control.
  - `AIMD6.py`: Python script for AIMD.
  - `plotting.py`: Python script for plotting.
  - `Reliable_Data_Transfer.pdf`: Documentation or report.
- `server/`: Contains server-side components including `big.txt` (a large file for transfer), `ClientConn.class`, and `UDPServer.class` (Java compiled classes).

### Readme.md

- A top-level README for the assignments directory.

### Computer Networking \_ A Top Down Approach, 7th, converted.pdf

- A PDF version of the textbook "Computer Networking: A Top-Down Approach" (7th edition).
