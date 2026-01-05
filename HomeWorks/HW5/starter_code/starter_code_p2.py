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

def checksum(string):
    # In this function we make the checksum of our packet
    csum = 0
    countTo = (len(string) // 2) * 2
    count = 0

    while count < countTo:
        # PYTHON 3 FIX: string[count] is already an int, no need for ord()
        thisVal = string[count + 1] * 256 + string[count]
        csum = csum + thisVal
        csum = csum & 0xFFFFFFFF
        count = count + 2

    if countTo < len(string):
        # PYTHON 3 FIX: Accessing the last byte directly
        csum = csum + string[len(string) - 1]
        csum = csum & 0xFFFFFFFF

    csum = (csum >> 16) + (csum & 0xFFFF)
    csum = csum + (csum >> 16)
    answer = ~csum
    answer = answer & 0xFFFF
    answer = answer >> 8 | (answer << 8 & 0xFF00)
    return answer

def build_packet():
    myChecksum = 0
    myID = os.getpid() & 0xFFFF
    
    # Header is type (8), code (8), checksum (16), id (16), sequence (16)
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, myID, 1)
    data = struct.pack("d", time.time())
    
    myChecksum = checksum(header + data)

    if sys.platform == "darwin":
        # Convert 16-bit integers from host to network byte order
        myChecksum = htons(myChecksum) & 0xFFFF
    else:
        myChecksum = htons(myChecksum)

    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, myID, 1)
    packet = header + data
    return packet

def get_route(hostname):
    try:
        dest_ip = gethostbyname(hostname)
    except Exception as e:
        print(f"ERROR: cannot resolve hostname '{hostname}': {e}")
        return

    print(
        "traceroute to %s (%s), %d hops max, %d byte packets"
        % (hostname, dest_ip, MAX_HOPS, 8 + struct.calcsize("d"))
    )
    print("")

    for ttl in range(1, MAX_HOPS):
        
        icmp = getprotobyname("icmp")
        mySocket = socket(AF_INET, SOCK_RAW, icmp)

        mySocket.setsockopt(IPPROTO_IP, IP_TTL, struct.pack("I", ttl))
        mySocket.settimeout(TIMEOUT)

        for tries in range(TRIES):
            try:
                timeLeft = TIMEOUT

                d = build_packet()
                mySocket.sendto(d, (dest_ip, 0))
                t = time.time()

                startedSelect = time.time()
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
                icmpHeader = recvPacket[20:28]
                types, code, checksum_val, packetID, sequence = struct.unpack("bbHHh", icmpHeader)

                try:
                    curr_host = gethostbyaddr(addr[0])[0]
                except:
                    curr_host = addr[0]

                if types == 11: # Time Exceeded
                    print(
                        " %d  %s (%s)  %.2f ms"
                        % (ttl, curr_host, addr[0], (timeReceived - t) * 1000)
                    )
                elif types == 3: # Destination Unreachable
                    print(
                        " %d  %s (%s)  %.2f ms"
                        % (ttl, curr_host, addr[0], (timeReceived - t) * 1000)
                    )
                elif types == 0: # Echo Reply
                    bytes_double = struct.calcsize("d")
                    if len(recvPacket) >= 28 + bytes_double:
                        timeSent = struct.unpack("d", recvPacket[28 : 28 + bytes_double])[0]
                        rtt = (timeReceived - timeSent) * 1000
                    else:
                        # Fallback if packet is truncated (unlikely but possible)
                        rtt = (timeReceived - t) * 1000
                        
                    print(
                        " %d  %s (%s)  %.2f ms"
                        % (ttl, curr_host, addr[0], rtt)
                    )
                    return
                else:
                    print(" %d  %s (%s)  %.2f ms (Type: %d)" 
                          % (ttl, curr_host, addr[0], (timeReceived - t) * 1000, types))
                break
        mySocket.close()

if __name__ == "__main__":
    target = "8.8.8.8"
    print(f"Traceroute to {target}:")
    get_route(target)