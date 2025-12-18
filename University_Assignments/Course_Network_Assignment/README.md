# Course Network Assignments

This directory contains assignments for a Computer Networks course, covering topics from basic client-server communication to advanced routing protocols and P4 programming.

## Contents:

### assignment1

This assignment focuses on fundamental client-server communication.

- `client_server/`: Contains client and server implementations in both C (`client-c.c`, `server-c.c`) and Python (`client-python.py`, `server-python.py`). It also includes a `Makefile` for compiling the C programs and a `test_client_server.sh` script for testing.

### assignment2

This assignment deals with reliable data transfer, likely implementing a custom transport protocol.

- `README.md`: Specific README for this assignment.
- `RTP-base/`: Contains Python scripts for a Reliable Transport Protocol (RTP) base implementation, including an `ack_responder.py` and `sender.py`.
- `sender_receiver/`: Contains Python scripts for sender and receiver components (`sender.py`, `receiver.py`) along with utility functions (`util.py`).
- Image files (`base_case.PNG`, `improvement.PNG`, `improvement_2.PNG`) likely show performance or behavior of the protocol.
- `recv_out.txt`: Output from the receiver.

### assignment3

This assignment explores routing protocols, specifically Distance Vector (DV) and Link State (LS) routing.

- Python implementations of `DVrouter.py` and `LSrouter.py`.
- Supporting files: `client.py`, `link.py`, `network.py`, `packet.py`, `router.py`, `visualize_network.py`.
- Network topology definition files in JSON format (`01_small_net.json` to `06_pg242_net_events.json`).
- `test_scripts/`: Contains `test_dv_ls.sh` for testing the routing implementations.

### assignment4

This assignment introduces P4 programming for software-defined networking.

- `exercises/`: Contains P4 programs (`acl.p4`, `load_balance.p4`) and associated files (`Makefile`, `receive.py`, `send.py`, `topology.json`, `s1-acl.json`, `s1-lb.json`) for implementing Access Control Lists (ACL) and Load Balancing.
- `P4_tutorial.pdf`, `p4-cheat-sheet.pdf`: Learning resources for P4.
- `scripts/`: Bootstrap scripts (`root-bootstrap.sh`, `user-bootstrap.sh`).
- `test.sh`: Script for testing the P4 exercises.
- `utils/`: Utility scripts and libraries for P4 Mininet environment, including `p4_mininet.py`, `p4apprunner.py`, `p4runtime_lib/` (containing `bmv2.py`, `helper.py`, `simple_controller.py`, `switch.py`, etc.).
- `Vagrantfile`: Configuration for a Vagrant virtual environment.

### config_files

- Contains miscellaneous configuration files such as `dot_emacs` and `jupyter_notebook_config.py`.

### Vagrantfile

- A top-level Vagrantfile for setting up development environments for the assignments.
