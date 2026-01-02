#!/usr/bin/env python3
import sys
from scapy.all import Ether, IP, UDP, Raw, sendp

DST_PORT = 9000

# MAC addresses from topology
H2_MAC = "00:00:00:00:02:02"

def main():
    if len(sys.argv) < 3:
        print("Usage: send.py <dst_ip> <message> [count]")
        sys.exit(1)

    dst_ip = sys.argv[1]
    message = sys.argv[2]
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 5

    payload = Raw(load=message.encode())
    pkt = Ether(dst=H2_MAC)/IP(dst=dst_ip)/UDP(dport=DST_PORT, sport=12345)/payload
    sendp(pkt, iface="eth0", count=count, inter=0.1, verbose=False)
    print(f"Sent {count} packets to {dst_ip}:{DST_PORT}")


if __name__ == "__main__":
    main()
