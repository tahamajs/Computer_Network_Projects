# UoA COMPSCI7039 - Computer Network Architecture Assignments

This directory contains assignments for the University of Auckland's COMPSCI7039 Computer Network Architecture course. The assignments cover web servers, reliable data transfer protocols, and routing algorithms.

## Contents:

### Assignment - 1

This assignment focuses on building a non-blocking web server.

- `Assignment/`: Contains the problem description in `Non-blocking Web Server.pdf`.
- `RFC 1945/`: Includes `rfc1945.txt`, which is likely a reference for HTTP/1.0 specification.
- `Solution/`: Contains the implementation of the web server.
  - `web_server.c`, `web_server`: C source code and executable for the web server.
  - `config.h`, `helpers.c`, `helpers.h`, `httpreq.h`: Helper files and header definitions.
  - `public/`: Contains `index.html`, the default web page served by the server.

### Assignment - 2

This assignment deals with reliable data transfer protocols, specifically Alternating Bit Protocol and Go-Back-N.

- `Analysis_Quiz/`: Contains `Practical 2_ (Analysis).pdf` for analysis related to the assignment.
- `Assignment/`: Contains the problem description in `Problem.pdf`.
- `Solution/`: Contains implementations of the protocols.
  - `AlternatingBit/`: C implementation of the Alternating Bit Protocol (`altbit.c`, `altbit.h`) along with an emulator (`emulator-for-alt-bit.c`, `emulator.h`).
  - `GBN/`: C implementation of the Go-Back-N Protocol (`gbn.c`), also with the emulator files.
  - `Oracle - AlternatingBit/`: Reference or oracle solution for Alternating Bit, including C programming hints.
  - `Oracle - GBN/`: Reference or oracle solution for Go-Back-N.

### Assignment - 3

This assignment focuses on routing algorithms, particularly Distance Vector and Poison Reverse.

- `Assignment/`: Contains the problem description in `Problem.pdf`.
- `ChangeConfigL/`: Scripts (`changeConfigL`, `changeConfigL1`, `ManualChangeConfigL`) for dynamically changing network configurations.
- `CodeOutput/`: Contains output logs for various routing simulations, including `DistanceVector_CodeOutputForChangeConfigL`, `PoisonReverse_CodeOutputForChangeConfigL1`, etc.
- `ConfigL/`: Configuration files (`configL`, `ManualConfigL`) for network topologies.
- `Output/`: Output logs from the simulations (`OutputL`, `OutputL1`).
- `Solution/`: Contains Python implementations of the routing algorithms.
  - `DistanceVector.py`: Python script for the Distance Vector routing algorithm.
  - `PoisonReverse.py`: Python script for the Distance Vector algorithm with Poison Reverse.
