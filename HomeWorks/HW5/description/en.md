
**Computer Networks**
**Fall 2025**
**Deadline:** 10th of Dey (Approx. December 31st)
**Homework 5**

* Students whose student number ends in an **ODD** digit must answer the questions with odd numbers (1, 3, 5, 7, 9).
* Students whose student number ends in an **EVEN** digit must answer the questions with even numbers (2, 4, 6, 8, 10).

**Please note that Question 11 is MANDATORY for ALL students.**

---

### 1

Compare and analyze the characteristics of a **Centralized Routing Algorithm** versus a **Distributed Routing Algorithm**. Provide one example of a routing protocol that uses a centralized approach and one example of a protocol that uses a decentralized (distributed) approach.

---

### 2

"When a BGP router receives an advertised route from its neighbor, it must append its own identity to the received path and then send that new path to all of its neighbors."
Is this statement **True or False**? Explain your answer.

---

### 3 - Dijkstra's Link State Algorithm

Consider the incomplete 6-node network shown below (referring to the image in original doc) with the given link costs.
Consider the completed table below, which calculates the shortest distance to all nodes from node **V**:

| Node | Shortest Distance from V | Previous Node |
| --- | --- | --- |
| V | 0 | n/a |
| W | 4 | V |
| U | 5 | V |
| Z | 5 | W |
| X | 6 | W |
| Y | 8 | W |

1. For link **X**, what is the cost associated with this link? If the answer cannot be determined from the available information, answer with 'n/a'.
2. For link **Y**, what is the cost associated with this link? If the answer cannot be determined from the available information, answer with 'n/a'.

---

### 4 - Bellman Ford Distance Vector Algorithm

Consider the 6-node network shown below (referring to the image in original doc) with the provided link costs:

1. When the algorithm converges, what are the **distance vectors** from router 'Y' to all routers? Write your answer in the format `u,v,w,x,y`.
2. What are the **initial** distance vectors for router 'U'? Write your answer in the format `u,v,w,x,y`. If a distance is infinity, write 'x' (or ).
3. The phrase "**Good news travels fast**" holds very true in distance vector routing when link costs decrease; what is the name of the problem that can occur when link costs **increase**?

---

### 5

Consider a general topology and a **synchronous** version of the distance-vector algorithm. Suppose that in each iteration, a node exchanges its distance vectors with its neighbors and receives their distance vectors. Assuming the algorithm starts such that each node only knows the costs associated with its direct neighbors, what is the **maximum number of iterations** required before the distributed algorithm converges? Justify your answer.

---

### 6

Consider the network fragment shown below (referring to the image in original doc).
Node **x** has only two connected neighbors, **w** and **y**. Node **w** has a minimum-cost path to destination **u** (not shown) with a value of **5**, and **y** has a minimum-cost path to **u** with a value of **6**. The complete paths from **w** and **y** to **u** (and between **w** and **y**) are not shown. All link costs in the network are strictly positive integers.

a) Provide the **distance vector** for **x** for destinations **y**, **w**, and **u**.
b) Provide a change in link-cost for either  or  such that, as a result of running the distance-vector algorithm, **x** informs its neighbors of a **new** minimum-cost path to **u**.
c) Provide a change in link-cost for either  or  such that, as a result of running the distance-vector algorithm, **x** does **not** inform its neighbors of a new minimum-cost path to **u**.

---

### 7

Consider the figure below (referring to the image in original doc).
Assume there is another router **w** connected to router **y** and **z**. The costs of all links are given as follows:






Assume that **poisoned-reverse** is used in the distance-vector routing algorithm.

a) When the distance vector routing stabilizes, routers **y**, **w**, and **z** inform each other of their distances to **x**. What distance values do they tell each other?
b) Now assume that the link cost between **x** and **y** increases to **60**. Will the **count-to-infinity** problem occur even if poisoned reverse is used? Why or why not? If the count-to-infinity problem exists, how many iterations are needed for the distance vector routing to reach a stable state again? Justify your answer.
c) How would you change  so that if  changes from 4 to 60, the count-to-infinity problem does not exist at all?

---

### 8

Consider the network below (referring to the image in original doc).
Using the indicated link costs, use **Dijkstra's shortest-path algorithm** to calculate the shortest path from **x** to all network nodes. Show how the algorithm works by computing a table.

---

### 9

Consider the network shown below (referring to the image in original doc).
Assume **AS3** and **AS2** are running **OSPF** for their intra-AS routing protocol. Assume **AS1** and **AS4** are running **RIP** for their intra-AS routing protocol. Assume **eBGP** and **iBGP** are used for the inter-AS routing protocol.
Specifically, eBGP is used on the physical links between AS4 and AS2. Initially, assume there is no inter-AS routing protocol.

a. From which routing protocol does **Router 3c** learn about prefix **x**: eBGP, RIP, OSPF, or iBGP?
b. From which routing protocol does **Router 3a** learn about **x**?
c. From which routing protocol does **Router 1c** learn about **x**?
d. From which routing protocol does **Router 1d** learn about **x**?

---

### 10

Assume ASs **X** and **Z** are not directly connected but are connected via **AS Y**.
Also assume that **X** has a peering agreement with **Y**, and **Y** has a peering agreement with **Z**.
Finally, assume that **Z** wants to transit all traffic related to **Y**, but does **not** want to transit traffic related to **X**.

Does BGP allow **Z** to implement this policy?

---

### 11 - Part One: ICMP Pinger Exercise

In this exercise, you will gain a better understanding of the Internet Control Message Protocol (ICMP). You will learn how to implement a **Ping** application using ICMP request and reply messages.

* **Ping** is a computer network application used to test whether a specific host is reachable on an IP network.
* It is also used for self-testing the computer's network interface card or as a latency test.
* It works by sending "**ICMP echo request**" packets to the target host and listening for "**ICMP echo reply**" answers.
* The "echo reply" is sometimes called a "**pong**".
* Ping measures the **round-trip time (RTT)**, records packet loss, and prints a statistical summary of the received echo reply packets (minimum, maximum, and average round-trip times, and in some versions, the standard deviation of the mean).

Your task is to develop your own Ping program in **Python**. Your program will use ICMP, but to keep it simple, it will not strictly follow the official specification in RFC 1739. Note that you only need to write the **client-side** of the program, as the functionality required on the server-side is built into almost all operating systems.

You must complete the Ping program to send ping requests to a specified host at an interval of approximately one second. Each message contains a data payload that includes a **timestamp**. After sending each packet, the program waits up to one second to receive a reply. If one second passes without a reply from the server, the client assumes that either the ping packet or the pong packet was lost in the network (or that the server is down).

**Additional Notes:**

1. In the `receiveOnePing` method, you must receive the `ICMP_ECHO_REPLY` structure and fetch the required information such as Time to Live (TTL), sequence number, checksum, etc. Study the `sendOnePing` method before attempting to complete `receiveOnePing`.
2. You do not need to worry about the checksum, as it is provided in the code.
3. This exercise requires the use of **raw sockets**. On some operating systems, you may need **administrator/root privileges** to run your Pinger program.
4. Refer to the end of this programming section for more information on ICMP.

**Testing the Pinger:**

* First, test your client by sending packets to **localhost** (i.e., 127.0.0.1).
* Then, you should see how your Pinger program communicates across the network by pinging servers on **different continents**.

**What to Submit:**
You must submit the complete client code (`starter-code-CA5-P1.py`) and **screenshots** of your Pinger output for **four target hosts**, each located on a different continent. Therefore, both the code and the report are required for full marks.

**Optional Exercises:**

1. Currently, the program calculates the Round Trip Time (RTT) for each packet and prints it individually. Modify this to match how the standard ping program works. You should report the **minimum, maximum, and average RTTs** at the end of all client pings. Additionally, calculate the **packet loss rate** (in percentage).
2. Your program can currently only detect timeouts in receiving ICMP echo replies. Modify the Pinger program to parse ICMP response **error codes** and display the corresponding error results to the user. Examples of ICMP response error codes include: `0: Destination Network Unreachable`, `1: Destination Host Unreachable`.

---

#### Internet Control Message Protocol (ICMP)

**ICMP Header**
The ICMP header starts after bit 160 of the IP header (unless IP options are used).

| Bits | 160-167 | 168-175 | 176-191 |
| --- | --- | --- | --- |
| **Row 1** | Type | Code | Checksum |
| **Row 2** | ID | Sequence |  |

* **Type:** The ICMP type.
* **Code:** A subtype for the given ICMP type.
* **Checksum:** Error checking data calculated from the ICMP header + data, with this field set to 0 during calculation.
* **ID:** An ID value, which must be returned in the case of an echo reply.
* **Sequence:** A sequence value, which must be returned in the case of an echo reply.

**Echo Request**
An Echo Request is an ICMP message whose data is expected to be returned in an "echo reply" ("pong"). The host must respond to all echo requests with an echo reply containing the exact data received in the request message.

* **Type** must be set to 8.
* **Code** must be set to 0.
* **Identifier** and **Sequence Number** can be used by the client to match the reply with the request that caused the reply.
* In practice, most Linux systems use a unique identifier for each ping process, and the sequence number is an incrementing number within that process.
* Windows uses a fixed identifier that varies between Windows versions and a sequence number that is only reset at boot time.


* The data received by the echo request must be completely included in the echo reply.

**Echo Reply**
An Echo Reply is an ICMP message generated in response to an Echo Request and is mandatory for all hosts and routers.

* **Type** and **Code** must be set to 0.
* **Identifier** and **Sequence Number** can be used by the client to determine which echo requests correspond to the echo replies.
* The data received in the echo request must be completely included in the echo reply.

---

### Part Two: Optional Exercise with Extra Credit

In this exercise, you will learn how to implement a **Traceroute** program using ICMP request and reply messages.

**Prerequisites:**
Students are strongly encouraged to complete the **ICMP Ping** exercise before doing the **ICMP Traceroute** exercise, as this experiment is performed with the same approach. Checksum calculation and Header construction are not covered in this exercise; refer to the ICMP Ping exercise for these. The naming of most variables and sockets is also similar.

**Theory and Operation:**
Traceroute is a computer network diagnostic tool that allows a user to trace the route from the host running the Traceroute program to any other host in the world. Traceroute is implemented with ICMP messages. It works by sending "ICMP echo" (Type 8) messages to the same destination with an **incrementing value in the "Time To Live" (TTL) field**.
Routers along the Traceroute path return an "**ICMP Time Exceeded**" (Type 11) message when the TTL field value reaches zero.
When the final destination receives the ICMP echo request message, it sends an "**ICMP reply**" (Type 0) message.
The IP addresses of the routers sending replies can be extracted from the received packets. The Round Trip Time (RTT) between the sending host and a router is determined by setting a timer on the sending host.

**Your Task:**
Your task is to develop your own Traceroute program in **Python** using ICMP. Your program will use ICMP, but for simplicity, it will not strictly follow the official RFC 1739 specification. Consequently, you are asked to complete the `starter-code-CA5-P2.py` code and report on it.

**Code:**
The starter code for the client is provided in the folder (Starter Code). You must complete this incomplete code.

* Places requiring code are marked with `# Fill in start` and `# Fill in end`.
* Each place may require one or several lines of code.

**Additional Notes:**

1. You do not need to worry about Checksum calculation as the code is already provided.
2. This exercise requires the use of **Raw Sockets**. On some operating systems, you may need **Admin/Root** access to run the Traceroute program.
3. For more information on ICMP, refer to the end of the ICMP Ping programming section.
4. This program will not work for websites that block ICMP traffic.
5. You may need to turn off your firewall or antivirus to allow sending and receiving messages.

**What to Submit:**

* You must submit the **complete code** and **screenshots** of your Traceroute output for **four different destination hosts**.
* Currently, the program only prints a list of IP addresses of all routers on the path from source to destination. Try to print the **name** of each intermediate router on the path as well, using the `gethostbyname` method.

---

**Points to Note:**

a) The submission deadline is stated in the assignment header and also on Elearn.
b) All assignments (except in-class exercises) are received via **Elearn**, and other submission methods are not accepted.
c) If assignments are submitted in **LaTeX** format and **only** using the Assignment Template, **5% extra marks** will be considered as a bonus. (The Template is available on Elearn.)
d) The submitted assignment file must include the required files. If the assignments are prepared in LaTeX format, it is necessary to submit the files required to run the LaTeX file along with the PDF file. Choose the file name as follows:
`CN#_StudentNumber#_StudentName`
e) Late submission of assignments and course projects will be possible **solely** based on the rules mentioned in **Chapter Zero**.