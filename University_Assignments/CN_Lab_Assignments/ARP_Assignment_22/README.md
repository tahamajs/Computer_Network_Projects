# ARP Assignment (ARP_Assignment_22)

This assignment focuses on implementing the Address Resolution Protocol (ARP) using raw sockets in C. It includes programs to send ARP requests and respond to them.

## Directory Structure

- `ARP_eth_frame/`: Contains an earlier version of the ARP send/reply programs, likely focusing on Ethernet frame manipulation.
- `ARP_header/`: Contains the more complete versions of the ARP send/reply programs, focusing on ARP header construction and parsing. This is the primary directory for the completed assignment.
  - `send.c`: Program to send an ARP request.
  - `reply.c`: Program to listen for ARP requests and send ARP replies.
  - `arp_header.png`: Diagram related to ARP header.
- `eth_header.png`: Diagram related to Ethernet header.

## Compilation

To compile the `send` and `reply` programs in the `ARP_header` directory, navigate to the `ARP_header` directory and use a C compiler (like GCC):

```bash
gcc -o send send.c
gcc -o reply reply.c
```

## Usage

### ARP Request Sender (`send`)

The `send` program sends an ARP request for a target IP address.

**Syntax:**

```bash
sudo ./send <interface> <source_ip> <target_ip>
```

**Example:**

```bash
sudo ./send eno1 192.168.1.100 192.168.1.1
```

- `<interface>`: The network interface to send the ARP request through (e.g., `eno1`, `eth0`, `wlan0`).
- `<source_ip>`: The IP address of the sender.
- `<target_ip>`: The IP address of the host for which to resolve the MAC address.

**Note:** Running this program requires root privileges because it uses raw sockets.

### ARP Reply Listener/Responder (`reply`)

The `reply` program listens for incoming ARP requests on a specified interface. If it receives an ARP request where the target IP matches its own IP address, it constructs and sends an ARP reply.

**Syntax:**

```bash
sudo ./reply <interface>
```

**Example:**

```bash
sudo ./reply eno1
```

- `<interface>`: The network interface to listen on (e.g., `eno1`, `eth0`, `wlan0`).

**Note:** Running this program requires root privileges because it uses raw sockets.
