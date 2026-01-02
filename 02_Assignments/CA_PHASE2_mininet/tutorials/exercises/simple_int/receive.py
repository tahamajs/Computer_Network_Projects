#!/usr/bin/env python3
from scapy.all import sniff, Packet, BitField, ShortField, IntField, UDP

DST_PORT = 9000

class IntShim(Packet):
    name = "INT_SHIM"
    fields_desc = [
        BitField("int_type", 0, 8),
        BitField("count", 0, 8),
        ShortField("reserved", 0),
    ]

class IntHop(Packet):
    name = "INT_HOP"
    fields_desc = [
        IntField("switch_id", 0),
        IntField("qdepth", 0),
        ShortField("egress_port", 0),
        ShortField("_pad", 0),
    ]

# Bind layers for parsing
from scapy.all import bind_layers
bind_layers(UDP, IntShim, dport=DST_PORT)
bind_layers(IntShim, IntHop)
bind_layers(IntHop, IntHop)


def handle(pkt):
    if not pkt.haslayer(IntShim):
        return

    shim = pkt[IntShim]
    count = shim.count
    hops = []
    layer = shim
    for _ in range(count):
        layer = layer.payload
        if not isinstance(layer, IntHop):
            break
        hops.append(layer)

    if not hops:
        return

    print("--- INT packet received ---")
    total_q = 0
    for h in hops:
        print(f"Switch ID: {h.switch_id} | Queue Depth: {h.qdepth} | Output Port: {h.egress_port}")
        total_q += h.qdepth
    avg_q = total_q / len(hops)
    print(f"Average Queue Depth: {avg_q:.2f}\n")


def main():
    print(f"Sniffing on eth0 for UDP dport {DST_PORT} (INT packets)...")
    sniff(iface="eth0", filter=f"udp and dst port {DST_PORT}", prn=handle, store=False)


if __name__ == "__main__":
    main()
