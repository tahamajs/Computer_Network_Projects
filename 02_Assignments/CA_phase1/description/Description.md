## 1. NS2 Simulation Software

The **NS** simulator is a powerful tool used for simulating computer, communication, and networking systems, supporting various network protocols. It originated from the **REAL Network Simulator Project** started in 1989 and has been developed and expanded over recent years. NS2 is designed based on **event-driven simulation** techniques and covers a large number of applications, protocols, network types, network components, and network models, which are referred to as simulated objects.

### 1.1. Programming in NS2

NS2 relies on two languages: an **object-oriented language, C++** , and an **OTCL interpreter** , which is an object-oriented extension of TCL. C++ is used for implementing protocols and processing incoming data packets due to its **high speed** . OTCL is used for setting up the network structure and topology, as well as executing user command scripts.

- The OTCL language can utilize C++ compiled objects through a link provided by **tclcl** (a TCL/C++ interpreter), which creates a mapping between OTCL and C++ objects.
- NS is a precise event-driven simulator where time advancement depends on the scheduling of events maintained by the event scheduler.

---

## 2. Project Definition (Comparison of TCP Reno, Tahoe, and Vegas Protocols)

The primary goal of this project is to implement and simulate the **TCP Reno, Tahoe, and Vegas** congestion control protocols and compare their performance within the specified topology based on metrics: **Throughput** , **Round-Trip Time (RTT)** , and **Packet Loss Rate** .

### 2.1. Network Topology

The following topology must be used for the simulation:

---

- The diagram shows the bandwidth and delay for each link.
- The variable link delay (shown as "variable delay" in the figure) must be set **randomly** between **5 milliseconds and 25 milliseconds** during the simulation.

### 2.2. Network Conditions

The following conditions apply to the network above:

- A continuous data transfer flow exists **from Node 1 to Node 5** and another flow **from Node 2 to Node 6** .
- The **queue size** in the routers (Nodes 3 and 4) is **10 packets** .
- The **TTL** (Time-to-Live) value is **64** .
- The network capacity is considered **constant** .
- Use the **default NS2 TCP packet size** , which is **1000 bytes** (as per the figure).
- The **IPV4** network protocol should be used.
- For parameters such as the initial window size, maximum window size, etc., use the **default NS2 values** (if not defined, the defaults must be explained).

### 2.3. Simulation Execution

The simulation must be performed under the following conditions:

- The simulation should be executed **10 times** , each for **1000 seconds** , and the **average** of the data should be considered.
- Assume that the flow is continuously sending data, and there is **no loss** on the data links (however, there will be packet loss in the routers due to the limited buffer size).
- Assume that the bandwidth of each link is **constant** .

---

## 3. Simulation Output

The three target TCP protocols must be analyzed and compared for the metrics of **Throughput** , **RTT** , and **Packet Loss Rate** by **plotting graphs** from the simulation results.

The output will consist of **3 graphs** , one for each metric. Each graph must contain **6 plot lines** , representing **2 flows** for the **3 TCP protocol types** .

- _Example:_ The first graph should contain the lines representing the **Throughput** metric for both flows for all three TCP protocols (Reno, Tahoe, Vegas).
- The report file **must include sufficient explanations** of the graphs and a thorough **analysis** comparing the protocols.
- The files containing the data for these graphs must be submitted along with the simulation files.

**\*Note:** Any assumptions made during the simulation (that are not explicitly stated in the project description) must be fully explained in the documentation.\*

---

## 4. References and Links

The provided links are:

- [https://en.wikipedia.org/wiki/TCP](https://en.wikipedia.org/wiki/TCP)\_congestion_control
- [https://en.wikipedia.org/wiki/BIC](https://en.wikipedia.org/wiki/BIC)\_TCP
- [http://intronetworks.cs.luc.edu/current/html/ns2.html](http://intronetworks.cs.luc.edu/current/html/ns2.html)
- [https://web.archive.org/web/20160103040648/http://www.isoc.org/inet2000/cdp](https://web.archive.org/web/20160103040648/http://www.isoc.org/inet2000/cdp) ro ceedings/2d/2d_2.htm
- [https://slogix.in/ns2-simulation-samples](https://www.google.com/search?q=https://slogix.in/ns2-simulation-samples)
- [https://www.ietf.org/archive/id/draft-cardwell-iccrg-bbr-congestion-control-01.html](https://www.ietf.org/archive/id/draft-cardwell-iccrg-bbr-congestion-control-01.html)
- [https://www.google.com/url?sa=t&amp;source=web&amp;rct=j&amp;opi=89978449&amp;url=https://www.ietf.org/proceedings/97/slides/slides-97-iccrg-bbr-congestion-control-02.pdf&amp;ved=2ahUKEwjc1t7r6rGJAxWlU6QEHa9XBo0QFnoECCYQAQ&amp;usg=](https://www.google.com/search?q=https://www.google.com/url%3Fsa%3Dt%26source%3Dweb%26rct%3Dj%26opi%3D89978449%26url%3Dhttps://www.ietf.org/proceedings/97/slides/slides-97-iccrg-bbr-congestion-control-02.pdf%26ved%3D2ahUKEwjc1t7r6rGJAxWlU6QEHa9XBo0QFnoECCYQAQ%26usg%3D) AOvVaw3aZKbctlus-Zp6SnAezE-S

---

For any questions or ambiguities, please send an email to **me.esmaeili@ut.ac.ir** or follow up through the class representative.

**Good luck!**
