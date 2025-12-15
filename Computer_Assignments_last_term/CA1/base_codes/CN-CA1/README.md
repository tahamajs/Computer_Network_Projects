# CN CA1 - Bomberman Game with Socket Programming in QT

Welcome to the CN CA1 repository! This project is designed for teaching assistants and aims to guide students through the process of implementing socket programming in QT. The project focuses on a game similar to Bomberman, where students are required to implement both UDP and TCP communication protocols.

## Table of Contents

- [Introduction](#introduction)
- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## Introduction

This project is a part of the Computer Networks course and serves as a practical assignment for students. The goal is to develop a multiplayer game similar to Bomberman using QT framework and implement both UDP and TCP protocols for communication between the game clients and server.

## Features

- Multiplayer game similar to Bomberman
- Implementation of UDP and TCP protocols
- Real-time communication between clients and server
- User-friendly interface using QT framework

## Requirements

To run this project, you will need the following:

- QT framework (version 5.15 or later)
- C++ compiler
- CMake (optional, for building the project)

## Installation

Follow these steps to set up the project on your local machine:

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/CN-CA1-Bomberman.git
   ```
2. Navigate to the project directory:
   ```bash
   cd CN-CA1-Bomberman
   ```
3. Open the project in QT Creator or build it using CMake:
   ```bash
   mkdir build
   cd build
   cmake ..
   make
   ```

## Usage

1. Run the server:
   ```bash
   ./server
   ```
2. Run the client:
   ```bash
   ./client
   ```

## Project Structure

```
CN-CA1-Bomberman/
├── src/                # Source files for the project
│   ├── client/         # Client-side code
│   ├── server/         # Server-side code
│   ├── common/         # Common code for both client and server
├── include/            # Header files
├── assets/             # Game assets (images, sounds, etc.)
├── CMakeLists.txt      # CMake build script
└── README.md           # Project README file
```

## Contributing

We welcome contributions from everyone. If you have any suggestions or improvements, feel free to open an issue or submit a pull request.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for more details.

Some of images of the game :

Below is a complete answer incorporating your examples and explanations for each question:

---

![Alt text](Screenshot 2025-03-31 at
.png "Optional title")

Below is an extremely detailed explanation of each question. I’ll provide both an in-depth technical discussion and a more concise summary (a “dual” explanation) for each topic.

---

## 1. What is a Socket and What Role Does It Play in Establishing Network Communications Between Devices?

### In-Depth Explanation

A **socket** is a software abstraction that acts as one end of a two-way communication link between two programs running on a network. Conceptually, think of a socket as a telephone jack: just as a telephone jack connects your phone to the telephone network, a socket connects an application to the network.

* **Endpoint of Communication:**

  Each socket represents one endpoint of the communication. To establish a connection, two sockets are created—one at the sender and one at the receiver. Data is transmitted from one socket and received by the other.
* **IP Address and Port:**

  A socket is identified by a combination of an IP address (which specifies the host machine) and a port number (which distinguishes between multiple communication channels on that machine). For example, a socket might be identified as `192.168.1.10:8080`.
* **Abstraction from Hardware Details:**

  Sockets hide the complexities of the underlying hardware, protocols, and data packaging. They provide a standardized interface through which applications can read and write data without worrying about details such as packet fragmentation, routing, and error handling.
* **Role in Client-Server Communication:**

  In a typical client-server model, a server creates a socket and binds it to a specific port. The server then listens on this port for incoming connections. When a client creates its own socket and connects to the server’s IP:Port, the server accepts the connection, and a dedicated communication channel is established. This channel is used for bidirectional data transfer.
* **Real-World Example:**

  In one of our projects, we connected two separate game applications using sockets. One game acted as the server by creating a socket on a designated port. The other game, acting as a client, connected to that server socket. Once the connection was established, both games exchanged messages—such as player positions and game events—in real time.

### Concise Summary

A socket is an endpoint in network communication, identified by an IP address and port number. It abstracts the details of network protocols so applications can send and receive data easily. In client-server models, a server socket listens for connections while a client socket connects to it, enabling two-way data exchange.

---

## 2. How Do TCP and UDP Differ in Terms of Connection Management and Data Delivery Guarantees?

### In-Depth Explanation

**TCP (Transmission Control Protocol):**

* **Connection-Oriented:**

  TCP requires establishing a connection via a three-way handshake (SYN, SYN-ACK, ACK) before data can be exchanged. This handshake ensures that both the sender and receiver are ready.
* **Reliable Data Delivery:**

  TCP guarantees that data is delivered correctly and in order. It uses sequence numbers for packets and acknowledgments (ACKs) to ensure each packet is received. If a packet is lost or corrupted, TCP retransmits it.
* **Error Checking and Flow Control:**

  TCP performs error-checking (using checksums) and implements flow control and congestion control algorithms to adjust the transmission rate based on network conditions. This makes TCP robust but adds overhead.
* **Use Case Example:**

  In our project, when we connected two games using TCP, we observed that every game state update (like player movement or health changes) was delivered reliably, ensuring full synchronization even in challenging network conditions.

**UDP (User Datagram Protocol):**

* **Connectionless:**

  UDP does not establish a connection before data transfer. It simply sends packets (datagrams) without any handshake or connection management.
* **No Delivery Guarantees:**

  UDP does not confirm receipt of packets. There is no retransmission mechanism, and packets may arrive out of order or not at all.
* **Low Overhead:**

  Because UDP lacks reliability features, it has much lower overhead. This means data is transmitted with minimal delay—a crucial factor in real-time applications.
* **Real-World Example:**

  In one of our UDP-based games, we noticed that occasionally some position updates were lost. Although this sometimes caused temporary desynchronization, our design compensated for it by broadcasting the full game state every 100 milliseconds. This regular synchronization minimized the negative impact of any lost UDP packets.

### Concise Summary

TCP establishes a reliable, connection-oriented channel with error-checking and retransmission, ensuring that all data arrives correctly and in order—ideal for tasks where accuracy is critical. UDP sends data quickly without ensuring delivery or order, which is useful for real-time applications where speed is more important than absolute reliability.

---

## 3. In Which Scenarios Is TCP More Suitable Than UDP, and Vice Versa?

### In-Depth Explanation

**TCP is More Suitable When:**

* **Reliable Delivery is Crucial:**

  For applications such as file transfers, web browsing, or financial transactions, it’s essential that every byte of data is transmitted accurately and in order. In these cases, the overhead of TCP’s reliability mechanisms is acceptable.
* **Ordered Data Matters:**

  When the order of data is important (for example, commands in a multiplayer game that must be processed sequentially), TCP’s guaranteed ordering is beneficial.
* **Real-World Example in Our Project:**

  In our game project, when using TCP, we ensured that synchronization packets (containing player positions, health, etc.) reached their destination in the correct order. This prevented any mismatch or “desync” between players.

**UDP is More Suitable When:**

* **Low Latency is Paramount:**

  For applications like live streaming, VoIP, or fast-paced multiplayer games, a small packet loss is acceptable if it means lower latency. UDP’s minimal overhead allows for near-instantaneous data transmission.
* **Data is Time-Sensitive:**

  In scenarios where data quickly becomes outdated (e.g., real-time position updates in a game), waiting for a lost packet to be retransmitted (as TCP would do) would be more disruptive than simply moving on to the next update.
* **Real-World Example in Our Project:**

  In our UDP-based game, although some packets containing movement or state information were occasionally lost, this wasn’t a major issue. Since the game state was broadcast from the host every 100 milliseconds, any brief discrepancies were quickly corrected, making UDP a viable option for fast, real-time interactions.

### Concise Summary

TCP is better for scenarios requiring full reliability and ordered delivery, such as web browsing or critical data transfers. UDP is ideal for real-time applications (like online games or streaming) where speed and low latency are more important than ensuring every packet arrives.

---

## 4. Why Is UDP Commonly Chosen for Multiplayer Chats and Real-Time Games Like Bomberman?

### In-Depth Explanation

UDP is often preferred in real-time applications due to several key factors:

* **Minimal Latency:**

  Without the need for a connection handshake or retransmission of lost packets, UDP minimizes latency. In games like Bomberman, where player actions and positions are updated frequently, even a slight delay can significantly affect the user experience.
* **Tolerance for Packet Loss:**

  In fast-paced multiplayer games, the state of the game changes rapidly. If a packet is lost, its information becomes outdated almost immediately. The game is designed to update continuously (for example, every 100 milliseconds from the host), so any occasional packet loss has minimal impact on gameplay.
* **Lower Overhead:**

  With fewer protocol overheads (no need for error recovery, sequencing, or flow control), UDP allows more bandwidth for actual game data. This efficiency is critical in multiplayer scenarios where many packets are exchanged per second.
* **Application-Level Correction:**

  Many real-time games implement their own error-handling or state reconciliation mechanisms. For instance, our design includes broadcasting the full game state every 100 ms from the host. This ensures that even if a UDP packet is lost, subsequent updates will quickly resynchronize all clients.

### Concise Summary

UDP is chosen for real-time multiplayer games and chats because its low latency and minimal overhead make it ideal for fast, time-sensitive data transmission. While TCP guarantees reliability, its extra overhead and potential delays (due to retransmissions) are less desirable for fast-paced, real-time gaming where data quickly becomes obsolete.

---

![Alt text](Screenshot 2025-03-31 at 1.16.41 AM.png "Optional title")

![Alt text](Screenshot 2025-03-31 at 1.19.08 AM.png "Optional title")

---
