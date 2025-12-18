import binascii

from scapy.all import Packet
from scapy.all import IntField


class PacketHeader(Packet):
    name = "PacketHeader"
    fields_desc = [
        IntField("type", 0),
        IntField("seq_num", 0),
        IntField("length", 0),
        IntField("checksum", 0),
    ]


def compute_checksum(pkt):
    """Compute CRC32 checksum over bytes.

    Accepts scapy Packet or bytes/str; returns integer CRC32.
    """
    try:
        return binascii.crc32(bytes(pkt))
    except Exception:
        return binascii.crc32(str(pkt).encode())
