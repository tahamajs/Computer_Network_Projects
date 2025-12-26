#!/usr/bin/env python3
"""Simple ACK responder to test RTP-base sender end-to-end.

Usage: python ack_responder.py [listen_port]
"""
import sys
import socket

from util import PacketHeader, compute_checksum

# Packet types used by RTP-base sender
TYPE_START = 0
TYPE_END = 1
TYPE_DATA = 2
TYPE_ACK = 3


def responder(listen_port):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", listen_port))
    print(f"ACK responder listening on 127.0.0.1:{listen_port}")

    while True:
        pkt, addr = s.recvfrom(4096)
        if not pkt:
            continue
        try:
            hdr = PacketHeader(pkt[:16])
        except Exception as e:
            print(f"Failed to parse packet header: {e}")
            continue
        payload = pkt[16 : 16 + hdr.length]

        # Verify checksum (best-effort)
        pkt_checksum = hdr.checksum
        hdr.checksum = 0
        try:
            computed = compute_checksum(hdr / payload)
        except Exception:
            computed = None
        if pkt_checksum != computed:
            print(
                f"Warning: checksum mismatch for pkt type {hdr.type} seq {hdr.seq_num}"
            )

        # Decide ACK seq number
        if hdr.type == TYPE_START or hdr.type == TYPE_END:
            ack_seq = hdr.seq_num
        elif hdr.type == TYPE_DATA:
            # Sender expects cumulative ACK with next expected seq_num
            ack_seq = hdr.seq_num + 1
        else:
            # ignore unknown packet types
            continue

        ack = PacketHeader(type=TYPE_ACK, seq_num=ack_seq, length=0, checksum=0)
        ack.checksum = compute_checksum(ack / b"")
        s.sendto(bytes(ack), addr)
        print(f"Sent ACK seq={ack_seq} to {addr}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python ack_responder.py [listen_port]")
    port = int(sys.argv[1])
    responder(port)





















