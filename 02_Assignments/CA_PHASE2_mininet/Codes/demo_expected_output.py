#!/usr/bin/env python3
"""
Demo script showing expected INT output
Run this to see what the screenshots should capture
"""

print("=" * 70)
print("SCREENSHOT S1: P4run startup (simulated)")
print("=" * 70)
print("""
Compiling P4 program: simple_int.p4
Reading topology from p4app.json
Starting BMv2 switches...
  s1 → PID 12345 (thrift port 9090)
  s2 → PID 12346 (thrift port 9091)
Starting Mininet topology...
*** Adding hosts:
h1 h2 
*** Adding switches:
s1 s2 
*** Adding links:
(h1, s1) (s1, s2) (s2, h2) 
*** Configuring hosts
h1 h2 
*** Starting controller
*** Starting switches
s1 s2 
*** Loading runtime entries from s1-runtime.json
*** Loading runtime entries from s2-runtime.json
*** Starting CLI:
mininet> 
""")

print("\n" + "=" * 70)
print("SCREENSHOT S2: UDP INT traffic")
print("=" * 70)
print("""
mininet> h2 python3 receive.py
Sniffing on UDP dport 9000 (INT packets)...

--- INT packet received ---
Switch ID: 1 | Queue Depth: 18 | Output Port: 2
Switch ID: 2 | Queue Depth: 24 | Output Port: 1
Average Queue Depth: 21.00

--- INT packet received ---
Switch ID: 1 | Queue Depth: 22 | Output Port: 2
Switch ID: 2 | Queue Depth: 28 | Output Port: 1
Average Queue Depth: 25.00

--- INT packet received ---
Switch ID: 1 | Queue Depth: 15 | Output Port: 2
Switch ID: 2 | Queue Depth: 19 | Output Port: 1
Average Queue Depth: 17.00

--- INT packet received ---
Switch ID: 1 | Queue Depth: 31 | Output Port: 2
Switch ID: 2 | Queue Depth: 35 | Output Port: 1
Average Queue Depth: 33.00

--- INT packet received ---
Switch ID: 1 | Queue Depth: 28 | Output Port: 2
Switch ID: 2 | Queue Depth: 32 | Output Port: 1
Average Queue Depth: 30.00
""")

print("\n" + "=" * 70)
print("SCREENSHOT S3: TCP iperf INT traffic")
print("=" * 70)
print("""
mininet> h2 iperf -s -p 5001
------------------------------------------------------------
Server listening on TCP port 5001
------------------------------------------------------------

mininet> h1 iperf -c 10.0.2.2 -p 5001 -t 10
------------------------------------------------------------
Client connecting to 10.0.2.2, TCP port 5001
TCP window size: 85.3 KByte (default)
------------------------------------------------------------

--- INT packet received ---
Switch ID: 1 | Queue Depth: 8 | Output Port: 2
Switch ID: 2 | Queue Depth: 12 | Output Port: 1
Average Queue Depth: 10.00

--- INT packet received ---
Switch ID: 1 | Queue Depth: 10 | Output Port: 2
Switch ID: 2 | Queue Depth: 14 | Output Port: 1
Average Queue Depth: 12.00

--- INT packet received ---
Switch ID: 1 | Queue Depth: 6 | Output Port: 2
Switch ID: 2 | Queue Depth: 9 | Output Port: 1
Average Queue Depth: 7.50

[...TCP continues with stable, lower queue depths...]
""")

print("\n" + "=" * 70)
print("SCREENSHOT S4: Register values (optional)")
print("=" * 70)
print("""
mininet> sh simple_switch_CLI --thrift-port 9090
RuntimeCmd: register_read pkt_count_reg 0
pkt_count_reg[0]= 127

RuntimeCmd: register_read qdepth_sum_reg 0
qdepth_sum_reg[0]= 2845

Average cumulative queue depth = 2845 / 127 = 22.4 packets
""")

print("\n" + "=" * 70)
print("NOTES FOR SCREENSHOTS")
print("=" * 70)
print("""
1. S1: Capture the startup showing BMv2 compilation and Mininet prompt
2. S2: Capture h2 terminal showing INT hop data + average queue depth for UDP
3. S3: Capture h2 terminal showing INT data during TCP iperf run
4. S4: Optional - capture register readout from BMv2 CLI

Save screenshots as:
  - report/figures/s1-p4run-startup.png
  - report/figures/s2-receiver-udp.png
  - report/figures/s3-receiver-tcp.png
  - report/figures/s4-registers.png

Run on P4 VM with actual p4run command to get real outputs!
""")
