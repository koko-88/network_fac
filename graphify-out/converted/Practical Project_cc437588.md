<!-- converted from Practical Project.docx -->

Practical Project: OSPF Routing Using GNS3 or EVE-NG
1 - Your topology must consists at least of 9 routers and each router has its   own LAN, the routers are distributed on 3 areas A0 ( the backbone area), A1 and A2.Each area has 3 routers are connected in triangular form.
Note: The triangular form provides alternative paths between routers and allows you to test OSPF convergence after a link failure.
2 - It is important to understand the following
- Configuring OSPFv2.
- Understanding OSPF neighbor relationships.
- Configuring Single-Area and Multi-Area OSPF through ABR.
- Analyzing routing tables and OSPF metrics.
- Testing network connectivity and fault recovery.
- OSPF routers ID are assigned through loop back interfaces.
- Ensure that all LAN networks are reachable.
3. IP Addressing Plan.
- You have 9 :LANS, 1 LAN/router
Addresses from 192.168.1.0/24 to 192.168.9.0/24
- In WAN, use point to point networks ( i,e subnet mask /30) between
each two routers with your own numbers.
- For loopback interfaces use 1.1.1.1 , 2.2.2.2 ………..….  to 9.9.9.9



4 - The output of the following commands
show ip ospf neighbor
show ip route ospf
show ip ospf interface brief
show ip protocols
show ip ospf database
ping

5 – In case of link failure, how OSPF choose the alternative path ?


General Instructions
1 – The team at most 4 students.  i.e the team may be 3 , 2 or 1.
2 – You are free to choose GNS-3 or Eve-NG.
3 – All will be asked.
4 – The project evaluation (10 marks).


Good luck
Dr. Emad
