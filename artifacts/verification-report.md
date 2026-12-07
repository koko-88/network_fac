# OSPF verification report

The script wrote this report at 2026-12-07T09:01:57+02:00.
GNS3 server `http://localhost:3080` runs version `2.2.61`.
Compute `local` runs on host `127.0.0.1`.

## Executive summary

| Project | Mode | Doctor | Features passed | Checks passed | Result |
| --- | --- | --- | --- | --- | --- |
| `network_fac` | Multi-Area OSPF | pass | 3 of 4 | 137 of 140 | fail |
| `network_fac_single` | Single-Area OSPF | pass | 3 of 4 | 137 of 140 | fail |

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
| `network_fac_single` | GNS3 server reachable | pass |
| `network_fac_single` | compute local connected | pass |
| `network_fac_single` | dynamips c7200 template matches the image, RAM, and slots | pass |
| `network_fac_single` | network_fac_single opened | pass |
| `network_fac_single` | exactly the 18 expected nodes exist on compute local | pass |
| `network_fac_single` | R1 to R9 run c7200 with 512 MB RAM and slots C7200-IO-FE, PA-2FE-TX, PA-2FE-TX | pass |
| `network_fac_single` | all 18 nodes started | pass |
| `network_fac_single` | exactly the 20 expected links exist | pass |
| `network_fac_single` | no link is suspended or filtered | pass |
| `network_fac_single` | no two nodes closer than 80px | pass |
| `network_fac_single` | all 9 routers report the expected router ID | pass |
| `network_fac_single` | 22 OSPF neighbor entries are FULL/- and all 9 routers installed the 8 remote LAN routes | pass |

## Multi-Area OSPF control plane (network_fac)

`ospf-routing` passed 64 of 64 checks on `R1` to `R9`. `R2` is an ABR.

`R2# show ip ospf neighbor`

```text
Neighbor ID     Pri   State           Dead Time   Address         Interface
3.3.3.3           0   FULL/  -        00:00:34    10.0.23.2       FastEthernet1/1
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
O        1.1.1.1 [110/2] via 10.0.12.1, 00:01:43, FastEthernet1/0
      3.0.0.0/32 is subnetted, 1 subnets
O        3.3.3.3 [110/2] via 10.0.23.2, 00:11:44, FastEthernet1/1
      4.0.0.0/32 is subnetted, 1 subnets
O        4.4.4.4 [110/2] via 10.0.24.2, 00:11:44, FastEthernet2/0
      5.0.0.0/32 is subnetted, 1 subnets
O        5.5.5.5 [110/3] via 10.0.24.2, 00:11:29, FastEthernet2/0
      6.0.0.0/32 is subnetted, 1 subnets
O        6.6.6.6 [110/3] via 10.0.24.2, 00:11:29, FastEthernet2/0
      7.0.0.0/32 is subnetted, 1 subnets
O IA     7.7.7.7 [110/3] via 10.0.23.2, 00:11:39, FastEthernet1/1
      8.0.0.0/32 is subnetted, 1 subnets
O IA     8.8.8.8 [110/4] via 10.0.23.2, 00:11:29, FastEthernet1/1
      9.0.0.0/32 is subnetted, 1 subnets
O IA     9.9.9.9 [110/4] via 10.0.23.2, 00:11:29, FastEthernet1/1
      10.0.0.0/8 is variably subnetted, 14 subnets, 2 masks
O        10.0.13.0/30 [110/2] via 10.0.23.2, 00:11:44, FastEthernet1/1
                      [110/2] via 10.0.12.1, 00:01:43, FastEthernet1/0
O IA     10.0.37.0/30 [110/2] via 10.0.23.2, 00:11:44, FastEthernet1/1
O        10.0.45.0/30 [110/2] via 10.0.24.2, 00:11:44, FastEthernet2/0
O        10.0.46.0/30 [110/2] via 10.0.24.2, 00:11:44, FastEthernet2/0
O        10.0.56.0/30 [110/3] via 10.0.24.2, 00:11:29, FastEthernet2/0
O IA     10.0.78.0/30 [110/3] via 10.0.23.2, 00:11:39, FastEthernet1/1
O IA     10.0.79.0/30 [110/3] via 10.0.23.2, 00:11:39, FastEthernet1/1
O IA     10.0.89.0/30 [110/4] via 10.0.23.2, 00:11:29, FastEthernet1/1
O     192.168.1.0/24 [110/2] via 10.0.12.1, 00:01:43, FastEthernet1/0
O     192.168.3.0/24 [110/2] via 10.0.23.2, 00:11:44, FastEthernet1/1
O     192.168.4.0/24 [110/2] via 10.0.24.2, 00:11:44, FastEthernet2/0
O     192.168.5.0/24 [110/3] via 10.0.24.2, 00:11:29, FastEthernet2/0
O     192.168.6.0/24 [110/3] via 10.0.24.2, 00:11:29, FastEthernet2/0
O IA  192.168.7.0/24 [110/3] via 10.0.23.2, 00:11:39, FastEthernet1/1
O IA  192.168.8.0/24 [110/4] via 10.0.23.2, 00:11:29, FastEthernet1/1
O IA  192.168.9.0/24 [110/4] via 10.0.23.2, 00:11:29, FastEthernet1/1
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
    5.5.5.5              110      00:11:29
    6.6.6.6              110      00:11:29
    4.4.4.4              110      00:11:44
    1.1.1.1              110      00:01:43
    3.3.3.3              110      00:11:29
  Distance: (default is 110)
```

`R2# show ip ospf database`

```text
OSPF Router with ID (2.2.2.2) (Process ID 1)

		Router Link States (Area 0)

Link ID         ADV Router      Age         Seq#       Checksum Link count
1.1.1.1         1.1.1.1         110         0x80000005 0x00BA41 6
2.2.2.2         2.2.2.2         109         0x80000006 0x0039A2 6
3.3.3.3         3.3.3.3         708         0x80000003 0x005082 6

		Summary Net Link States (Area 0)

Link ID         ADV Router      Age         Seq#       Checksum
4.4.4.4         2.2.2.2         704         0x80000001 0x00A87A
5.5.5.5         2.2.2.2         689         0x80000001 0x008499
6.6.6.6         2.2.2.2         689         0x80000001 0x0056C3
7.7.7.7         3.3.3.3         701         0x80000001 0x00FF13
8.8.8.8         3.3.3.3         699         0x80000001 0x00DB32
9.9.9.9         3.3.3.3         699         0x80000001 0x00AD5C
10.0.24.0       2.2.2.2         709         0x80000001 0x00B95B
10.0.37.0       3.3.3.3         709         0x80000001 0x000CF7
10.0.45.0       2.2.2.2         704         0x80000001 0x00DB23
10.0.46.0       2.2.2.2         704         0x80000001 0x00D02D
10.0.56.0       2.2.2.2         689         0x80000001 0x006C86
10.0.78.0       3.3.3.3         701         0x80000001 0x005188
10.0.79.0       3.3.3.3         701         0x80000001 0x004692
10.0.89.0       3.3.3.3         699         0x80000001 0x00E1EB
192.168.4.0     2.2.2.2         704         0x80000001 0x008342
192.168.5.0     2.2.2.2         689         0x80000001 0x008241
192.168.6.0     2.2.2.2         689         0x80000001 0x00774B
192.168.7.0     3.3.3.3         701         0x80000001 0x00447A
192.168.8.0     3.3.3.3         699         0x80000001 0x004379
192.168.9.0     3.3.3.3         699         0x80000001 0x003883

		Router Link States (Area 1)

Link ID         ADV Router      Age         Seq#       Checksum Link count
2.2.2.2         2.2.2.2         709         0x80000002 0x007B43 2
4.4.4.4         4.4.4.4         705         0x80000003 0x003D91 8
5.5.5.5         5.5.5.5         703         0x80000003 0x009C7F 6
6.6.6.6         6.6.6.6         701         0x80000003 0x00AD62 6

		Summary Net Link States (Area 1)

Link ID         ADV Router      Age         Seq#       Checksum
1.1.1.1         2.2.2.2         103         0x80000003 0x002FFD
2.2.2.2         2.2.2.2         709         0x80000001 0x00FA31
3.3.3.3         2.2.2.2         704         0x80000002 0x00D451
7.7.7.7         2.2.2.2         699         0x80000001 0x0028ED
8.8.8.8         2.2.2.2         689         0x80000001 0x00040D
9.9.9.9         2.2.2.2         689         0x80000001 0x00D537
10.0.12.0       2.2.2.2         113         0x80000001 0x003EE2
10.0.13.0       2.2.2.2         709         0x80000001 0x003DE1
10.0.23.0       2.2.2.2         709         0x80000001 0x00C451
10.0.37.0       2.2.2.2         704         0x80000001 0x0034D2
10.0.78.0       2.2.2.2         699         0x80000001 0x007963
10.0.79.0       2.2.2.2         699         0x80000001 0x006E6D
10.0.89.0       2.2.2.2         689         0x80000001 0x000AC6
192.168.1.0     2.2.2.2         103         0x80000003 0x00A026
192.168.2.0     2.2.2.2         709         0x80000001 0x008F39
192.168.3.0     2.2.2.2         704         0x80000002 0x008C39
192.168.7.0     2.2.2.2         699         0x80000001 0x006C55
192.168.8.0     2.2.2.2         689         0x80000001 0x006B54
192.168.9.0     2.2.2.2         689         0x80000001 0x00605E
```

## Single-Area OSPF control plane (network_fac_single)

`ospf-routing` passed 64 of 64 checks on `R1` to `R9`. `R2` is an internal router.

`R2# show ip ospf neighbor`

```text
Neighbor ID     Pri   State           Dead Time   Address         Interface
4.4.4.4           0   FULL/  -        00:00:32    10.0.24.2       FastEthernet2/0
3.3.3.3           0   FULL/  -        00:00:37    10.0.23.2       FastEthernet1/1
1.1.1.1           0   FULL/  -        00:00:31    10.0.12.1       FastEthernet1/0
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
O        1.1.1.1 [110/2] via 10.0.12.1, 00:07:10, FastEthernet1/0
      3.0.0.0/32 is subnetted, 1 subnets
O        3.3.3.3 [110/2] via 10.0.23.2, 00:12:39, FastEthernet1/1
      4.0.0.0/32 is subnetted, 1 subnets
O        4.4.4.4 [110/2] via 10.0.24.2, 00:12:39, FastEthernet2/0
      5.0.0.0/32 is subnetted, 1 subnets
O        5.5.5.5 [110/3] via 10.0.24.2, 00:12:29, FastEthernet2/0
      6.0.0.0/32 is subnetted, 1 subnets
O        6.6.6.6 [110/3] via 10.0.24.2, 00:12:29, FastEthernet2/0
      7.0.0.0/32 is subnetted, 1 subnets
O        7.7.7.7 [110/3] via 10.0.23.2, 00:12:39, FastEthernet1/1
      8.0.0.0/32 is subnetted, 1 subnets
O        8.8.8.8 [110/4] via 10.0.23.2, 00:12:19, FastEthernet1/1
      9.0.0.0/32 is subnetted, 1 subnets
O        9.9.9.9 [110/4] via 10.0.23.2, 00:12:29, FastEthernet1/1
      10.0.0.0/8 is variably subnetted, 14 subnets, 2 masks
O        10.0.13.0/30 [110/2] via 10.0.23.2, 00:12:39, FastEthernet1/1
                      [110/2] via 10.0.12.1, 00:07:10, FastEthernet1/0
O        10.0.37.0/30 [110/2] via 10.0.23.2, 00:12:39, FastEthernet1/1
O        10.0.45.0/30 [110/2] via 10.0.24.2, 00:12:39, FastEthernet2/0
O        10.0.46.0/30 [110/2] via 10.0.24.2, 00:12:39, FastEthernet2/0
O        10.0.56.0/30 [110/3] via 10.0.24.2, 00:12:29, FastEthernet2/0
O        10.0.78.0/30 [110/3] via 10.0.23.2, 00:12:39, FastEthernet1/1
O        10.0.79.0/30 [110/3] via 10.0.23.2, 00:12:39, FastEthernet1/1
O        10.0.89.0/30 [110/4] via 10.0.23.2, 00:12:19, FastEthernet1/1
O     192.168.1.0/24 [110/2] via 10.0.12.1, 00:07:10, FastEthernet1/0
O     192.168.3.0/24 [110/2] via 10.0.23.2, 00:12:39, FastEthernet1/1
O     192.168.4.0/24 [110/2] via 10.0.24.2, 00:12:39, FastEthernet2/0
O     192.168.5.0/24 [110/3] via 10.0.24.2, 00:12:29, FastEthernet2/0
O     192.168.6.0/24 [110/3] via 10.0.24.2, 00:12:29, FastEthernet2/0
O     192.168.7.0/24 [110/3] via 10.0.23.2, 00:12:39, FastEthernet1/1
O     192.168.8.0/24 [110/4] via 10.0.23.2, 00:12:19, FastEthernet1/1
O     192.168.9.0/24 [110/4] via 10.0.23.2, 00:12:29, FastEthernet1/1
```

`R2# show ip ospf interface brief`

```text
Interface    PID   Area            IP Address/Mask    Cost  State Nbrs F/C
Lo0          1     0               2.2.2.2/32         1     LOOP  0/0
Fa0/0        1     0               192.168.2.1/24     1     DR    0/0
Fa2/0        1     0               10.0.24.1/30       1     P2P   1/1
Fa1/1        1     0               10.0.23.1/30       1     P2P   1/1
Fa1/0        1     0               10.0.12.2/30       1     P2P   1/1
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
  Number of areas in this router is 1. 1 normal 0 stub 0 nssa
  Maximum path: 4
  Routing for Networks:
    2.2.2.2 0.0.0.0 area 0
    10.0.12.0 0.0.0.3 area 0
    10.0.23.0 0.0.0.3 area 0
    10.0.24.0 0.0.0.3 area 0
    192.168.2.0 0.0.0.255 area 0
  Passive Interface(s):
    FastEthernet0/0
  Routing Information Sources:
    Gateway         Distance      Last Update
    8.8.8.8              110      00:12:18
    5.5.5.5              110      00:12:28
    6.6.6.6              110      00:12:28
    9.9.9.9              110      00:12:28
    1.1.1.1              110      00:07:09
    3.3.3.3              110      00:12:38
    4.4.4.4              110      00:12:38
    7.7.7.7              110      00:12:38
  Distance: (default is 110)
```

`R2# show ip ospf database`

```text
OSPF Router with ID (2.2.2.2) (Process ID 1)

		Router Link States (Area 0)

Link ID         ADV Router      Age         Seq#       Checksum Link count
1.1.1.1         1.1.1.1         436         0x80000005 0x00BA41 6
2.2.2.2         2.2.2.2         435         0x80000006 0x00A8C1 8
3.3.3.3         3.3.3.3         762         0x80000003 0x005DDD 8
4.4.4.4         4.4.4.4         760         0x80000003 0x003D91 8
5.5.5.5         5.5.5.5         757         0x80000003 0x009C7F 6
6.6.6.6         6.6.6.6         756         0x80000003 0x00AD62 6
7.7.7.7         7.7.7.7         755         0x80000003 0x00F3F8 8
8.8.8.8         8.8.8.8         753         0x80000003 0x00FC5B 6
9.9.9.9         9.9.9.9         751         0x80000003 0x000E3E 6
```

## Multi-Area and Single-Area comparison on R2

The script read each value from the `R2` console of the project in its column.

| Measurement | Multi-Area OSPF (`network_fac`) | Single-Area OSPF (`network_fac_single`) |
| --- | --- | --- |
| Attached areas | 2 | 1 |
| ABR role | yes | no |
| Area 0.0.0.0 Router LSAs | 3 | 9 |
| Summary Net LSAs in Area 0.0.0.0 | 20 | 0 |
| Inter-area O IA routes | 10 | 0 |
| Cost to 192.168.9.0/24 | 4 | 4 |

## End-to-end LAN reachability

Each project pinged 36 distinct LAN pairs with 3 packets per pair.

| Measurement | Multi-Area OSPF (`network_fac`) | Single-Area OSPF (`network_fac_single`) |
| --- | --- | --- |
| VPCS IP checks | 9 of 9 | 9 of 9 |
| LAN pairs tested | 36 | 36 |
| Packets sent | 108 | 108 |
| Packets received | 102 | 102 |
| Packet loss | 6% | 6% |

These sample pings ran in `network_fac`.

`PC1> ping 192.168.9.2 -c 3`

```text
192.168.9.2 icmp_seq=1 timeout
192.168.9.2 icmp_seq=2 timeout
84 bytes from 192.168.9.2 icmp_seq=3 ttl=60 time=65.998 ms
```

`PC4> ping 192.168.9.2 -c 3`

```text
84 bytes from 192.168.9.2 icmp_seq=1 ttl=59 time=104.008 ms
84 bytes from 192.168.9.2 icmp_seq=2 ttl=59 time=100.396 ms
84 bytes from 192.168.9.2 icmp_seq=3 ttl=59 time=97.732 ms
```

These sample pings ran in `network_fac_single`.

`PC1> ping 192.168.9.2 -c 3`

```text
192.168.9.2 icmp_seq=1 timeout
192.168.9.2 icmp_seq=2 timeout
84 bytes from 192.168.9.2 icmp_seq=3 ttl=60 time=80.590 ms
```

`PC4> ping 192.168.9.2 -c 3`

```text
84 bytes from 192.168.9.2 icmp_seq=1 ttl=59 time=108.491 ms
84 bytes from 192.168.9.2 icmp_seq=2 ttl=59 time=102.435 ms
84 bytes from 192.168.9.2 icmp_seq=3 ttl=59 time=104.242 ms
```

## Link failure convergence and recovery

Each project shut down `FastEthernet1/0` on `R1` and `FastEthernet1/0` on `R2`, and then brought both ports back up.

| Measurement | Multi-Area OSPF (`network_fac`) | Single-Area OSPF (`network_fac_single`) |
| --- | --- | --- |
| Baseline route | [110/2] via 10.0.12.2 FastEthernet1/0 | [110/2] via 10.0.12.2 FastEthernet1/0 |
| Ping loss before fault | 0% | 0% |
| Failover route | [110/3] via 10.0.13.2 FastEthernet1/1 | [110/3] via 10.0.13.2 FastEthernet1/1 |
| Failover time (s) | 5.5 | 5.3 |
| Ping loss during fault | 0% | 0% |
| Recovery time (s) | 20.9 | 18.7 |
| Ping loss after recovery | 0% | 0% |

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
O        3.3.3.3 [110/2] via 10.0.13.2, 00:14:19, FastEthernet1/1
      4.0.0.0/32 is subnetted, 1 subnets
O IA     4.4.4.4 [110/4] via 10.0.13.2, 00:00:01, FastEthernet1/1
      5.0.0.0/32 is subnetted, 1 subnets
O IA     5.5.5.5 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
      6.0.0.0/32 is subnetted, 1 subnets
O IA     6.6.6.6 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
      7.0.0.0/32 is subnetted, 1 subnets
O IA     7.7.7.7 [110/3] via 10.0.13.2, 00:14:14, FastEthernet1/1
      8.0.0.0/32 is subnetted, 1 subnets
O IA     8.8.8.8 [110/4] via 10.0.13.2, 00:14:12, FastEthernet1/1
      9.0.0.0/32 is subnetted, 1 subnets
O IA     9.9.9.9 [110/4] via 10.0.13.2, 00:14:12, FastEthernet1/1
      10.0.0.0/8 is variably subnetted, 11 subnets, 2 masks
O        10.0.23.0/30 [110/2] via 10.0.13.2, 00:14:19, FastEthernet1/1
O IA     10.0.24.0/30 [110/3] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA     10.0.37.0/30 [110/2] via 10.0.13.2, 00:14:19, FastEthernet1/1
O IA     10.0.45.0/30 [110/4] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA     10.0.46.0/30 [110/4] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA     10.0.56.0/30 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA     10.0.78.0/30 [110/3] via 10.0.13.2, 00:14:14, FastEthernet1/1
O IA     10.0.79.0/30 [110/3] via 10.0.13.2, 00:14:14, FastEthernet1/1
O IA     10.0.89.0/30 [110/4] via 10.0.13.2, 00:14:12, FastEthernet1/1
O     192.168.2.0/24 [110/3] via 10.0.13.2, 00:00:01, FastEthernet1/1
O     192.168.3.0/24 [110/2] via 10.0.13.2, 00:14:19, FastEthernet1/1
O IA  192.168.4.0/24 [110/4] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA  192.168.5.0/24 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA  192.168.6.0/24 [110/5] via 10.0.13.2, 00:00:01, FastEthernet1/1
O IA  192.168.7.0/24 [110/3] via 10.0.13.2, 00:14:14, FastEthernet1/1
O IA  192.168.8.0/24 [110/4] via 10.0.13.2, 00:14:12, FastEthernet1/1
O IA  192.168.9.0/24 [110/4] via 10.0.13.2, 00:14:12, FastEthernet1/1
```

`R1` printed this routing table during the fault in `network_fac_single`.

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
O        2.2.2.2 [110/3] via 10.0.13.2, 00:00:00, FastEthernet1/1
      3.0.0.0/32 is subnetted, 1 subnets
O        3.3.3.3 [110/2] via 10.0.13.2, 00:15:13, FastEthernet1/1
      4.0.0.0/32 is subnetted, 1 subnets
O        4.4.4.4 [110/4] via 10.0.13.2, 00:00:00, FastEthernet1/1
      5.0.0.0/32 is subnetted, 1 subnets
O        5.5.5.5 [110/5] via 10.0.13.2, 00:00:00, FastEthernet1/1
      6.0.0.0/32 is subnetted, 1 subnets
O        6.6.6.6 [110/5] via 10.0.13.2, 00:00:00, FastEthernet1/1
      7.0.0.0/32 is subnetted, 1 subnets
O        7.7.7.7 [110/3] via 10.0.13.2, 00:15:03, FastEthernet1/1
      8.0.0.0/32 is subnetted, 1 subnets
O        8.8.8.8 [110/4] via 10.0.13.2, 00:14:53, FastEthernet1/1
      9.0.0.0/32 is subnetted, 1 subnets
O        9.9.9.9 [110/4] via 10.0.13.2, 00:15:03, FastEthernet1/1
      10.0.0.0/8 is variably subnetted, 11 subnets, 2 masks
O        10.0.23.0/30 [110/2] via 10.0.13.2, 00:15:13, FastEthernet1/1
O        10.0.24.0/30 [110/3] via 10.0.13.2, 00:00:00, FastEthernet1/1
O        10.0.37.0/30 [110/2] via 10.0.13.2, 00:15:13, FastEthernet1/1
O        10.0.45.0/30 [110/4] via 10.0.13.2, 00:00:00, FastEthernet1/1
O        10.0.46.0/30 [110/4] via 10.0.13.2, 00:00:00, FastEthernet1/1
O        10.0.56.0/30 [110/5] via 10.0.13.2, 00:00:00, FastEthernet1/1
O        10.0.78.0/30 [110/3] via 10.0.13.2, 00:15:03, FastEthernet1/1
O        10.0.79.0/30 [110/3] via 10.0.13.2, 00:15:03, FastEthernet1/1
O        10.0.89.0/30 [110/4] via 10.0.13.2, 00:14:53, FastEthernet1/1
O     192.168.2.0/24 [110/3] via 10.0.13.2, 00:00:00, FastEthernet1/1
O     192.168.3.0/24 [110/2] via 10.0.13.2, 00:15:13, FastEthernet1/1
O     192.168.4.0/24 [110/4] via 10.0.13.2, 00:00:00, FastEthernet1/1
O     192.168.5.0/24 [110/5] via 10.0.13.2, 00:00:00, FastEthernet1/1
O     192.168.6.0/24 [110/5] via 10.0.13.2, 00:00:00, FastEthernet1/1
O     192.168.7.0/24 [110/3] via 10.0.13.2, 00:15:03, FastEthernet1/1
O     192.168.8.0/24 [110/4] via 10.0.13.2, 00:14:53, FastEthernet1/1
O     192.168.9.0/24 [110/4] via 10.0.13.2, 00:15:03, FastEthernet1/1
```

## Cold restart configuration persistence

Each project stopped and started all 18 nodes one at a time and sent no config commands.

| Measurement | Multi-Area OSPF (`network_fac`) | Single-Area OSPF (`network_fac_single`) |
| --- | --- | --- |
| Nodes stopped and started | 18 of 18 | 18 of 18 |
| Convergence time (s) | 11.5 | 18.8 |
| Router configs intact | 9 of 9 | 9 of 9 |
| VPCS configs intact | 9 of 9 | 9 of 9 |
| Post-restart pings | 3 of 3 with 0% loss | 3 of 3 with 0% loss |

## Failed checks

Each row names one failed check and the state the script observed.

| Project | Feature | Check | Detail |
| --- | --- | --- | --- |
| `network_fac` | lan-reachability | PC1 ping 192.168.2.2 has 0% loss | {"received": 1, "sent": 3, "loss_percent": 67} |
| `network_fac` | lan-reachability | PC1 ping 192.168.4.2 has 0% loss | {"received": 1, "sent": 3, "loss_percent": 67} |
| `network_fac` | lan-reachability | PC1 ping 192.168.9.2 has 0% loss | {"received": 1, "sent": 3, "loss_percent": 67} |
| `network_fac_single` | lan-reachability | PC1 ping 192.168.2.2 has 0% loss | {"received": 1, "sent": 3, "loss_percent": 67} |
| `network_fac_single` | lan-reachability | PC1 ping 192.168.4.2 has 0% loss | {"received": 1, "sent": 3, "loss_percent": 67} |
| `network_fac_single` | lan-reachability | PC1 ping 192.168.9.2 has 0% loss | {"received": 1, "sent": 3, "loss_percent": 67} |
