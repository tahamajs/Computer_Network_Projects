# Simple INT Project - Running Instructions

## Project Overview
This project implements In-band Network Telemetry (INT) with cumulative statistics using P4 programmable switches.

## Prerequisites
- P4 Virtual Machine with BMv2, Mininet, and p4run installed
- Python 3 with Scapy

## Setup Instructions

### Step 1: Transfer Project to P4 VM
Copy the entire `Codes/` or `tutorials/exercises/simple_int/` directory to your P4 VM.

```bash
# On your host machine (if VM has network access):
scp -r Codes/ p4@<VM_IP>:~/simple_int/

# Or use shared folders if configured
```

### Step 2: Navigate to Project Directory
```bash
cd ~/simple_int/
# OR if using tutorials structure:
cd ~/tutorials/exercises/simple_int/
```

### Step 3: Verify Files
Ensure all required files are present:
```bash
ls -la
# Should see: p4app.json, simple_int.p4, send.py, receive.py, s1-runtime.json, s2-runtime.json
```

## Running the Project

### Part 1: Start the Network

1. **Launch p4run** (compiles P4, starts BMv2 switches, creates Mininet topology):
```bash
sudo p4run
```

**Expected output:**
- P4 compilation messages
- BMv2 switch startup logs
- Mininet topology creation
- Final prompt: `mininet>`

**📸 SCREENSHOT S1:** Capture this terminal showing successful startup and `mininet>` prompt.

### Part 2: Run Receiver on h2

2. **Start the INT receiver** on host h2 (inside Mininet CLI):
```bash
mininet> h2 python3 receive.py
```

**Expected output:**
```
Sniffing on UDP dport 9000 (INT packets)...
```

This will run in the foreground. To run in background, use:
```bash
mininet> h2 python3 receive.py &
```

### Part 3: Send INT Traffic (UDP Test)

3. **Send UDP packets** from h1 to h2:
```bash
mininet> h1 python3 send.py 10.0.2.2 "INT test" 5
```

**Expected output on h2 terminal:**
```
--- INT packet received ---
Switch ID: 1 | Queue Depth: 18 | Output Port: 2
Switch ID: 2 | Queue Depth: 24 | Output Port: 1
Average Queue Depth: 21.00

--- INT packet received ---
Switch ID: 1 | Queue Depth: 22 | Output Port: 2
Switch ID: 2 | Queue Depth: 28 | Output Port: 1
Average Queue Depth: 25.00
...
```

**📸 SCREENSHOT S2:** Capture the h2 terminal showing INT hop data and average queue depths for UDP traffic.

### Part 4: TCP Traffic Comparison

4. **Start iperf server** on h2:
```bash
mininet> h2 iperf -s -p 5001
```

5. **Run iperf client** from h1 (in another Mininet window or terminal):
```bash
mininet> h1 iperf -c 10.0.2.2 -p 5001 -t 10
```

**Expected observation:**
- Lower and more stable queue depths compared to UDP
- INT packets still captured by receive.py if running
- TCP congestion control prevents queue buildup

**📸 SCREENSHOT S3:** Capture INT output during TCP iperf test showing lower average queue depths.

### Part 5: Optional - Check Register Values

6. **Access BMv2 switch CLI** to read cumulative registers:
```bash
mininet> sh simple_switch_CLI --thrift-port 9090
RuntimeCmd: register_read pkt_count_reg 0
RuntimeCmd: register_read qdepth_sum_reg 0
```

**Expected output:**
```
pkt_count_reg[0]= 127
qdepth_sum_reg[0]= 2845
```

**📸 SCREENSHOT S4:** (Optional) Capture register readout showing cumulative statistics.

### Part 6: Additional UDP Test with Higher Load

7. **Send more UDP packets** to observe queue buildup:
```bash
mininet> h1 python3 send.py 10.0.2.2 "INT UDP" 50
```

Observe higher and more variable queue depths in the output.

## Cleanup

To stop the network:
```bash
mininet> exit
```

To clean up Mininet state if needed:
```bash
sudo mn -c
```

## Screenshots to Capture

Save all screenshots to `report/figures/`:

1. **s1-p4run-startup.png** - p4run startup showing BMv2 compilation and Mininet prompt
2. **s2-receiver-udp.png** - h2 terminal showing INT hop data with average queue depths (UDP)
3. **s3-receiver-tcp.png** - h2 terminal showing INT data during TCP iperf (lower queue depths)
4. **s4-registers.png** - (Optional) BMv2 CLI showing register values

## Expected Results Summary

### UDP Traffic
- Higher queue depths (typically 15-35 packets)
- Variable queue depths across packets
- No congestion control, aggressive sending

### TCP Traffic
- Lower queue depths (typically 5-15 packets)
- More stable queue depths
- TCP congestion control moderates sending rate

### Registers
- `pkt_count_reg`: Total packets processed by switch
- `qdepth_sum_reg`: Cumulative queue depth across all packets
- Average = qdepth_sum_reg / pkt_count_reg

## Troubleshooting

### p4run not found
- Ensure you're in the P4 VM with p4-learning tools installed
- Check PATH: `which p4run`
- Install if needed from p4-learning repository

### Permission denied
- Use `sudo p4run` to run with root privileges
- BMv2 and Mininet require root access

### No INT packets received
- Ensure receive.py is running on h2
- Check that send.py is targeting correct IP (10.0.2.2)
- Verify UDP destination port is 9000

### Python module errors
- Install Scapy: `pip3 install scapy`
- Ensure Python 3 is being used

## Implementation Details

### P4 Switch (simple_int.p4)
- Registers: `pkt_count_reg` and `qdepth_sum_reg` (32-bit, size 1)
- Zero-extends `enq_qdepth` from 19-bit to 32-bit before arithmetic
- Appends INT hop entries with switch ID, queue depth, egress port
- Updates IPv4/UDP lengths when adding INT headers

### Receiver (receive.py)
- Scapy-based INT parser
- Computes per-packet average queue depth: sum(qdepths) / hop_count
- Prints per-hop details and average for each packet
- Filters on UDP destination port 9000

### Sender (send.py)
- Generates UDP packets to INT port 9000
- Configurable destination, payload, and packet count
