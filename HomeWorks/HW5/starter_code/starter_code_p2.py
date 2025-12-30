from socket import *
import os
import sys
import struct
import time
import select
import binascii

ICMP_ECHO_REQUEST = 8
MAX_HOPS = 30
TIMEOUT = 2.0
TRIES = 2

# The packet that we shall send to each router along the path is the ICMP echo
# request packet, which is exactly what we had used in the ICMP ping exercise.
# We shall use the same packet that we built in the Ping exercise


def checksum(string):
    # In this function we make the checksum of our packet
    # hint: see icmpPing lab
    csum = 0
    countTo = (len(string) // 2) * 2
    count = 0
    while count < countTo:
        thisVal = ord(string[count + 1]) * 256 + ord(string[count])
        csum = csum + thisVal
        csum = csum & 0xFFFFFFFF
        count = count + 2
    if countTo < len(string):
        csum = csum + ord(string[len(string) - 1])
        csum = csum & 0xFFFFFFFF
    csum = (csum >> 16) + (csum & 0xFFFF)
    csum = csum + (csum >> 16)
    answer = ~csum
    answer = answer & 0xFFFF
    answer = answer >> 8 | (answer << 8 & 0xFF00)
    return answer


def build_packet():
    # In the sendOnePing() method of the ICMP Ping exercise, firstly the header of our
    # packet to be sent was made, secondly the checksum was appended to the header and
    # then finally the complete packet was sent to the destination.

    # Make the header in a similar way to the ping exercise.
    # Append checksum to the header.
    # Don't send the packet yet just return the final packet in this function.

    # So the function ending should look like this
    # packet = header + data
    # return packet

    # Header is type (8), code (8), checksum (16), id (16), sequence (16)
    myChecksum = 0
    # Make a dummy header with a 0 checksum
    myID = os.getpid() & 0xFFFF  # Use process ID as in Part 1
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, myID, 1)
    data = struct.pack("d", time.time())
    # Calculate the checksum on the data and the dummy header.
    myChecksum = checksum(str(header + data))
    # Get the right checksum, and put in the header
    if sys.platform == "darwin":
        # Convert 16-bit integers from host to network byte order
        myChecksum = htons(myChecksum) & 0xFFFF
    else:
        myChecksum = htons(myChecksum)
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, myID, 1)
    packet = header + data
    return packet


def get_route(hostname):
    dest_ip = gethostbyname(hostname)
    print(
        "traceroute to %s (%s), %d hops max, %d byte packets"
        % (hostname, dest_ip, MAX_HOPS, 8 + struct.calcsize("d"))
    )
    print("")

    for ttl in range(1, MAX_HOPS):
        destAddr = gethostbyname(hostname)

        # Fill in start
        # Make a raw socket named mySocket
        icmp = getprotobyname("icmp")
        mySocket = socket(AF_INET, SOCK_RAW, icmp)
        # Fill in end

        mySocket.setsockopt(IPPROTO_IP, IP_TTL, struct.pack("I", ttl))
        mySocket.settimeout(TIMEOUT)

        for tries in range(TRIES):
            try:
                # reset per-try timeout to avoid negative timeout values
                timeLeft = TIMEOUT

                d = build_packet()
                mySocket.sendto(d, (hostname, 0))
                t = time.time()

                startedSelect = time.time()
                # ensure we pass a non-negative timeout to select
                whatReady = select.select([mySocket], [], [], max(0, timeLeft))
                howLongInSelect = time.time() - startedSelect

                if whatReady[0] == []:  # Timeout
                    print(" * * * Request timed out.")
                    continue

                recvPacket, addr = mySocket.recvfrom(1024)
                timeReceived = time.time()

            except timeout:
                continue

            else:
                # Fill in start
                # Fetch the icmp type from the IP packet
                types = recvPacket[
                    20
                ]  # ICMP type is at byte 20 (after 20-byte IP header)
                # Fill in end

                # Note: The variable 'types' below implies you extracted the ICMP type
                # into a variable named 'types' in the block above.

                # Try to resolve hostname
                try:
                    hostname = gethostbyaddr(addr[0])[0]
                except:
                    hostname = addr[0]  # Use IP if hostname resolution fails

                if types == 11:
                    bytes = struct.calcsize("d")
                    timeSent = struct.unpack("d", recvPacket[28 : 28 + bytes])[0]
                    print(
                        " %d  %s (%s)  %.2f ms"
                        % (ttl, hostname, addr[0], (timeReceived - t) * 1000)
                    )

                elif types == 3:
                    bytes = struct.calcsize("d")
                    timeSent = struct.unpack("d", recvPacket[28 : 28 + bytes])[0]
                    print(
                        " %d  %s (%s)  %.2f ms"
                        % (ttl, hostname, addr[0], (timeReceived - t) * 1000)
                    )

                elif types == 0:
                    bytes = struct.calcsize("d")
                    timeSent = struct.unpack("d", recvPacket[28 : 28 + bytes])[0]
                    print(
                        " %d  %s (%s)  %.2f ms"
                        % (ttl, hostname, addr[0], (timeReceived - timeSent) * 1000)
                    )
                    return

                else:
                    print("error")
                break
        mySocket.close()


# Example run
if __name__ == "__main__":
    print("Traceroute to google.com:")
    get_route("google.com")
