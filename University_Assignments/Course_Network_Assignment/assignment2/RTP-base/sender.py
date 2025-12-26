import sys
import socket
import threading
import time
import random
import math

from util import *

# Packet types
TYPE_START = 0
TYPE_END = 1
TYPE_DATA = 2
TYPE_ACK = 3

# Max payload size (1472 bytes - PacketHeader size)
# PacketHeader is 4 * int = 4 * 4 = 16 bytes
MAX_PAYLOAD_SIZE = 1472 - 16

# Retransmission timeout
RETRANSMISSION_TIMEOUT = 0.5  # 500 milliseconds

# Global variables for sender state
send_base = 0
next_seq_num = 0
packets = []  # List of (packet_data, packet_header) tuples for retransmission
ack_received = {}  # Dictionary to track acknowledged packets
timer = None
lock = threading.Lock()
all_data_sent = False
acked_start = False
acked_end = False


def _make_packet(pkt_type, seq_num, data=b""):
    length = len(data)
    pkt_header = PacketHeader(type=pkt_type, seq_num=seq_num, length=length, checksum=0)
    # Compute checksum with dummy checksum 0, then set it
    computed_checksum = compute_checksum(pkt_header / data)
    pkt_header.checksum = computed_checksum
    return pkt_header / data


def _start_timer(s, receiver_ip, receiver_port):
    global timer, send_base, next_seq_num, packets, ack_received, all_data_sent, acked_start, acked_end, lock

    def timer_function():
        global timer, send_base, next_seq_num, packets, ack_received, all_data_sent, acked_start, acked_end, lock
        while True:
            with lock:
                if (
                    all_data_sent
                    and send_base >= len(packets)
                    and acked_start
                    and acked_end
                ):
                    # All data sent and acknowledged, including START and END
                    break

                if not acked_start:  # Retransmit START packet if not acknowledged
                    # Assuming the START packet is the first in the 'packets' list, if any
                    if packets:
                        print(
                            f"Retransmitting START packet with seq_num {packets[0][1].seq_num}",
                            file=sys.stderr,
                        )
                        s.sendto(bytes(packets[0][0]), (receiver_ip, receiver_port))
                elif not all_data_sent or send_base < len(packets):
                    # Retransmit unacknowledged DATA packets
                    for i in range(send_base, next_seq_num):
                        if i < len(packets) and not ack_received.get(i, False):
                            print(
                                f"Retransmitting DATA packet with seq_num {packets[i][1].seq_num}",
                                file=sys.stderr,
                            )
                            s.sendto(bytes(packets[i][0]), (receiver_ip, receiver_port))
                elif (
                    all_data_sent and not acked_end
                ):  # Retransmit END packet if not acknowledged
                    # Assuming the END packet is the last in the 'packets' list (after all DATA packets)
                    if (
                        packets
                        and next_seq_num == len(packets)
                        and not ack_received.get(len(packets) - 1, False)
                    ):
                        print(
                            f"Retransmitting END packet with seq_num {packets[-1][1].seq_num}",
                            file=sys.stderr,
                        )
                        s.sendto(bytes(packets[-1][0]), (receiver_ip, receiver_port))

            time.sleep(RETRANSMISSION_TIMEOUT)
        print("Timer function finished.", file=sys.stderr)

    timer = threading.Thread(target=timer_function)
    timer.daemon = True  # Allow main program to exit even if timer thread is running
    timer.start()


def sender(receiver_ip, receiver_port, window_size):
    global send_base, next_seq_num, packets, ack_received, all_data_sent, acked_start, acked_end, lock

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(0.1)  # Shorter timeout for recvfrom to make the timer more responsive

    # Read message from stdin
    message = sys.stdin.buffer.read()  # Read as bytes

    # --- START Handshake ---
    start_seq_num = random.randint(0, 10000)  # Random sequence number for START
    start_packet = _make_packet(TYPE_START, start_seq_num)
    start_packet_obj = PacketHeader(
        bytes(start_packet)[:16]
    )  # For easier access to seq_num

    with lock:
        packets.append(
            (start_packet, start_packet_obj)
        )  # Store START packet for potential retransmission
        # next_seq_num for data packets will start from 0, so this is just for the start packet logic
        # ack_received[len(packets)-1] = False # Mark START packet as unacknowledged

    print(f"Sending START packet with seq_num {start_seq_num}", file=sys.stderr)
    s.sendto(bytes(start_packet), (receiver_ip, receiver_port))

    _start_timer(s, receiver_ip, receiver_port)  # Start the retransmission timer

    # Wait for ACK for START packet
    while not acked_start:
        try:
            ack_pkt, _ = s.recvfrom(2048)
            ack_header = PacketHeader(ack_pkt[:16])
            if ack_header.type == TYPE_ACK and ack_header.seq_num == start_seq_num:
                with lock:
                    acked_start = True
                    ack_received[0] = True  # Mark START packet as acknowledged
                    print(
                        f"Received ACK for START packet with seq_num {ack_header.seq_num}",
                        file=sys.stderr,
                    )
                    # Remove START packet from packets list, it's no longer needed for retransmission
                    # This is tricky if data packets already added. Let's keep it simple for now and rely on ack_received
                break
            else:
                print(
                    f"Received unexpected ACK (type: {ack_header.type}, seq_num: {ack_header.seq_num}) during START handshake",
                    file=sys.stderr,
                )

        except socket.timeout:
            # Timer thread will handle retransmission
            pass
        except Exception as e:
            print(f"Error during START handshake ACK reception: {e}", file=sys.stderr)
            break

    if not acked_start:
        print(
            "Failed to establish connection (START ACK not received). Exiting.",
            file=sys.stderr,
        )
        return

    # --- Data Packet Preparation ---
    data_packets_raw = []
    chunk_num = 0
    for i in range(0, len(message), MAX_PAYLOAD_SIZE):
        chunk = message[i : i + MAX_PAYLOAD_SIZE]
        data_packet = _make_packet(TYPE_DATA, chunk_num, chunk)
        data_packets_raw.append((data_packet, PacketHeader(bytes(data_packet)[:16])))
        chunk_num += 1

    # Add data packets to the global packets list after the START packet
    with lock:
        packets.extend(data_packets_raw)
        # Initialize ack_received for data packets
        for i in range(
            1, len(packets)
        ):  # Start from index 1 because index 0 is START packet
            ack_received[i] = False

    total_data_packets = len(data_packets_raw)

    # --- Sliding Window Data Transfer ---
    while (
        send_base < total_data_packets + 1
    ):  # +1 for the END packet which will be added later
        with lock:
            # Send packets within the window
            while (
                next_seq_num < total_data_packets + 1
                and (next_seq_num - send_base) < window_size
            ):
                if (
                    next_seq_num == 0
                ):  # Skip index 0 as it's the START packet, handled separately
                    next_seq_num += 1
                    continue

                # Check if this packet is already acknowledged
                if ack_received.get(next_seq_num, False):
                    next_seq_num += 1
                    continue

                if next_seq_num - 1 < len(
                    data_packets_raw
                ):  # ensure we are sending actual data packets
                    pkt_to_send = data_packets_raw[next_seq_num - 1][0]
                    pkt_obj_to_send = data_packets_raw[next_seq_num - 1][1]
                    print(
                        f"Sending DATA packet with seq_num {pkt_obj_to_send.seq_num}",
                        file=sys.stderr,
                    )
                    s.sendto(bytes(pkt_to_send), (receiver_ip, receiver_port))
                    next_seq_num += 1
                else:
                    break  # All data packets sent

        # Receive ACKs
        try:
            ack_pkt, _ = s.recvfrom(2048)
            ack_header = PacketHeader(ack_pkt[:16])

            if ack_header.type == TYPE_ACK:
                with lock:
                    # Cumulative ACK: all packets up to ack_header.seq_num - 1 are acknowledged
                    # The ACK seq_num indicates the *next* expected packet
                    acked_seq = (
                        ack_header.seq_num - 1
                    )  # This is the highest seq_num successfully received
                    print(
                        f"Received cumulative ACK for seq_num {ack_header.seq_num} (meaning packets up to {acked_seq} acknowledged)",
                        file=sys.stderr,
                    )

                    # Update acknowledged status for packets up to acked_seq
                    for i in range(
                        send_base + 1, acked_seq + 1
                    ):  # Start from send_base + 1 because START packet handled separately
                        if i < len(packets):
                            ack_received[i] = True

                    # Move send_base forward if the oldest unacknowledged packet is now acknowledged
                    while send_base < len(packets) and ack_received.get(
                        send_base, False
                    ):
                        send_base += 1
                        if (
                            send_base == 0 and not acked_start
                        ):  # Special handling for START packet
                            send_base += 1  # Skip START packet in data processing

                    # If all data packets have been sent and acknowledged, set all_data_sent flag
                    if send_base >= total_data_packets + 1:  # +1 for the START packet
                        all_data_sent = True
                        print("All data packets acknowledged.", file=sys.stderr)

            else:
                print(
                    f"Received non-ACK packet (type: {ack_header.type}, seq_num: {ack_header.seq_num}) during data transfer",
                    file=sys.stderr,
                )

        except socket.timeout:
            # Timer thread will handle retransmission
            pass
        except Exception as e:
            print(f"Error during data transfer ACK reception: {e}", file=sys.stderr)
            break

    # --- END Handshake ---
    # Ensure all data packets are acknowledged before sending END
    # Wait for the timer thread to confirm all data packets are acknowledged
    while send_base < total_data_packets + 1:  # +1 for START packet
        time.sleep(0.1)  # Wait a bit for ACKs to come in

    end_seq_num = (
        packets[-1][1].seq_num + 1 if packets else random.randint(0, 10000)
    )  # Use next sequence number or random
    end_packet = _make_packet(TYPE_END, end_seq_num)
    end_packet_obj = PacketHeader(bytes(end_packet)[:16])

    with lock:
        # Add END packet to the packets list at the end
        packets.append((end_packet, end_packet_obj))
        ack_received[len(packets) - 1] = False  # Mark END packet as unacknowledged

    print(f"Sending END packet with seq_num {end_seq_num}", file=sys.stderr)
    s.sendto(bytes(end_packet), (receiver_ip, receiver_port))

    # Wait for ACK for END packet
    while not acked_end:
        try:
            ack_pkt, _ = s.recvfrom(2048)
            ack_header = PacketHeader(ack_pkt[:16])
            if ack_header.type == TYPE_ACK and ack_header.seq_num == end_seq_num:
                with lock:
                    acked_end = True
                    ack_received[len(packets) - 1] = (
                        True  # Mark END packet as acknowledged
                    )
                    print(
                        f"Received ACK for END packet with seq_num {ack_header.seq_num}",
                        file=sys.stderr,
                    )
                break
            else:
                print(
                    f"Received unexpected ACK (type: {ack_header.type}, seq_num: {ack_header.seq_num}) during END handshake",
                    file=sys.stderr,
                )
        except socket.timeout:
            # Timer thread will handle retransmission
            pass
        except Exception as e:
            print(f"Error during END handshake ACK reception: {e}", file=sys.stderr)
            break

    print("Sender finished.", file=sys.stderr)
    s.close()


def main():
    if len(sys.argv) != 4:
        sys.exit(
            "Usage: python sender.py [Receiver IP] [Receiver Port] [Window Size] < [message]"
        )
    receiver_ip = sys.argv[1]
    receiver_port = int(sys.argv[2])
    window_size = int(sys.argv[3])
    sender(receiver_ip, receiver_port, window_size)


if __name__ == "__main__":
    main()





















