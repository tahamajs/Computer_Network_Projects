# Screenshot Placeholders

These are the screenshots you need to capture when running on the P4 VM:

## S1: p4run Startup
**File:** s1-p4run-startup.png

**When to capture:** After running `sudo p4run`

**What to show:**
- P4 compilation output
- BMv2 switch initialization
- Mininet topology creation
- Final `mininet>` prompt

## S2: UDP INT Traffic
**File:** s2-receiver-udp.png

**When to capture:** During `h1 python3 send.py 10.0.2.2 "INT test" 5`

**What to show:**
- Multiple "INT packet received" blocks
- Per-hop switch ID, queue depth, output port
- "Average Queue Depth" line for each packet
- Higher queue depth values (UDP has no congestion control)

## S3: TCP INT Traffic
**File:** s3-receiver-tcp.png

**When to capture:** During `h1 iperf -c 10.0.2.2 -p 5001 -t 10`

**What to show:**
- INT packet received blocks during TCP transfer
- Lower queue depth values compared to UDP
- More stable average queue depths
- TCP congestion control effect visible

## S4: Register Values (Optional)
**File:** s4-registers.png

**When to capture:** After running traffic tests

**What to show:**
- BMv2 CLI output
- `register_read pkt_count_reg 0` result
- `register_read qdepth_sum_reg 0` result
- Demonstrates cumulative statistics

---

**Note:** These screenshots must be taken on a P4 VM where `p4run` is available. The demo_expected_output.py script shows what the outputs should look like, but real screenshots are required for the report.
