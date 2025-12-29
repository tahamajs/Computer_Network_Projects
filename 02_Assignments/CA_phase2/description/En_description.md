**In the Name of God, the Bestower of Life**

Computer Networks – Fall 1404 (2025)

Project Phase 2 – Problem 1

Deadline: 30th of Dey (January 20)

### **Designing a UDP-based Application with Rate Control: "TCP-Friendliness"**

**Problem 1: Simple Implementation of TFRC-like Mechanism in ns-2**

Description:

The goal is to design a UDP implementation that adjusts its sending rate based on the presence of traffic (specifically packet loss) so that it behaves similarly to TCP. We want to observe fairness in a shared link.

Specifically, we want to see:

1. What behavior normal UDP exhibits alongside TCP (usually **unfair** , often causing packet loss for TCP).
2. How a rate-controlled UDP can behave more respectfully and divide resources more fairly (i.e., become **TCP-Friendly** ).

**Objectives for this phase include:**

1. **Implementation of a UDP sender** that simply adjusts its rate based on RTT and packet loss.
2. **Simple Algorithm (TFRC-like - TCP Friendly Rate Control):** Gradual rate reduction upon detecting loss, and slow rate increase in the _absence_ of loss.

---

### **1. Scenarios**

Compare the following in a **Shared Bottleneck** topology:

1. TCP vs. **Uncontrolled UDP** (Standard UDP).
2. TCP vs. **Controlled UDP** (The new algorithm).

**Topology:**

- A "Dumbbell" topology or single bottleneck link (R1 – R2).
- TCP and UDP flows compete on this shared bottleneck link.

---

### **2. Implementation Method: Rate Control**

You need to configure an `Application/Traffic/CBR` such that its rate changes dynamically.

- **Simplest Way:** Implement this at the **TCL level** . The `application` sends data, and the `receiver` uses a control function to adjust the sending rate on the sender side.
- **More Precise Way:** Create a new **Agent in ns-2** (C++ + OTcl binding), for example, `Agent/UDP/TCPFriendly`. It contains a `send_rate` variable, and every **$T$** seconds (or based on ACKs/Loss), it increases or decreases the rate.

**Proposed Rate Control Algorithm (Simple TFRC-like):**

- **Upon detecting Packet Loss:**
  - Decrease the rate multiplicatively.
  - **Formula:** `rate = rate × 0.85`
  - _Reasoning:_ This performs **Multiplicative Decrease** , ensuring a conservative reduction to alleviate congestion.
- **Upon completing a full RTT without any loss:**
  - Increase the rate slowly.
  - **Formula:** `rate = rate + α`
  - **Where:** `α = 0.01 × rate`
  - _Reasoning:_ This mimics **Additive Increase** (or a very slow ramp-up) compatible with TCP.

---

### **3. Analysis and Comparison**

You must run the simulation for **three states** :

1. **TCP Only** (Baseline).
2. **TCP + Uncontrolled UDP** .
3. **TCP + Controlled UDP** .

**For each state, extract and compare the following metrics:**

- **Throughput** (for each flow).
- **Packet Loss** .
- **Fairness Index** (Jain’s Fairness Index).
- **Average Delay** .

**Expected Output Behavior:**

- **Uncontrolled UDP:** Should likely starve the TCP flow (TCP gets very little bandwidth).
- **Controlled UDP:** The share between UDP and TCP should become fairer, resulting in a **Jain’s Index closer to 1** (or significantly better than the uncontrolled case).

Final Question:

In the analysis section of your charts, answer the following:

> "Demonstrate how this simple increase-decrease algorithm causes the UDP flow to become 'TCP-Friendly'."

---

**Note:** If you make any assumptions during the simulation (that are not explicitly stated in the project description), they must be fully explained in your documentation.

**References & Links:**

1. [Wikipedia: TCP Congestion Control](https://en.wikipedia.org/wiki/TCP_congestion_control)
2. [Wikipedia: TCP Friendly Rate Control](https://en.wikipedia.org/wiki/TCP_Friendly_Rate_Control)
3. [Educative: What is TCP Fairness](https://www.educative.io/answers/what-is-tcp-fairness)
4. [Wikipedia: Fairness Measure](https://en.wikipedia.org/wiki/Fairness_measure)
5. [ResearchGate: Jain’s Fairness Index vs Bottleneck Capacity](https://www.researchgate.net/figure/Jains-Fairness-Index-vs-bottleneck-capacity-for-TCP-New-Reno-TCP-Vegas-TCP-Cubic_fig10_225675247)

Contact:

If you have any questions or ambiguities, email me.esmaeili@ut.ac.ir or follow up through the class representative.

**Good Luck.**
