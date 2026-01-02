// Simple INT with cumulative registers
// Target: v1model

#include <core.p4>
#include <v1model.p4>

const bit<16> UDP_INT_DST_PORT = 9000;
const bit<8>  INT_TYPE_SIMPLE  = 1;
const bit<8>  MAX_INT_HOPS     = 8;

// INT headers
header int_shim_t {
    bit<8>  int_type;
    bit<8>  count;       // number of hop entries
    bit<16> reserved;
}

header int_hop_t {
    bit<32> switch_id;
    bit<32> qdepth;
    bit<16> egress_port;
    bit<16> _pad;
}

// Ethernet / IPv4 / UDP
header ethernet_t {
    bit<48> dstAddr;
    bit<48> srcAddr;
    bit<16> etherType;
}

header ipv4_t {
    bit<4>  version;
    bit<4>  ihl;
    bit<8>  diffserv;
    bit<16> totalLen;
    bit<16> identification;
    bit<3>  flags;
    bit<13> fragOffset;
    bit<8>  ttl;
    bit<8>  protocol;
    bit<16> hdrChecksum;
    bit<32> srcAddr;
    bit<32> dstAddr;
}

header udp_t {
    bit<16> srcPort;
    bit<16> dstPort;
    bit<16> length_;
    bit<16> checksum;
}

struct metadata_t {
    bit<32> switch_id;
}

struct headers_t {
    ethernet_t ethernet;
    ipv4_t     ipv4;
    udp_t      udp;
    int_shim_t int_shim;
    int_hop_t  int_hop[MAX_INT_HOPS];
}

// Registers for cumulative stats (per device)
register<bit<32>>(1) pkt_count_reg;
register<bit<32>>(1) qdepth_sum_reg;

// Standard parser
parser MyParser(packet_in packet,
                out headers_t hdr,
                inout metadata_t meta,
                inout standard_metadata_t standard_metadata) {
    state start {
        packet.extract(hdr.ethernet);
        transition select(hdr.ethernet.etherType) {
            0x0800: parse_ipv4;
            default: accept;
        }
    }

    state parse_ipv4 {
        packet.extract(hdr.ipv4);
        transition select(hdr.ipv4.protocol) {
            17: parse_udp; // UDP
            default: accept;
        }
    }

    state parse_udp {
        packet.extract(hdr.udp);
        transition select(hdr.udp.dstPort) {
            UDP_INT_DST_PORT: check_int_shim;
            default: accept;
        }
    }

    // Check if INT shim is present by looking at int_type field
    state check_int_shim {
        transition select(packet.lookahead<bit<8>>()) {
            INT_TYPE_SIMPLE: parse_int_shim;  // INT type 1 means INT headers present
            default: accept;  // No INT headers yet, just payload
        }
    }

    state parse_int_shim {
        packet.extract(hdr.int_shim);
        transition select(hdr.int_shim.count) {
            0: accept;
            default: parse_int_hops;
        }
    }

    state parse_int_hops {
        transition select(hdr.int_shim.count) {
            1: parse_hop1;
            2: parse_hop2;
            3: parse_hop3;
            4: parse_hop4;
            5: parse_hop5;
            6: parse_hop6;
            7: parse_hop7;
            8: parse_hop8;
            default: accept;
        }
    }

    // Unrolled extraction for simplicity
    state parse_hop1 { packet.extract(hdr.int_hop[0]); transition accept; }
    state parse_hop2 { packet.extract(hdr.int_hop[0]); packet.extract(hdr.int_hop[1]); transition accept; }
    state parse_hop3 { packet.extract(hdr.int_hop[0]); packet.extract(hdr.int_hop[1]); packet.extract(hdr.int_hop[2]); transition accept; }
    state parse_hop4 { packet.extract(hdr.int_hop[0]); packet.extract(hdr.int_hop[1]); packet.extract(hdr.int_hop[2]); packet.extract(hdr.int_hop[3]); transition accept; }
    state parse_hop5 { packet.extract(hdr.int_hop[0]); packet.extract(hdr.int_hop[1]); packet.extract(hdr.int_hop[2]); packet.extract(hdr.int_hop[3]); packet.extract(hdr.int_hop[4]); transition accept; }
    state parse_hop6 { packet.extract(hdr.int_hop[0]); packet.extract(hdr.int_hop[1]); packet.extract(hdr.int_hop[2]); packet.extract(hdr.int_hop[3]); packet.extract(hdr.int_hop[4]); packet.extract(hdr.int_hop[5]); transition accept; }
    state parse_hop7 { packet.extract(hdr.int_hop[0]); packet.extract(hdr.int_hop[1]); packet.extract(hdr.int_hop[2]); packet.extract(hdr.int_hop[3]); packet.extract(hdr.int_hop[4]); packet.extract(hdr.int_hop[5]); packet.extract(hdr.int_hop[6]); transition accept; }
    state parse_hop8 { packet.extract(hdr.int_hop[0]); packet.extract(hdr.int_hop[1]); packet.extract(hdr.int_hop[2]); packet.extract(hdr.int_hop[3]); packet.extract(hdr.int_hop[4]); packet.extract(hdr.int_hop[5]); packet.extract(hdr.int_hop[6]); packet.extract(hdr.int_hop[7]); transition accept; }
}

// Checksum verification (IPv4)
control MyVerifyChecksum(inout headers_t hdr, inout metadata_t meta) {
    apply { /* skip; BMv2 does not require verify here */ }
}

// Ingress
control MyIngress(inout headers_t hdr,
                  inout metadata_t meta,
                  inout standard_metadata_t standard_metadata) {
    // Per-switch ID is injected via a table to avoid relying on non-existent standard_metadata.switch_id
    action set_switch_id(bit<32> sid) {
        meta.switch_id = sid;
    }

    table switch_id_table {
        actions = {
            set_switch_id;
            NoAction;
        }
        size = 1;
        default_action = NoAction();
    }

    // Simple L2 forwarding table
    action set_egress(bit<9> port, bit<48> dmac, bit<48> smac) {
        hdr.ethernet.dstAddr = dmac;
        hdr.ethernet.srcAddr = smac;
        standard_metadata.egress_spec = port;
    }

    table l2_fwd {
        key = {
            hdr.ethernet.dstAddr: exact;
        }
        actions = {
            set_egress;
            NoAction;
        }
        size = 256;
        default_action = NoAction();
    }

    apply {
        // Ensure meta.switch_id is set per switch via control-plane entry
        switch_id_table.apply();

        // Basic sanity: only for IPv4
        if (hdr.ipv4.isValid()) {
            // INT handling: if UDP dst port matches
            if (hdr.udp.isValid() && hdr.udp.dstPort == UDP_INT_DST_PORT) {
                bit<32> pkt_count;
                bit<32> qdepth_sum;
                bit<19> qdepth19 = standard_metadata.enq_qdepth;
                bit<32> qdepth32 = (bit<32>) qdepth19; // zero-extend

                // read registers
                pkt_count_reg.read(pkt_count, 0);
                qdepth_sum_reg.read(qdepth_sum, 0);

                // update totals
                pkt_count = pkt_count + 1;
                qdepth_sum = qdepth_sum + qdepth32;

                // write back
                pkt_count_reg.write(0, pkt_count);
                qdepth_sum_reg.write(0, qdepth_sum);

                // Prepare INT shim/hop insertion
                if (!hdr.int_shim.isValid()) {
                    hdr.int_shim.setValid();
                    hdr.int_shim.int_type = INT_TYPE_SIMPLE;
                    hdr.int_shim.count = 0;
                    hdr.int_shim.reserved = 0;
                    // Add 4 bytes for the INT shim header
                    hdr.udp.length_ = hdr.udp.length_ + 4;
                    hdr.ipv4.totalLen = hdr.ipv4.totalLen + 4;
                }

                bit<8> idx = hdr.int_shim.count;
                if (idx < MAX_INT_HOPS) {
                    hdr.int_hop[idx].setValid();
                    hdr.int_hop[idx].switch_id = meta.switch_id;
                    hdr.int_hop[idx].qdepth    = qdepth32;
                    hdr.int_hop[idx].egress_port = (bit<16>) standard_metadata.egress_spec;
                    hdr.int_hop[idx]._pad = 0;
                    hdr.int_shim.count = idx + 1;

                    // Update IPv4/UDP lengths to account for new INT hop bytes
                    bit<16> added = 12; // size of int_hop_t
                    hdr.udp.length_ = hdr.udp.length_ + added;
                    hdr.ipv4.totalLen = hdr.ipv4.totalLen + added;
                }
            }
        }

        l2_fwd.apply();
    }
}

// Egress (noop)
control MyEgress(inout headers_t hdr,
                 inout metadata_t meta,
                 inout standard_metadata_t standard_metadata) {
    apply {}
}

// Checksum computation
control MyComputeChecksum(inout headers_t hdr, inout metadata_t meta) {
    apply {
        update_checksum(
            hdr.ipv4.isValid(),
            { hdr.ipv4.version, hdr.ipv4.ihl, hdr.ipv4.diffserv, hdr.ipv4.totalLen,
              hdr.ipv4.identification, hdr.ipv4.flags, hdr.ipv4.fragOffset,
              hdr.ipv4.ttl, hdr.ipv4.protocol, hdr.ipv4.srcAddr, hdr.ipv4.dstAddr },
            hdr.ipv4.hdrChecksum,
            HashAlgorithm.csum16
        );
    }
}

// Deparser
control MyDeparser(packet_out packet, in headers_t hdr) {
    apply {
        packet.emit(hdr.ethernet);
        packet.emit(hdr.ipv4);
        packet.emit(hdr.udp);
        packet.emit(hdr.int_shim);
        packet.emit(hdr.int_hop[0]);
        packet.emit(hdr.int_hop[1]);
        packet.emit(hdr.int_hop[2]);
        packet.emit(hdr.int_hop[3]);
        packet.emit(hdr.int_hop[4]);
        packet.emit(hdr.int_hop[5]);
        packet.emit(hdr.int_hop[6]);
        packet.emit(hdr.int_hop[7]);
    }
}

V1Switch(MyParser(),
         MyVerifyChecksum(),
         MyIngress(),
         MyEgress(),
         MyComputeChecksum(),
         MyDeparser()) main;
