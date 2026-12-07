# OSPF verification report

The script wrote this report at 2026-12-07T10:41:55+02:00.
GNS3 server `http://localhost:3080` runs version `2.2.61`.
Compute `local` runs on host `localhost`.

## Executive summary

| Project | Mode | Doctor | Features passed | Checks passed | Result |
| --- | --- | --- | --- | --- | --- |
| `network_fac` | Multi-Area OSPF | pass | 4 of 4 | 140 of 140 | pass |

## Topology and health check

`doctor` ran these read-only checks before the script drove each project.

| Project | Check | Result |
| --- | --- | --- |
| `network_fac` | GNS3 server reachable | pass |
| `network_fac` | compute local connected | pass |
| `network_fac` | dynamips c7200 template matches the image, RAM, and slots | pass |
| `network_fac` | network_fac opened | pass |
| `network_fac` | exactly the 18 expected nodes exist on compute local | pass |
| `network_fac` | R1 to R9 run c7200 with 512 MB RAM and slots C7200-IO-FE, PA-2FE-TX, PA-2FE-TX | pass |
| `network_fac` | all 18 nodes started | pass |
| `network_fac` | exactly the 20 expected links exist | pass |
| `network_fac` | no link is suspended or filtered | pass |
| `network_fac` | no two nodes closer than 80px | pass |
| `network_fac` | all 9 routers report the expected router ID | pass |
| `network_fac` | 22 OSPF neighbor entries are FULL/- and all 9 routers installed the 8 remote LAN routes | pass |

## Multi-Area OSPF control plane (network_fac)

`ospf-routing` passed 64 of 64 checks on `R1` to `R9`. `R2` is an ABR.

`R2# show ip ospf neighbor`

```text
Neighbor ID     Pri   State           Dead Time   Address         Interface
3.3.3.3           0   FULL/  -        00:00:33    10.0.23.2       FastEthernet1/1
1.1.1.1           0   FULL/  -        00:00:35    10.0.12.1       FastEthernet1/0
4.4.4.4           0   FULL/  -        00:00:32    10.0.24.2       FastEthernet2/0
```

`R2# show ip route ospf`

```text
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       o - ODR, P - periodic downloaded static route, H - NHRP, l - LISP
       a - application route
       + - replicated route, % - next hop override

Gateway of last resort is not set

      1.0.0.0/32 is subnetted, 1 subnets
O        1.1.1.1 [110/2] via 10.0.12.1, 00:06:06, FastEthernet1/0
      3.0.0.0/32 is subnetted, 1 subnets
O        3.3.3.3 [110/2] via 10.0.23.2, 00:06:06, FastEthernet1/1
      4.0.0.0/32 is subnetted, 1 subnets
O        4.4.4.4 [110/2] via 10.0.24.2, 00:06:06, FastEthernet2/0
      5.0.0.0/32 is subnetted, 1 subnets
O        5.5.5.5 [110/3] via 10.0.24.2, 00:06:06, FastEthernet2/0
      6.0.0.0/32 is subnetted, 1 subnets
O        6.6.6.6 [110/3] via 10.0.24.2, 00:06:06, FastEthernet2/0
      7.0.0.0/32 is subnetted, 1 subnets
O IA     7.7.7.7 [110/3] via 10.0.23.2, 00:06:06, FastEthernet1/1
      8.0.0.0/32 is subnetted, 1 subnets
O IA     8.8.8.8 [110/4] via 10.0.23.2, 00:06:06, FastEthernet1/1
      9.0.0.0/32 is subnetted, 1 subnets
O IA     9.9.9.9 [110/4] via 10.0.23.2, 00:06:06, FastEthernet1/1
      10.0.0.0/8 is variably subnetted, 14 subnets, 2 masks
O        10.0.13.0/30 [110/2] via 10.0.23.2, 00:06:06, FastEthernet1/1
                      [110/2] via 10.0.12.1, 00:06:06, FastEthernet1/0
O IA     10.0.37.0/30 [110/2] via 10.0.23.2, 00:06:06, FastEthernet1/1
O        10.0.45.0/30 [110/2] via 10.0.24.2, 00:06:06, FastEthernet2/0
O        10.0.46.0/30 [110/2] via 10.0.24.2, 00:06:06, FastEthernet2/0
O        10.0.56.0/30 [110/3] via 10.0.24.2, 00:06:06, FastEthernet2/0
O IA     10.0.78.0/30 [110/3] via 10.0.23.2, 00:06:06, FastEthernet1/1
O IA     10.0.79.0/30 [110/3] via 10.0.23.2, 00:06:06, FastEthernet1/1
O IA     10.0.89.0/30 [110/4] via 10.0.23.2, 00:06:06, FastEthernet1/1
O     192.168.1.0/24 [110/2] via 10.0.12.1, 00:06:06, FastEthernet1/0
O     192.168.3.0/24 [110/2] via 10.0.23.2, 00:06:06, FastEthernet1/1
O     192.168.4.0/24 [110/2] via 10.0.24.2, 00:06:06, FastEthernet2/0
O     192.168.5.0/24 [110/3] via 10.0.24.2, 00:06:06, FastEthernet2/0
O     192.168.6.0/24 [110/3] via 10.0.24.2, 00:06:06, FastEthernet2/0
O IA  192.168.7.0/24 [110/3] via 10.0.23.2, 00:06:06, FastEthernet1/1
O IA  192.168.8.0/24 [110/4] via 10.0.23.2, 00:06:06, FastEthernet1/1
O IA  192.168.9.0/24 [110/4] via 10.0.23.2, 00:06:06, FastEthernet1/1
```

`R2# show ip ospf interface brief`

```text
Interface    PID   Area            IP Address/Mask    Cost  State Nbrs F/C
Lo0          1     0               2.2.2.2/32         1     LOOP  0/0
Fa0/0        1     0               192.168.2.1/24     1     DR    0/0
Fa1/1        1     0               10.0.23.1/30       1     P2P   1/1
Fa1/0        1     0               10.0.12.2/30       1     P2P   1/1
Fa2/0        1     1               10.0.24.1/30       1     P2P   1/1
```

`R2# show ip protocols`

```text
*** IP Routing is NSF aware ***

Routing Protocol is "application"
  Sending updates every 0 seconds
  Invalid after 0 seconds, hold down 0, flushed after 0
  Outgoing update filter list for all interfaces is not set
  Incoming update filter list for all interfaces is not set
  Maximum path: 32
  Routing for Networks:
  Routing Information Sources:
    Gateway         Distance      Last Update
  Distance: (default is 4)

Routing Protocol is "ospf 1"
  Outgoing update filter list for all interfaces is not set
  Incoming update filter list for all interfaces is not set
  Router ID 2.2.2.2
  It is an area border router
  Number of areas in this router is 2. 2 normal 0 stub 0 nssa
  Maximum path: 4
  Routing for Networks:
    2.2.2.2 0.0.0.0 area 0
    10.0.12.0 0.0.0.3 area 0
    10.0.23.0 0.0.0.3 area 0
    10.0.24.0 0.0.0.3 area 1
    192.168.2.0 0.0.0.255 area 0
  Passive Interface(s):
    FastEthernet0/0
  Routing Information Sources:
    Gateway         Distance      Last Update
    1.1.1.1              110      00:06:06
    3.3.3.3              110      00:06:05
    4.4.4.4              110      00:06:06
    5.5.5.5              110      00:06:06
    6.6.6.6              110      00:06:06
  Distance: (default is 110)
```

`R2# show ip ospf database`

```text
OSPF Router with ID (2.2.2.2) (Process ID 1)

		Router Link States (Area 0)

Link ID         ADV Router      Age         Seq#       Checksum Link count
1.1.1.1         1.1.1.1         374         0x80000003 0x00BE3F 6
2.2.2.2         2.2.2.2         374         0x80000003 0x003F9F 6
3.3.3.3         3.3.3.3         376         0x80000003 0x005082 6

		Summary Net Link States (Area 0)

Link ID         ADV Router      Age         Seq#       Checksum
4.4.4.4         2.2.2.2         366         0x80000001 0x00A87A
5.5.5.5         2.2.2.2         366         0x80000001 0x008499
6.6.6.6         2.2.2.2         366         0x80000001 0x0056C3
7.7.7.7         3.3.3.3         367         0x80000001 0x00FF13
8.8.8.8         3.3.3.3         367         0x80000001 0x00DB32
9.9.9.9         3.3.3.3         367         0x80000001 0x00AD5C
10.0.24.0       2.2.2.2         376         0x80000001 0x00B95B
10.0.37.0       3.3.3.3         377         0x80000001 0x000CF7
10.0.45.0       2.2.2.2         366         0x80000001 0x00DB23
10.0.46.0       2.2.2.2         366         0x80000001 0x00D02D
10.0.56.0       2.2.2.2         366         0x80000001 0x006C86
10.0.78.0       3.3.3.3         367         0x80000001 0x005188
10.0.79.0       3.3.3.3         367         0x80000001 0x004692
10.0.89.0       3.3.3.3         367         0x80000001 0x00E1EB
192.168.4.0     2.2.2.2         366         0x80000001 0x008342
192.168.5.0     2.2.2.2         366         0x80000001 0x008241
192.168.6.0     2.2.2.2         366         0x80000001 0x00774B
192.168.7.0     3.3.3.3         367         0x80000001 0x00447A
192.168.8.0     3.3.3.3         367         0x80000001 0x004379
192.168.9.0     3.3.3.3         367         0x80000001 0x003883

		Router Link States (Area 1)

Link ID         ADV Router      Age         Seq#       Checksum Link count
2.2.2.2         2.2.2.2         376         0x80000002 0x007B43 2
4.4.4.4         4.4.4.4         373         0x80000003 0x003D91 8
5.5.5.5         5.5.5.5         372         0x80000003 0x009C7F 6
6.6.6.6         6.6.6.6         373         0x80000003 0x00AD62 6

		Summary Net Link States (Area 1)

Link ID         ADV Router      Age         Seq#       Checksum
1.1.1.1         2.2.2.2         366         0x80000001 0x0033FB
2.2.2.2         2.2.2.2         376         0x80000001 0x00FA31
3.3.3.3         2.2.2.2         366         0x80000001 0x00D650
7.7.7.7         2.2.2.2         366         0x80000001 0x0028ED
8.8.8.8         2.2.2.2         366         0x80000001 0x00040D
9.9.9.9         2.2.2.2         366         0x80000001 0x00D537
10.0.12.0       2.2.2.2         376         0x80000001 0x003EE2
10.0.13.0       2.2.2.2         366         0x80000001 0x003DE1
10.0.23.0       2.2.2.2         376         0x80000001 0x00C451
10.0.37.0       2.2.2.2         366         0x80000001 0x0034D2
10.0.78.0       2.2.2.2         366         0x80000001 0x007963
10.0.79.0       2.2.2.2         366         0x80000001 0x006E6D
10.0.89.0       2.2.2.2         366         0x80000001 0x000AC6
192.168.1.0     2.2.2.2         366         0x80000001 0x00A424
192.168.2.0     2.2.2.2         376         0x80000001 0x008F39
192.168.3.0     2.2.2.2         366         0x80000001 0x008E38
192.168.7.0     2.2.2.2         366         0x80000001 0x006C55
192.168.8.0     2.2.2.2         366         0x80000001 0x006B54
192.168.9.0     2.2.2.2         366         0x80000001 0x00605E
```

## End-to-end LAN reachability

Each project pinged 36 distinct LAN pairs with 3 packets per pair.

| Measurement | Multi-Area OSPF (`network_fac`) |
| --- | --- |
| VPCS IP checks | 9 of 9 |
| LAN pairs tested | 36 |
| Packets sent | 108 |
| Packets received | 108 |
| Packet loss | 0% |

These sample pings ran in `network_fac`.

`PC1> ping 192.168.9.2 -c 3`

```text
84 bytes from 192.168.9.2 icmp_seq=1 ttl=60 time=78.365 ms
84 bytes from 192.168.9.2 icmp_seq=2 ttl=60 time=82.491 ms
84 bytes from 192.168.9.2 icmp_seq=3 ttl=60 time=95.211 ms
```

`PC4> ping 192.168.9.2 -c 3`

```text
84 bytes from 192.168.9.2 icmp_seq=1 ttl=59 time=99.800 ms
84 bytes from 192.168.9.2 icmp_seq=2 ttl=59 time=104.448 ms
84 bytes from 192.168.9.2 icmp_seq=3 ttl=59 time=106.685 ms
```

## Link failure convergence and recovery

Each project shut down `FastEthernet1/0` on `R1` and `FastEthernet1/0` on `R2`, and then brought both ports back up.

| Measurement | Multi-Area OSPF (`network_fac`) |
| --- | --- |
| Baseline route | [110/2] via 10.0.12.2 FastEthernet1/0 |
| Ping loss before fault | 0% |
| Failover route | [110/3] via 10.0.13.2 FastEthernet1/1 |
| Failover time (s) | 5.1 |
| Ping loss during fault | 0% |
| Recovery time (s) | 21.7 |
| Ping loss after recovery | 0% |

`R1` printed this routing table during the fault in `network_fac`.

`R1# show ip route ospf`

```text
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       o - ODR, P - periodic downloaded static route, H - NHRP, l - LISP
       a - application route
       + - replicated route, % - next hop override

Gateway of last resort is not set

      2.0.0.0/32 is subnetted, 1 subnets
O        2.2.2.2 [110/3] via 10.0.13.2, 00:00:01, FastEthernet1/1
      3.0.0.0/32 is subnetted, 1 subnets
O        3.3.3.3 [110/2] via 10.0.13.2, 00:09:01, FastEthernet1/1
      4.0.0.0/32 is subnetted, 1 subnets
O IA     4.4.4.4 [110/4] via 10.0.13.2, 00:00:01, FastEthernet1/1
      5.0.0.0/32 is subnetted, 1 subnets
O IA     5.5.5.5 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
      6.0.0.0/32 is subnetted, 1 subnets
O IA     6.6.6.6 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
      7.0.0.0/32 is subnetted, 1 subnets
O IA     7.7.7.7 [110/3] via 10.0.13.2, 00:08:55, FastEthernet1/1
      8.0.0.0/32 is subnetted, 1 subnets
O IA     8.8.8.8 [110/4] via 10.0.13.2, 00:08:55, FastEthernet1/1
      9.0.0.0/32 is subnetted, 1 subnets
O IA     9.9.9.9 [110/4] via 10.0.13.2, 00:08:55, FastEthernet1/1
      10.0.0.0/8 is variably subnetted, 11 subnets, 2 masks
O        10.0.23.0/30 [110/2] via 10.0.13.2, 00:09:01, FastEthernet1/1
O IA     10.0.24.0/30 [110/3] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA     10.0.37.0/30 [110/2] via 10.0.13.2, 00:09:01, FastEthernet1/1
O IA     10.0.45.0/30 [110/4] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA     10.0.46.0/30 [110/4] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA     10.0.56.0/30 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA     10.0.78.0/30 [110/3] via 10.0.13.2, 00:08:55, FastEthernet1/1
O IA     10.0.79.0/30 [110/3] via 10.0.13.2, 00:08:55, FastEthernet1/1
O IA     10.0.89.0/30 [110/4] via 10.0.13.2, 00:08:55, FastEthernet1/1
O     192.168.2.0/24 [110/3] via 10.0.13.2, 00:00:01, FastEthernet1/1
O     192.168.3.0/24 [110/2] via 10.0.13.2, 00:09:01, FastEthernet1/1
O IA  192.168.4.0/24 [110/4] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA  192.168.5.0/24 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA  192.168.6.0/24 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA  192.168.7.0/24 [110/3] via 10.0.13.2, 00:08:55, FastEthernet1/1
O IA  192.168.8.0/24 [110/4] via 10.0.13.2, 00:08:55, FastEthernet1/1
O IA  192.168.9.0/24 [110/4] via 10.0.13.2, 00:08:55, FastEthernet1/1
```

## Cold restart configuration persistence

Each project stopped and started all 18 nodes one at a time and sent no config commands.

| Measurement | Multi-Area OSPF (`network_fac`) |
| --- | --- |
| Nodes stopped and started | 18 of 18 |
| Convergence time (s) | 25.6 |
| Router configs intact | 9 of 9 |
| VPCS configs intact | 9 of 9 |
| Post-restart pings | 3 of 3 with 0% loss |
