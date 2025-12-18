# Computer Networks Lab Assignments

This directory contains a collection of lab assignments and projects related to Computer Networks, covering various fundamental concepts and programming exercises. The assignments primarily use C and C++ for implementing network functionalities, along with some documentation and notes.

## Contents:

### ARP_Assignment_22

This assignment focuses on the Address Resolution Protocol (ARP).

- `ARP_eth_frame/`: Contains C code for sending and replying to ARP requests at the Ethernet frame level, along with an image (`eth_header.png`) illustrating the Ethernet header.
- `ARP_header/`: Contains C code for handling ARP headers in requests and replies, with an image (`arp_header.png`) illustrating the ARP header.

### chat_server_group:Assignment_10

This assignment implements a group chat server and clients.

- Includes C++ source files (`a1.cpp`, `a2.cpp`, `a3.cpp`, `b1.cpp`, `b2.cpp`, `b3.cpp`, `s.cpp`) and their compiled executables.
- An `Output.mkv` file likely contains a demonstration of the chat application.

### CN-Notes-2021

This directory holds comprehensive notes and resources for Computer Networks.

- Various PowerPoint presentations (`.ppt`) on topics like ARP-RARP, Client-Server, DNS, FTP-TFTP, IP, SMTP, and TCP.
- PDF documents including a "CN THEORY PART.pdf", "CN-Notes-2021.pdf", "CNTextBook Larry L Peterson.pdf", "questions_related_to_ip_addresses.pdf".
- A subdirectory `raw sockets/` containing PDFs and C code examples related to raw socket programming (`Packet_Capture.c`, `Packet_Creation.c`, `rawsender.c`, `rawsockreceiver.c`).
- "UNIX Network Programming(Volume1,3rd).pdf" which is a classic textbook on network programming.

### Connection_Oriented_Socket_Prog_Assignment_13

This assignment explores connection-oriented socket programming using TCP.

- `Connection_oriented_execv/`: C programs (`s.c`, `c1.c`, `c2.c`) demonstrating server-client communication using `execv`.
- `Connection_oriented_fork/`: C programs (`s.c`, `c1.c`, `c2.c`) demonstrating server-client communication using `fork` for concurrent handling.
- `Connection_oriented_threads/`: C programs (`s.c`, `c1.c`, `c2.c`) demonstrating server-client communication using threads for concurrency.
- `Iterative_connection_oriented_service/`: C programs (`s.c`, `c.c`) for an iterative connection-oriented server.

### Device_driver_Assignment_11

This assignment focuses on Linux device driver development.

- `basic/`: A basic character device driver example with its source (`basic.c`) and Makefile.
- `chardev/`: A more elaborate character device driver example with source (`chardev.c`) and Makefile.
- `Device-Dirvers-2/`: Contains various custom device driver examples and related files, including keyboard and LED drivers, and examples for interacting with VRAM.
- `Devvice-Drivers-3/`: Contains PDF documents and presentations on Linux Device Drivers, including "LDD3e.pdf" (Linux Device Drivers, 3rd Edition).
- `KR - Device - Driver - Delights-I/`: More presentations and code examples related to device drivers.

### End_lab_exam

Contains materials for an end-semester lab exam.

- `CN-EndSem-Lab-2021-Qs-1-8 and Q14.pdf`, `CN-EndSem-Lab-2021Qs-9-13.pdf`: Exam question papers.
- `ques_1/`: Solutions or code related to Question 1, including C/C++ source files for client/server programs (`capitalize.c`, `client.c`, `math.cpp`, `n2.c`, `nitnetd.c`, `supserver.c`) and illustrative PNG images.

### Everything till now:Assignment_7

This directory seems to contain a cumulative assignment covering various topics up to Assignment 7.

- Includes C/C++ client-server programs (`C1.c`, `C2.c`, `D.c`, `S.c`) and their executables.
- An `Output.mkv` file, possibly a screen recording of the assignment demonstration.

### fd_pass_NITW_News_Assignment_17

This assignment explores file descriptor passing and a "NITW News" application.

- `fd_pass/`: C programs (`alt_server.c`, `server.c`, `tcp_client1.c`, `tcp_client2.c`, `udp_client.c`) demonstrating file descriptor passing between processes.
- `NITW_News/`: C/C++ programs (`document.c`, `editor.c`, `live_telecaster.cpp`, `news_reader1.c`, `news_reader2.cpp`, `reporter.c`, `screen.cpp`) likely implementing a news reporting and reading system.

### Hamming_code_RPC_Assignment_19

This assignment covers Hamming codes for error correction and Remote Procedure Calls (RPC).

- `Hamming_Code/`: C++ implementations for Hamming code generation (`hamming_code_gen.cpp`) and checking (`hamming_code_check.cpp`), along with illustrative PNG images.
- `rpc/`: Contains several RPC examples:
  - `rpc_calc/`: RPC implementation for a calculator service.
  - `rpc_math/`: RPC implementation for mathematical operations.
  - `rpc_practice/`: General RPC practice examples, including a digit sum service.
  - `rpc_squaring/`: RPC implementation for a squaring service.
  - `test/`: A test directory with RPC squaring examples.
- `RPC-notes.pdf`: Documentation or notes related to RPC.

### INETD_Assignment_18

This assignment focuses on the `inetd` super-server.

- `dynamic_inetd/`: C/C++ programs (`capitalize.c`, `client.c`, `math.cpp`, `notify.c`, `supserver.c`) configured to run under a dynamic `inetd` setup.
- `inetd/`: C/C++ programs (`capitalize.c`, `client.c`, `math.cpp`, `supserver.c`) configured to run under a standard `inetd` setup.

### IO_Multiplexing: Assignment_4

This assignment explores I/O multiplexing techniques like `select` and `poll`.

- Includes C/C++ programs (`code.cpp`, `poll_basic.cpp`, `poll_test_1.cpp`, `poll_test_2.cpp`, `poll_test_3.cpp`) demonstrating `poll` for handling multiple I/O streams.
- Client-server implementations (`q3_client1.cpp`, `q3_client2.cpp`, `q3_server.cpp`, `q4_client.cpp`, `q4_server.cpp`) for concurrent communication using I/O multiplexing.

### m-n-server-client-NITW-Passport_Assignment_21

This assignment features a many-to-many server-client model, possibly related to a "NITW Passport" system.

- `m-n-serv_cli/`: C programs (`client.c`, `server.c`) for a many-to-many client-server communication, with an `image.png` likely illustrating the architecture.

### Message Queues: Assignment_8

This assignment delves into inter-process communication using message queues.

- Various C programs (`q1_basic_p1.c`, `q1_basic_p2.c`, `q2_p2p_p1.c`, `q2_p2p_p2.c`, `q3_all_info_p1.c`, `q3_all_info_p2.c`) demonstrating basic message queue operations, peer-to-peer communication, and retrieving message information.
- `q4_series_transfer/`: C programs (`p1.c` to `p4.c`) for transferring data in a series using message queues.
- `q5_chat_server/`: C programs (`s.c`, `c1.c`, `c2.c`, `c3.c`) implementing a chat server using message queues.

### Mid_exam

Contains materials for a mid-semester lab exam.

- `Q1/`: C/C++ programs (`aos.c`, `client.c`, `s1.c` to `s4.c`) for different client-server scenarios, along with output images.
- `Q2/`: C/C++ programs (`at.c`, `client.c`, `j.c`, `r1.c` to `r3.c`) for another set of client-server problems, with an illustrative image.

### Minor_exam

Contains materials for a minor lab exam.

- `187203_q2/`: C++ programs (`q2_c1.cpp`, `q2_c2.cpp`, `q2_c3.cpp`, `server.cpp`) for a multi-client server problem, with an `output.png`.
- Other C++ programs (`q3_p1.cpp` to `q3_p6.cpp`) for various problems.

### Pipes: Assigment_3

This assignment focuses on inter-process communication using pipes.

- Various C/C++ programs (`q1.cpp`, `q2.cpp`, `q3.cpp`, `q4.c`, `q4_p2.c`, `q5.cpp`, `q5_p2.cpp`, `q6.c`, `q6_p2.c`, `q71.c`, `q72.c`, `q73.c`, `q74.c`) demonstrating different pipe usage scenarios.

### RAW_Sockets_Assignment_20

This assignment explores programming with raw sockets.

- The directory contains various C programs and PNG images related to raw socket programming. (Details were truncated in `ls` output, but based on the name, it's about raw sockets).

### readv() & writev(): Assignment_9

This assignment covers `readv()` and `writev()` for vectorized I/O.

- Contains client and server programs demonstrating the use of `readv()` and `writev()`. (Details were truncated in `ls` output).

### select_Assignment_14

This assignment focuses on the `select()` system call for I/O multiplexing.

- `Client-server/`: C programs (`client.c`, `server.c`) implementing a basic client-server model using `select()`.

### Semaphores_execv_fork:Assignment_2

This assignment explores process synchronization using semaphores in conjunction with `fork()` and `execv()`.

- C/C++ programs (`q1.c`, `q2_p1.c`, `q2_p2.c`, `q3_p1.cpp`, `q3_p2.cpp`) demonstrating semaphore usage for synchronization, along with text files (`file.txt`, `mytext.txt`).

### Semaphores_fork: Assignment_1

This assignment covers basic process synchronization using semaphores with `fork()`.

- C/C++ programs (`q1.cpp`, `q2.c`, `q3.c`, `q4.cpp`) illustrating different semaphore and `fork()` scenarios.

### Signals_detail: Assignment_6

This assignment provides a detailed exploration of Unix signals.

- `Group_id/`: C programs (`group_id.c`, `group_id_p2.c`, `group_id_p3.c`, `group_id_p4.c`) demonstrating signal handling related to process groups.
- `sigaction_and_siginfo/`: C programs (`know_process.c`, `know_process_p2.c`) exploring `sigaction` and `siginfo` for advanced signal handling.
- `Thread signalling/`: C programs (`thread_signals.c`) demonstrating signal handling in a threaded environment.
- `Thread_signalling_2/`: Further C programs (`thread_signal_p1.c`, `thread_signal_p2.c`) on thread signaling.

### Signals: Assignment_5

This assignment introduces fundamental concepts of Unix signals.

- C/C++ programs (`raise.c`, `sig_shm_p1.c`, `sig_shm_P2.c`, `sigintdefault.cpp`, `sigintdefault_2.cpp`, `user_signals.c`) covering signal raising, signal handling with shared memory, default signal actions, and user-defined signals.

### UDP_Assignment_15

This assignment focuses on User Datagram Protocol (UDP) programming.

- `Basic/`: C programs (`client.c`, `server.c`) for basic UDP client-server communication.
- `client-server-chat/`: C programs (`client.c`, `server.c`) implementing a UDP-based chat client and server.
- `tcp-udp-select/`: C programs (`server.c`, `tcp_client.c`, `udp_client.c`) demonstrating a server handling both TCP and UDP clients using `select()`.
- `tcpn-udp1-select/`: More advanced C programs (`server.c`, `tcp_client1.c`, `tcp_client2.c`, `udp_client.c`) for a server handling multiple TCP and UDP clients with `select()`.

### Unix_Domain_Sockets_Assignment_16

This assignment covers inter-process communication using Unix Domain Sockets.

- The directory contains C programs and a text file related to Unix Domain Sockets. (Details were truncated in `ls` output).
