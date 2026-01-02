
### **Computer Networks - Fall 2025**

**Homework 6**


**Deadline:** 19 Dey (approx. Jan 8) 

---

### **Question 1**

Consider the figure described below. The IP and MAC addresses for nodes A, B, C, and D, as well as the router interfaces, are shown.

**Figure Details (Image 1):**

* 
**Node A:** MAC: `F3-C7-81-79-AB-1B`, IP: `128.119.191.225`.


* 
**Node B:** MAC: `97-70-29-7A-11-BF`, IP: `128.119.18.194`.


* 
**Node C:** MAC: `47-38-46-07-81-28`, IP: `128.119.227.121`.


* 
**Node D:** MAC: `83-07-89-76-7C-6F`, IP: `128.119.227.34`.


* 
**Router Interface (left, near A):** MAC: `52-36-EC-F2-10-58`, IP: `128.119.191.205`.


* 
**Router Interface (top, near B):** MAC: `10-41-06-54-AA-6E`, IP: `128.119.18.244`.


* 
**Router Interface (right, near D):** MAC: `96-ED-0C-6E-E6-04`, IP: `128.119.227.158`.


* **Network Points:** The diagram marks specific points along the path: Point (1) is between Node A and the switch; Point (2) is between the switch and the router interface; Point (3) is the router interface facing Node B; Point (4) is the router interface facing Node D; Point (5) is between the right switch and Node D; Point (6) is near Node C.



**Questions:**
Consider an IP datagram being sent from Node A to Node D.

* 
**(a)** What is the source MAC address at point 1? 


* 
**(b)** What is the destination MAC address at point 1? 


* 
**(c)** What is the source IP address at point 1? 


* 
**(d)** What is the destination IP address at point 1? 


* 
**(e)** Do the source and destination MAC addresses change at point 2? 


* 
**(f)** Do the source and destination MAC addresses change at point 4? 


* 
**(g)** What is the source MAC address at point 4? 


* 
**(h)** What is the destination MAC address at point 4? 


* 
**(i)** Do the source and destination MAC addresses change at point 5? 



---

### **Question 2**

Suppose there are 2 active nodes, each having an infinite supply of frames they wish to send, and these frames have a fixed size of  bits. If two or more frames collide, all nodes will detect the collision.

There are two versions of the Aloha protocol: **Slotted Aloha** and **Pure Aloha**. In this problem, we examine the efficiency of these two types. In the Slotted Aloha case, frames are sent only at the beginning of a time slot; sending each frame takes exactly one full time slot, and the clocks of all nodes are synchronized.

Please round your answers to two decimal places.

* 
**(a)** Assuming a transmission probability , what is the maximum efficiency? 


* 
**(b)** Assuming a transmission probability , what is the maximum efficiency? 



---

### **Question 3**

Suppose nodes A and B are on a broadcast channel with a rate of 10 Mbps, and the propagation delay between the two nodes is 245 bit times. Suppose A and B send an Ethernet frame simultaneously. The frames collide, and then A and B choose different values for  in the CSMA/CD algorithm.

Assuming no other nodes are active, can the retransmissions of A and B collide with each other? To answer, it is sufficient to examine the following example: Suppose A and B start transmitting at time  bit times. Both detect the collision at time  bit times. Suppose  and .

* 
**(a)** At what time does B schedule its retransmission? 


* 
**(b)** At what time does A start transmitting? 


* 
*(Note: According to the protocol, nodes must wait for an idle channel after returning to Step 2)*.




* 
**(c)** At what time does A's signal reach B? 


* 
**(d)** Does B refrain from transmitting at its scheduled time? 



---

### **Question 4**

Suppose four active nodes—A, B, C, and D—are competing to access a channel using **Slotted ALOHA**. Assume each node has an infinite number of packets to send. Each node attempts to transmit in each slot with probability . The first slot is numbered 1, the second slot is numbered 2, and so on.

* 
**(a)** What is the probability that node A has a success for the *first time* in slot 4? 


* 
**(b)** What is the probability that *any* node (one of A, B, C, D) has a success in slot 5? 


* 
**(c)** What is the probability that the *first success* (by any node) occurs in slot 4? 


* 
**(d)** What is the efficiency of this four-node system? 



---

### **Question 5**

Consider the Cyclic Redundancy Check (CRC) algorithm. Suppose the 4-bit generator () is , the data () is , and  (meaning the degree of the generator polynomial is 3, so 3 CRC bits must be generated).

* 
**5.1.** Calculate the CRC value (Remainder ). 


* **5.2.** Write the final transmitted bit string in the form . 



---

### **Question 6**

Consider a LAN consisting of 10 computers connected by two self-learning Ethernet switches. Suppose at time , the switch tables for both switches are empty. At times , in each time step, one host sends a frame to another host, and the destination immediately replies (before the next time step begins).

**Figure Details (Image 2 - Topology & Ports):**
The schematic shows two switches connected to each other and to various hosts.

* **Left Switch:**
* Connected to Host **G** on Port **10**.


* Connected to Host **H** on Port **11**.


* Connected to Host **L** on Port **15**.


* Connected to Host **K** on Port **14**.


* Connected to Host **J** on Port **13**.


* Connected to Host **I** on Port **12**.


* Connected to the Right Switch via Port **8**.




* **Right Switch:**
* Connected to Host **A** on Port **1**.


* Connected to Host **B** on Port **2**.


* Connected to Host **C** on Port **3**.


* Connected to Host **D** on Port **4**.


* Connected to Host **E** on Port **5**.


* Connected to Host **F** on Port **6**.


* Connected to the Left Switch via Port **7**.




* **Tables in Image:** The image displays example Switch Tables (MAC addr, interface, TTL). Note that the problem states tables are *empty* at , so the tables shown in the image likely represent a state *after* some traffic has passed, or are examples of the table structure.



**Questions:**

* **6.1.** At , which two nodes communicated? Write the answer alphabetically as  (if there is enough info for only one node, write that; if no info, write n/a). Also, provide a reason for your answer.


* 
**6.2.** At , which two nodes communicated? 


* 
**6.3.** At , which two nodes communicated? 


* 
**6.4.** At , which two nodes communicated? 



---

### **Question 7**

Show that the maximum efficiency in **Pure ALOHA** is equal to .

---

### **Question 8**

If all existing links in the Internet provided Reliable Delivery service, would the Reliable Delivery service of TCP become unnecessary? Why or why not? 

---

### **Question 9**

Consider two nodes, A and B, using the **Slotted ALOHA** protocol to compete for a channel. Suppose node A has more data to transmit than node B, and the retransmission probability for node A, denoted , is greater than the retransmission probability for node B, denoted .

* 
**(a)** Provide a formula for the **average throughput** of node A. What is the **total efficiency** of the protocol with these two nodes present? 


* **(b)** If , is the average throughput of node A double the average throughput of node B? Why or why not? If not, how can you choose  and  so that this occurs? 


* **(c)** Generally, suppose there are  nodes, among which node A has a retransmission probability of , and all other nodes have a retransmission probability of . Provide expressions to calculate the **average throughputs** for node A and for any other node.



---

### **Question 10**

Consider the figure below. First, the router between Subnet 1 and Subnet 2 is replaced with a switch **S1**, and the router between Subnet 2 and Subnet 3 is named **R1**.

**Figure Details (Image 3):**

* 
**Subnet 1:** Contains Host **A** and Host **B** connected to a central device (now Switch S1).


* 
**Subnet 2:** Contains Host **D** and Host **C** connected to the central network backbone.


* 
**Subnet 3:** Contains Host **E** and Host **F** connected to the rightmost router (R1).


* **Topology:** The structure is essentially: [Subnet 1] -- (S1) -- [Subnet 2] -- (R1) -- [Subnet 3].

**Questions:**

* **(a)** Consider sending an IP datagram from **Host E** to **Host F**. Does Host E ask Router R1 to help transmit the datagram? Why? In the Ethernet frame containing this IP datagram, what are the source and destination IP and MAC addresses? 


* **(b)** Suppose **Host E** wants to send an IP datagram to **Host B**, and assume Host E's ARP cache does not contain Host B's MAC address. Does Host E perform an ARP query to find Host B's MAC address? Why? In the Ethernet frame (containing the IP datagram destined for B) that is delivered to Router R1, what are the source and destination IP and MAC addresses? 


* **(c)** Suppose **Host A** wants to send an IP datagram to **Host B**. Neither Host A's ARP cache contains Host B's MAC address, nor does Host B's ARP cache contain Host A's MAC address. Also, assume the **forwarding table** of switch **S1** only contains entries for **Host B** and **Router R1**. Therefore, Host A broadcasts an **ARP request** message.


* After Switch S1 receives this ARP request message, what actions does it take? 


* Does Router R1 also receive this ARP request message? 


* If so, does R1 forward this message to Subnet 3? 


* After Host B receives this ARP request message, it sends an **ARP response** message to Host A. However, will B send an ARP request message to ask for Host A's MAC address? Why? 


* Finally, when Switch S1 receives the ARP response message sent by Host B, what will it do? 





---

### **Important Notes**

* 
**(a)** The submission deadline is stated in the assignment header and on elearn.


* 
**(b)** All assignments (except in-class ones) are received via elearn; other submission methods are not accepted.


* **(c)** If assignments are submitted in **LaTeX** and strictly using the Assignment Template, **5% extra credit** will be considered as a bonus. The template is available on elearn.


* **(d)** The submitted assignment file must include the required files. If prepared in LaTeX, the source files required to execute the LaTeX file must be sent along with the PDF. Name the file as follows: `CN#_StudentNumber#_StudentName`.


* 
**(e)** Late submission of assignments and course projects will be possible solely based on the rules mentioned in Chapter Zero.