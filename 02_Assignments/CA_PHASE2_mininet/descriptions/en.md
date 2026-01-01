This guide describes how to run and extend the **Computer Networks Course Project 2** on **P4 Programmable Switches** with **In-band Network Telemetry (INT)** using the `simple_int` example.

---

## Computer Networks: P4 Switch Project 2

### Project Title: `simple_int` (In-band Network Telemetry)

### 1. Prerequisites and Tools

Work inside the provided P4 VM with:
zqd
- **P4 VM**, **Mininet**, **BMv2** (simple_switch target)
- **Python 3** with **Scapy**

Key files in the upstream repo (`p4-learning/examples/simple_int`):
- `p4app.json` (topology + build)
- `simple_int.p4` (data plane)
- `send.py`, `receive.py` (traffic + collector)

---

### 2. Part 1: Run the Baseline INT Example

Objective: run the stock INT pipeline and observe hop-by-hop INT metadata (Switch ID, Queue Depth, Output Port).

1) Clone and enter the example

```bash
cd ~
git clone https://github.com/nsg-ethz/p4-learning.git
cd ~/p4-learning/examples/simple_int
```

2) Launch the network (compiles P4, brings up Mininet, configures switches)

```bash
sudo p4run
```

3) Start the receiver on `h2` (inside Mininet)

```bash
mininet> h2 python3 receive.py
```

4) Send INT traffic from `h1` to `h2`

```bash
mininet> h1 python3 send.py 10.0.2.2 "INT test" 5
```

Expected on `h2` (example):

```
--- INT packet received ---
Switch ID: 1 | Queue Depth: 18 | Output Port: 2
Switch ID: 2 | Queue Depth: 24 | Output Port: 1
```

---

### 3. Part 2: Assignment Tasks (Aggregated Statistics)

Goal: collect cumulative statistics instead of only per-hop snapshots.

#### Task A: Extend `simple_int.p4` with registers

What to add (ingress):
- A register for total packets seen (32-bit)
- A register for cumulative queue depth (32-bit)

Suggested declarations (example sizes):

```p4
// One entry per switch (size 1) is enough if you only track the whole device.
// Use wider widths if you expect large runs.
register<bit<32>>(1) pkt_count_reg;
register<bit<32>>(1) qdepth_sum_reg;
```

Update logic (ingress control):
1) Read existing values from index 0
2) Zero-extend `standard_metadata.enq_qdepth` to 32 bits before arithmetic
3) pkt_count := pkt_count + 1
4) qdepth_sum := qdepth_sum + enq_qdepth_32
5) Write both registers back
6) Continue to attach per-hop INT headers as before

Validation tips:
- Ensure register read-before-write ordering is correct in your control block
- Consider overflow behavior; 32 bits is sufficient for typical lab runs
- Keep the original INT metadata emission so downstream hosts still see hop list

#### Task B: Compute average queue depth in `receive.py`

For every INT packet, compute:

\[
\text{avg\_qdepth} = \frac{\sum_{i=1}^{N} qdepth_i}{N}
\]

Where \(N\) is the number of INT hop records in the packet.

Implementation outline:
1) Parse the INT header list (as already done for per-hop prints)
2) Sum all `queue_depth` fields, count hops, compute average (float)
3) Print the per-hop lines **and** an additional line such as:
   `Average Queue Depth: <value>`

Make sure the Scapy sniff/filter accepts both UDP and TCP payloads carrying INT headers (e.g., do not restrict to UDP-only).

#### Task C: Compare UDP vs TCP traffic

Run two experiments and record queue behavior.

- **UDP (existing):**

  ```bash
  mininet> h1 python3 send.py 10.0.2.2 "INT UDP" 50
  ```

- **TCP (iperf example):**

  ```bash
  mininet> h2 iperf -s -p 5001
  mininet> h1 iperf -c 10.0.2.2 -p 5001 -t 10
  ```

  For UDP load with iperf, add `-u -b 20M` on the client to vary rate.

Observe and capture the printed INT metadata and computed average queue depth for both traffic types.

---

### 4. Deliverables and Evidence

- Screenshots showing:
  - Successful baseline run (Part 1)
  - Average queue depth output (Part 2)
  - UDP vs TCP INT observations
- Short analysis notes:
  - How queue depth changes with offered load
  - Differences between UDP (no congestion control) and TCP (self-throttling) behavior
- If required by your submission system, include updated `simple_int.p4` and `receive.py` with comments explaining the added logic.

---

### 5. Quick Checklist

- Baseline `sudo p4run` works and packets are seen at `h2`
- Registers increment and accumulate without overflow
- Receiver prints per-hop data **and** average queue depth per packet
- Tests executed for both UDP and TCP; observations recorded
- Screenshots and brief analysis ready for submissionThis is a comprehensive English guide for your **Computer Networks Course Project 2**, focusing on **P4 Programmable Switches** and **In-band Network Telemetry (INT)** using the `simple_int` example.

---

## Computer Networks: P4 Switch Project 2

### Project Title: `simple_int` (In-band Network Telemetry)

### 1. Prerequisites and Tools

To complete this project, you need the following environment (typically provided in the P4 Virtual Machine):

* **P4 Virtual Machine (VM)**
* **Mininet:** Network emulator.
* **BMv2 (Software Switch):** Behavioral Model version 2.
* **Python 3:** For sending and receiving scripts.
* **Scapy:** Python library for packet manipulation.

---

### 2. Part 1: Basic INT Implementation

**Objective:** Run a pre-built INT example to understand how network telemetry data (Switch ID, Queue Depth) is embedded directly into data packets.

#### Step 1: Clone the Repository

Open your terminal in the P4 VM and run:

```bash
cd ~
git clone https://github.com/nsg-ethz/p4-learning.git
cd ~/p4-learning/examples/simple_int

```

*Note: Ensure the directory contains `p4app.json`.*

#### Step 2: Launch the Network

Unlike some other examples, this one does not use `run.sh`. You must use `p4run`:

```bash
sudo p4run

```

This command compiles the P4 code, creates the Mininet topology, and configures the switches.

#### Step 3: Run the Receiver (h2)

In the Mininet CLI, open a terminal for the destination host (`h2`) to listen for packets:

```bash
mininet> h2 python3 receive.py

```

**Why h2?** This script sniffs the `h2-eth0` interface. It must run inside the `h2` namespace to see the traffic. You should see the message: `sniffing on h2-eth0`.

#### Step 4: Send INT Traffic (h1)

In the Mininet CLI, send packets from `h1` to `h2`:

```bash
mininet> h1 python3 send.py 10.0.2.2 "INT test" 5

```

* `10.0.2.2`: Destination (h2).
* `"INT test"`: Payload message.
* `5`: Number of packets.

#### Expected Output on h2:

The receiver will extract and print the INT headers added by each switch:

```text
--- INT packet received ---
Switch ID: 1 | Queue Depth: 18 | Output Port: 2
Switch ID: 2 | Queue Depth: 24 | Output Port: 1

```

---

### 3. Part 2: Project Tasks (The Assignment)

**Objective:** Modify the P4 code and Python scripts to collect **Aggregated Statistics** (Cumulative data) rather than just per-hop snapshots.

#### Task A: Modify the P4 Code (`simple_int.p4`)

You need to implement **Registers** to keep track of network state over time.

1. **Define Registers:** Create registers to store:
* Total number of packets passed through the switch.
* Cumulative sum of the `Queue Depth`.


2. **Update Logic:** In the **Ingress Pipeline**:
* Read the current value of the register.
* Add the current `standard_metadata.enq_qdepth` to the total.
* Increment the packet counter.
* **Type Casting:** Note that `enq_qdepth` might be 19-bit; you may need to cast it to 32-bit to avoid overflow in your registers.



#### Task B: Modify the Receiver (`receive.py`)

Update the Python script to calculate the **Average Queue Depth** across the entire path for every packet received.

* **Formula:**  (where  is the number of hops).
* The script should print this average value for every incoming packet.

#### Task C: Traffic Comparison (UDP vs. TCP)

Perform tests for two types of traffic and record the differences in queue behavior:

1. **UDP:** Use the existing `send.py`.
2. **TCP:** Use a tool like `iperf` or a custom TCP script.
* *Note:* You don't need to change the P4 code for TCP, but you must ensure your `receive.py` (Scapy filter) is configured to capture both UDP and TCP packets containing INT headers.



---

### 4. Deliverables

To complete the project, you must provide:

1. **Screenshots:** * Successful execution of Part 1.
* The `Average Queue Depth` output in Part 2.
* Comparison of INT data between UDP and TCP traffic.


2. **Analysis:** A brief report explaining:
* How the queue depth changed under different traffic loads.
* The qualitative difference between UDP and TCP queueing behavior (e.g., how TCP's congestion control affects the queue).

