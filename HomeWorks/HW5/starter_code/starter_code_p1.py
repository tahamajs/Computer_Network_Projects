from socket import *
import os
import sys
import struct
import time
import select
import binascii

ICMP_ECHO_REQUEST = 8


def get_icmp_error_message(icmp_type, icmp_code):
    if icmp_type == 3:
        error_codes = {
            0: "Destination Network Unreachable",
            1: "Destination Host Unreachable",
            2: "Destination Protocol Unreachable",
            3: "Destination Port Unreachable",
            4: "Fragmentation Required and DF Flag Set",
            5: "Source Route Failed",
            6: "Destination Network Unknown",
            7: "Destination Host Unknown",
            8: "Source Host Isolated",
            9: "Network Administratively Prohibited",
            10: "Host Administratively Prohibited",
            11: "Network Unreachable for TOS",
            12: "Host Unreachable for TOS",
            13: "Communication Administratively Prohibited",
            14: "Host Precedence Violation",
            15: "Precedence Cutoff in Effect",
        }
        return error_codes.get(icmp_code, f"Destination Unreachable (Code {icmp_code})")
    elif icmp_type == 4:
        return "Source Quench"
    elif icmp_type == 5: 
        redirect_codes = {
            0: "Redirect Datagram for the Network",
            1: "Redirect Datagram for the Host",
            2: "Redirect Datagram for the TOS & Network",
            3: "Redirect Datagram for the TOS & Host",
        }
        return redirect_codes.get(icmp_code, f"Redirect (Code {icmp_code})")
    elif icmp_type == 11:
        time_codes = {
            0: "Time to Live Exceeded in Transit",
            1: "Fragment Reassembly Time Exceeded",
        }
        return time_codes.get(icmp_code, f"Time Exceeded (Code {icmp_code})")
    elif icmp_type == 12: 
        return "Parameter Problem"
    else:
        return f"ICMP Type {icmp_type}, Code {icmp_code}"


def checksum(string):
    csum = 0
    countTo = (len(string) // 2) * 2
    count = 0

    while count < countTo:
        thisVal = string[count + 1] * 256 + string[count]
        csum = csum + thisVal
        csum = csum & 0xFFFFFFFF
        count = count + 2

    if countTo < len(string):
        csum = csum + string[len(string) - 1]
        csum = csum & 0xFFFFFFFF

    csum = (csum >> 16) + (csum & 0xFFFF)
    csum = csum + (csum >> 16)
    answer = ~csum
    answer = answer & 0xFFFF
    answer = answer >> 8 | (answer << 8 & 0xFF00)
    return answer



def receiveOnePing(mySocket, ID, timeout, destAddr):
    timeLeft = timeout
    while 1:
        startedSelect = time.time()
        whatReady = select.select([mySocket], [], [], timeLeft)
        howLongInSelect = time.time() - startedSelect
        if whatReady[0] == []: 
            return "Request timed out."
        timeReceived = time.time()
        recPacket, addr = mySocket.recvfrom(1024)

        icmp_type = recPacket[20]
        icmp_code = recPacket[21]

        if icmp_type == 0: 
            icmpHeader = recPacket[20:28] 
            timeSent = struct.unpack("d", recPacket[28 : 28 + struct.calcsize("d")])[0]
            delay = (timeReceived - timeSent) * 1000 
            timeLeft = timeLeft - howLongInSelect
            if timeLeft <= 0:
                return "Request timed out."
            return delay
        else:
            error_msg = get_icmp_error_message(icmp_type, icmp_code)
            return "ICMP Error: " + error_msg


def sendOnePing(mySocket, destAddr, ID):
    myChecksum = 0
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, ID, 1)
    data = struct.pack("d", time.time())
    myChecksum = checksum((header + data))
    if sys.platform == "darwin":
        myChecksum = htons(myChecksum) & 0xFFFF
    else:
        myChecksum = htons(myChecksum)
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, ID, 1)
    packet = header + data
    mySocket.sendto(packet, (destAddr, 1))


def doOnePing(destAddr, timeout):
    icmp = getprotobyname("icmp")
    mySocket = socket(AF_INET, SOCK_RAW, icmp)
    myID = os.getpid() & 0xFFFF 
    sendOnePing(mySocket, destAddr, myID)
    delay = receiveOnePing(mySocket, myID, timeout, destAddr)
    mySocket.close()
    return delay


def ping(host, timeout=1, count=4):
    dest = gethostbyname(host)
    print("Pinging " + dest + " using Python:")
    print("")

    rtts = []
    sent_packets = 0
    received_packets = 0

    for i in range(count):
        sent_packets += 1
        delay = doOnePing(dest, timeout)

        if isinstance(delay, (int, float)):
            rtts.append(delay)
            received_packets += 1
            print("Reply from %s: time=%.2fms" % (dest, delay))
        else:
            print(delay)
        time.sleep(1) 

    if rtts:
        min_rtt = min(rtts)
        max_rtt = max(rtts)
        avg_rtt = sum(rtts) / len(rtts)
        packet_loss = ((sent_packets - received_packets) / sent_packets) * 100

        print("\nPing statistics for %s:" % dest)
        print(
            "    Packets: Sent = %d, Received = %d, Lost = %d (%d%% loss)"
            % (
                sent_packets,
                received_packets,
                sent_packets - received_packets,
                packet_loss,
            )
        )
        print("Approximate round trip times in milli-seconds:")
        print(
            "    Minimum = %.2fms, Maximum = %.2fms, Average = %.2fms"
            % (min_rtt, max_rtt, avg_rtt)
        )
    else:
        print("\nPing statistics for %s:" % dest)
        print(
            "    Packets: Sent = %d, Received = %d, Lost = %d (100%% loss)"
            % (sent_packets, received_packets, sent_packets - received_packets)
        )

    return delay


if __name__ == "__main__":
    print("Testing with localhost:")
    ping("127.0.0.1", count=2)

    print("\nTesting with 8.8.8.8:")
    ping("8.8.8.8", count=2)