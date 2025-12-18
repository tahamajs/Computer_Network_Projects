# CUHK CSCI4430 - Computer Networks Assignments

This directory contains assignments for the CUHK CSCI4430 Computer Networks course, covering topics from network topology, reliable transport protocols, routing, to P4 programming and content delivery networks.

## Contents:

### assignment-1

This assignment focuses on basic network topology setup.

- `assignment1_topology.png`: Image illustrating the network topology.
- `starter_code/`: Provides starter files including `answers.txt`, `assignment1_topology.py` for defining the topology, and `TODO_Makefile.txt`.

### assignment-2

This assignment appears to be a large project, likely involving a Content Delivery Network (CDN) or a similar complex network application.

- `cpp/`: Contains C++ source code and build files, including:
  - `src/common/`: Network utility functions and `LoadBalancerProtocol.h`.
  - `src/loadBalancer/`: C++ implementation for a load balancer.
  - `src/miProxy/`: C++ source for a proxy component.
- `deps/`: A comprehensive collection of dependencies including various header and source files, potentially for libraries like `cxxopts`, `pugixml`, and `spdlog`.
- `download_deps.sh`: Script to download project dependencies.
- `img/`: Contains numerous images (`link-cost.PNG`, `network-tab.png`, `our-architecture.png`, `our-CDN.png`, `proxy-overview.png`, `real-CDN.png`, `throttling-1.png`, `throttling-2.png`, `videoserver.png`, `youtube-auto.png`) illustrating network concepts, architecture, and performance.
- `sample_geography.txt`, `sample_round_robin.txt`: Sample configuration or data files.
- `util/`: Utility scripts.
- `videoserver/`: A Python-based video server application, including `videoserver.py`, `launch_videoservers.py`, static assets (CSS, JavaScript, HTML templates), and sample video files.

### assignment-3

This assignment seems to cover reliable transport protocols and router implementation.

- Image files (`base_case.PNG`, `improvement.PNG`, `improvement_2.PNG`) potentially showing performance improvements.
- `p1/`: Likely related to a reliable transport protocol (WTP) implementation.
  - `Makefile`: Build file.
  - `starter_files/`: Contains `crc32.h` and `PacketHeader.h`.
  - `WTP-base/`: Base implementation for a Reliable Transport Protocol.
- `p3/`: Focuses on router implementation.
  - `Makefile`: Build file.
  - Scripts (`clean_interface.sh`, `create_interface.sh`, `run_router.sh`).
  - Source files (`sr.c`, `sr.h`, `sr_arp.c`, `sr_arp.h`, `sr_forward.h`, `sr_if.h`, `sr_protocol.h`, `sr_resource.c`, `sr_resource.h`, `sr_router.h`, `sr_rt.c`, `sr_rt.h`) for implementing router functionalities, including ARP, forwarding, and routing table management.
  - Configuration files (`arp_cache`, `rtable`).

### estr.md

- A markdown file, potentially containing extended study notes or a report.
