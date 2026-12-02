# OSPF verification report

The script wrote this report at 2026-12-01T18:56:19+02:00.
GNS3 server `http://localhost:3080` runs version `2.2.61`.
Compute `vm` runs on host `192.168.56.101`.

## Executive summary

| Project | Mode | Doctor | Features passed | Checks passed | Result |
| --- | --- | --- | --- | --- | --- |
| `network_fac` | Multi-Area OSPF | pass | 4 of 4 | 158 of 158 | pass |
| `network_fac_single` | Single-Area OSPF | pass | 4 of 4 | 158 of 158 | pass |

## Topology and health check

`doctor` ran these read-only checks before the script drove each project.

| Project | Check | Result |
| --- | --- | --- |
| `network_fac` | GNS3 server reachable | pass |
| `network_fac` | compute vm connected | pass |
| `network_fac` | network_fac opened | pass |
| `network_fac` | exactly the 18 expected nodes exist on compute vm | pass |
| `network_fac` | all 18 nodes started | pass |
| `network_fac` | exactly the 20 expected links exist | pass |
| `network_fac` | no link is suspended or filtered | pass |
| `network_fac` | no two nodes closer than 80px | pass |
| `network_fac` | all 9 routers report the expected router ID | pass |
| `network_fac` | 22 OSPF neighbor entries are Full/- and all 9 routers installed 9 LAN routes | pass |
| `network_fac_single` | GNS3 server reachable | pass |
| `network_fac_single` | compute vm connected | pass |
| `network_fac_single` | network_fac_single opened | pass |
| `network_fac_single` | exactly the 18 expected nodes exist on compute vm | pass |
| `network_fac_single` | all 18 nodes started | pass |
| `network_fac_single` | exactly the 20 expected links exist | pass |
| `network_fac_single` | no link is suspended or filtered | pass |
| `network_fac_single` | no two nodes closer than 80px | pass |
| `network_fac_single` | all 9 routers report the expected router ID | pass |
| `network_fac_single` | 22 OSPF neighbor entries are Full/- and all 9 routers installed 9 LAN routes | pass |

## Multi-Area OSPF control plane (network_fac)

`ospf-routing` passed 82 of 82 checks on `R1` to `R9`. `R2` is an ABR.

`R2# show ip ospf`

```text
OSPF Routing Process, Router ID: 2.2.2.2
 Supports only single TOS (TOS0) routes
 This implementation conforms to RFC2328
 RFC1583Compatibility flag is disabled
 OpaqueCapability flag is disabled
 Initial SPF scheduling delay 0 millisec(s)
 Minimum hold time between consecutive SPFs 50 millisec(s)
 Maximum hold time between consecutive SPFs 5000 millisec(s)
 Hold time multiplier is currently 1
 SPF algorithm last executed 7m19s ago
 Last SPF duration 110 usecs
 SPF timer is inactive
 LSA minimum interval 5000 msecs
 LSA minimum arrival 1000 msecs
 Write Multiplier set to 20 
 Refresh timer 10 secs
 Maximum multiple paths(ECMP) supported 256
 Administrative distance 110
 This router is an ABR, ABR type is: Alternative Cisco
 Number of external LSA 0. Checksum Sum 0x00000000
 Number of opaque AS LSA 0. Checksum Sum 0x00000000
 Number of areas attached to this router: 2
 Area ID: 0.0.0.0 (Backbone)
   Number of interfaces in this area: Total: 4, Active: 4
   Number of fully adjacent neighbors in this area: 2
   Area has no authentication
   SPF algorithm executed 17 times
   Number of LSA 23
   Number of router LSA 3. Checksum Sum 0x00014d2f
   Number of network LSA 0. Checksum Sum 0x00000000
   Number of summary LSA 20. Checksum Sum 0x0009e0b6
   Number of ASBR summary LSA 0. Checksum Sum 0x00000000
   Number of NSSA LSA 0. Checksum Sum 0x00000000
   Number of opaque link LSA 0. Checksum Sum 0x00000000
   Number of opaque area LSA 0. Checksum Sum 0x00000000

 Area ID: 0.0.0.1
   Shortcutting mode: Default, S-bit consensus: no
   Number of interfaces in this area: Total: 1, Active: 1
   Number of fully adjacent neighbors in this area: 1
   Area has no authentication
   Number of full virtual adjacencies going through this area: 0
   SPF algorithm executed 16 times
   Number of LSA 23
   Number of router LSA 4. Checksum Sum 0x0001552c
   Number of network LSA 0. Checksum Sum 0x00000000
   Number of summary LSA 19. Checksum Sum 0x0009ba5c
   Number of ASBR summary LSA 0. Checksum Sum 0x00000000
   Number of NSSA LSA 0. Checksum Sum 0x00000000
   Number of opaque link LSA 0. Checksum Sum 0x00000000
   Number of opaque area LSA 0. Checksum Sum 0x00000000
```

`R2# show ip ospf neighbor`

```text
Neighbor ID     Pri State           Up Time         Dead Time Address         Interface                        RXmtL RqstL DBsmL
1.1.1.1           1 Full/-          7m47s             31.937s 10.0.12.1       eth1:10.0.12.2                       0     0     0
3.3.3.3           1 Full/-          7m43s             31.941s 10.0.23.2       eth2:10.0.23.1                       0     0     0
4.4.4.4           1 Full/-          7m43s             31.882s 10.0.24.2       eth3:10.0.24.1                       0     0     0
```

`R2# show ip ospf database`

```text
OSPF Router with ID (2.2.2.2)

                Router Link States (Area 0.0.0.0)

Link ID         ADV Router      Age  Seq#       CkSum  Link count
1.1.1.1        1.1.1.1          438 0x80000007 0x6b82 6
2.2.2.2        2.2.2.2          433 0x80000008 0x2ca1 6
3.3.3.3        3.3.3.3          432 0x80000008 0xb50c 6

                Summary Link States (Area 0.0.0.0)

Link ID         ADV Router      Age  Seq#       CkSum  Route
4.4.4.4        2.2.2.2          458 0x80000001 0xda60 4.4.4.4/32
5.5.5.5        2.2.2.2          451 0x80000001 0x111c 5.5.5.5/32
6.6.6.6        2.2.2.2          444 0x80000001 0xe246 6.6.6.6/32
7.7.7.7        3.3.3.3          447 0x80000001 0x32f8 7.7.7.7/32
8.8.8.8        3.3.3.3          440 0x80000001 0x68b4 8.8.8.8/32
9.9.9.9        3.3.3.3          442 0x80000001 0x3ade 9.9.9.9/32
10.0.24.0      2.2.2.2          473 0x80000001 0xf536 10.0.24.0/30
10.0.37.0      3.3.3.3          471 0x80000001 0x48d2 10.0.37.0/30
10.0.45.0      2.2.2.2          458 0x80000001 0x729a 10.0.45.0/30
10.0.46.0      2.2.2.2          458 0x80000001 0x67a4 10.0.46.0/30
10.0.56.0      2.2.2.2          451 0x80000001 0x5d9a 10.0.56.0/30
10.0.78.0      3.3.3.3          447 0x80000001 0xe7ff 10.0.78.0/30
10.0.79.0      3.3.3.3          447 0x80000001 0xdc0a 10.0.79.0/30
10.0.89.0      3.3.3.3          442 0x80000001 0xd2ff 10.0.89.0/30
192.168.4.0    2.2.2.2          458 0x80000001 0x1ab9 192.168.4.0/24
192.168.5.0    2.2.2.2          451 0x80000001 0x7355 192.168.5.0/24
192.168.6.0    2.2.2.2          444 0x80000001 0x685f 192.168.6.0/24
192.168.7.0    3.3.3.3          447 0x80000001 0xdaf1 192.168.7.0/24
192.168.8.0    3.3.3.3          440 0x80000001 0x348d 192.168.8.0/24
192.168.9.0    3.3.3.3          442 0x80000001 0x2997 192.168.9.0/24

                Router Link States (Area 0.0.0.1)

Link ID         ADV Router      Age  Seq#       CkSum  Link count
2.2.2.2        2.2.2.2          463 0x80000003 0x0dbe 2
4.4.4.4        4.4.4.4          427 0x80000009 0x2585 8
5.5.5.5        5.5.5.5          425 0x80000007 0xe229 6
6.6.6.6        6.6.6.6          421 0x80000007 0x3fc0 6

                Summary Link States (Area 0.0.0.1)

Link ID         ADV Router      Age  Seq#       CkSum  Route
1.1.1.1        2.2.2.2          462 0x80000001 0x65e1 1.1.1.1/32
2.2.2.2        2.2.2.2          473 0x80000001 0xd27a 2.2.2.2/32
3.3.3.3        2.2.2.2          458 0x80000002 0x0737 3.3.3.3/32
7.7.7.7        2.2.2.2          445 0x80000001 0xb470 7.7.7.7/32
8.8.8.8        2.2.2.2          439 0x80000001 0xea2c 8.8.8.8/32
9.9.9.9        2.2.2.2          441 0x80000001 0xbc56 9.9.9.9/32
10.0.12.0      2.2.2.2          473 0x80000001 0x7abd 10.0.12.0/30
10.0.13.0      2.2.2.2          462 0x80000001 0xd359 10.0.13.0/30
10.0.23.0      2.2.2.2          473 0x80000001 0x012c 10.0.23.0/30
10.0.37.0      2.2.2.2          458 0x80000002 0xc84b 10.0.37.0/30
10.0.78.0      2.2.2.2          445 0x80000001 0x6a77 10.0.78.0/30
10.0.79.0      2.2.2.2          445 0x80000001 0x5f81 10.0.79.0/30
10.0.89.0      2.2.2.2          441 0x80000001 0x5577 10.0.89.0/30
192.168.1.0    2.2.2.2          462 0x80000001 0x3b9b 192.168.1.0/24
192.168.2.0    2.2.2.2          473 0x80000001 0xcb14 192.168.2.0/24
192.168.3.0    2.2.2.2          458 0x80000002 0x23b0 192.168.3.0/24
192.168.7.0    2.2.2.2          445 0x80000001 0x5d69 192.168.7.0/24
192.168.8.0    2.2.2.2          439 0x80000001 0xb605 192.168.8.0/24
192.168.9.0    2.2.2.2          441 0x80000001 0xab0f 192.168.9.0/24
```

`R2# show ip ospf route`

```text
============ OSPF network routing table ============
N    1.1.1.1/32            [10] area: 0.0.0.0
                           via 10.0.12.1, eth1
N    2.2.2.2/32            [0] area: 0.0.0.0
                           directly attached to lo
N    3.3.3.3/32            [10] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    4.4.4.4/32            [10] area: 0.0.0.1
                           via 10.0.24.2, eth3
N    5.5.5.5/32            [20] area: 0.0.0.1
                           via 10.0.24.2, eth3
N    6.6.6.6/32            [20] area: 0.0.0.1
                           via 10.0.24.2, eth3
N IA 7.7.7.7/32            [20] area: 0.0.0.0
                           via 10.0.23.2, eth2
N IA 8.8.8.8/32            [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N IA 9.9.9.9/32            [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    10.0.12.0/30          [10] area: 0.0.0.0
                           directly attached to eth1
N    10.0.13.0/30          [20] area: 0.0.0.0
                           via 10.0.23.2, eth2
                           via 10.0.12.1, eth1
N    10.0.23.0/30          [10] area: 0.0.0.0
                           directly attached to eth2
N    10.0.24.0/30          [10] area: 0.0.0.1
                           directly attached to eth3
N IA 10.0.37.0/30          [20] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    10.0.45.0/30          [20] area: 0.0.0.1
                           via 10.0.24.2, eth3
N    10.0.46.0/30          [20] area: 0.0.0.1
                           via 10.0.24.2, eth3
N    10.0.56.0/30          [30] area: 0.0.0.1
                           via 10.0.24.2, eth3
N IA 10.0.78.0/30          [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N IA 10.0.79.0/30          [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N IA 10.0.89.0/30          [40] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    192.168.1.0/24        [20] area: 0.0.0.0
                           via 10.0.12.1, eth1
N    192.168.2.0/24        [10] area: 0.0.0.0
                           directly attached to eth0
N    192.168.3.0/24        [20] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    192.168.4.0/24        [20] area: 0.0.0.1
                           via 10.0.24.2, eth3
N    192.168.5.0/24        [30] area: 0.0.0.1
                           via 10.0.24.2, eth3
N    192.168.6.0/24        [30] area: 0.0.0.1
                           via 10.0.24.2, eth3
N IA 192.168.7.0/24        [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N IA 192.168.8.0/24        [40] area: 0.0.0.0
                           via 10.0.23.2, eth2
N IA 192.168.9.0/24        [40] area: 0.0.0.0
                           via 10.0.23.2, eth2

============ OSPF router routing table =============
R    3.3.3.3               [10] area: 0.0.0.0, ABR
                           via 10.0.23.2, eth2

============ OSPF external routing table ===========
```

## Single-Area OSPF control plane (network_fac_single)

`ospf-routing` passed 82 of 82 checks on `R1` to `R9`. `R2` is an internal router.

`R2# show ip ospf`

```text
OSPF Routing Process, Router ID: 2.2.2.2
 Supports only single TOS (TOS0) routes
 This implementation conforms to RFC2328
 RFC1583Compatibility flag is disabled
 OpaqueCapability flag is disabled
 Initial SPF scheduling delay 0 millisec(s)
 Minimum hold time between consecutive SPFs 50 millisec(s)
 Maximum hold time between consecutive SPFs 5000 millisec(s)
 Hold time multiplier is currently 1
 SPF algorithm last executed 1m49s ago
 Last SPF duration 107 usecs
 SPF timer is inactive
 LSA minimum interval 5000 msecs
 LSA minimum arrival 1000 msecs
 Write Multiplier set to 20 
 Refresh timer 10 secs
 Maximum multiple paths(ECMP) supported 256
 Administrative distance 110
 Number of external LSA 0. Checksum Sum 0x00000000
 Number of opaque AS LSA 0. Checksum Sum 0x00000000
 Number of areas attached to this router: 1
 Area ID: 0.0.0.0 (Backbone)
   Number of interfaces in this area: Total: 5, Active: 5
   Number of fully adjacent neighbors in this area: 3
   Area has no authentication
   SPF algorithm executed 34 times
   Number of LSA 9
   Number of router LSA 9. Checksum Sum 0x000433ee
   Number of network LSA 0. Checksum Sum 0x00000000
   Number of summary LSA 0. Checksum Sum 0x00000000
   Number of ASBR summary LSA 0. Checksum Sum 0x00000000
   Number of NSSA LSA 0. Checksum Sum 0x00000000
   Number of opaque link LSA 0. Checksum Sum 0x00000000
   Number of opaque area LSA 0. Checksum Sum 0x00000000
```

`R2# show ip ospf neighbor`

```text
Neighbor ID     Pri State           Up Time         Dead Time Address         Interface                        RXmtL RqstL DBsmL
1.1.1.1           1 Full/-          2m04s             35.681s 10.0.12.1       eth1:10.0.12.2                       0     0     0
3.3.3.3           1 Full/-          2m04s             35.391s 10.0.23.2       eth2:10.0.23.1                       0     0     0
4.4.4.4           1 Full/-          2m04s             35.480s 10.0.24.2       eth3:10.0.24.1                       0     0     0
```

`R2# show ip ospf database`

```text
OSPF Router with ID (2.2.2.2)

                Router Link States (Area 0.0.0.0)

Link ID         ADV Router      Age  Seq#       CkSum  Link count
1.1.1.1        1.1.1.1          119 0x8000000b 0x8a5f 6
2.2.2.2        2.2.2.2          124 0x8000000f 0x241f 8
3.3.3.3        3.3.3.3          115 0x8000000f 0x24ec 8
4.4.4.4        4.4.4.4          120 0x8000000f 0x198b 8
5.5.5.5        5.5.5.5          126 0x8000000b 0xda2d 6
6.6.6.6        6.6.6.6          121 0x8000000b 0x37c4 6
7.7.7.7        7.7.7.7          116 0x8000000f 0x6959 8
8.8.8.8        8.8.8.8          118 0x8000000b 0xfb48 6
9.9.9.9        9.9.9.9          118 0x8000000b 0xd067 6
```

`R2# show ip ospf route`

```text
============ OSPF network routing table ============
N    1.1.1.1/32            [10] area: 0.0.0.0
                           via 10.0.12.1, eth1
N    2.2.2.2/32            [0] area: 0.0.0.0
                           directly attached to lo
N    3.3.3.3/32            [10] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    4.4.4.4/32            [10] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    5.5.5.5/32            [20] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    6.6.6.6/32            [20] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    7.7.7.7/32            [20] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    8.8.8.8/32            [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    9.9.9.9/32            [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    10.0.12.0/30          [10] area: 0.0.0.0
                           directly attached to eth1
N    10.0.13.0/30          [20] area: 0.0.0.0
                           via 10.0.23.2, eth2
                           via 10.0.12.1, eth1
N    10.0.23.0/30          [10] area: 0.0.0.0
                           directly attached to eth2
N    10.0.24.0/30          [10] area: 0.0.0.0
                           directly attached to eth3
N    10.0.37.0/30          [20] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    10.0.45.0/30          [20] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    10.0.46.0/30          [20] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    10.0.56.0/30          [30] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    10.0.78.0/30          [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    10.0.79.0/30          [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    10.0.89.0/30          [40] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    192.168.1.0/24        [20] area: 0.0.0.0
                           via 10.0.12.1, eth1
N    192.168.2.0/24        [10] area: 0.0.0.0
                           directly attached to eth0
N    192.168.3.0/24        [20] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    192.168.4.0/24        [20] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    192.168.5.0/24        [30] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    192.168.6.0/24        [30] area: 0.0.0.0
                           via 10.0.24.2, eth3
N    192.168.7.0/24        [30] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    192.168.8.0/24        [40] area: 0.0.0.0
                           via 10.0.23.2, eth2
N    192.168.9.0/24        [40] area: 0.0.0.0
                           via 10.0.23.2, eth2

============ OSPF router routing table =============

============ OSPF external routing table ===========
```

## Multi-Area and Single-Area comparison on R2

The script read each value from the `R2` console of the project in its column.

| Measurement | Multi-Area OSPF (`network_fac`) | Single-Area OSPF (`network_fac_single`) |
| --- | --- | --- |
| Attached areas | 2 | 1 |
| ABR role | yes | no |
| Area 0.0.0.0 Router LSAs | 3 | 9 |
| Type 3 Summary LSAs in Area 0.0.0.0 | 20 | 0 |
| Inter-area N IA routes | 10 | 0 |
| Cost to 192.168.9.0/24 | 40 | 40 |

## End-to-end LAN reachability

Each project pinged 36 distinct LAN pairs with 3 packets per pair.

| Measurement | Multi-Area OSPF (`network_fac`) | Single-Area OSPF (`network_fac_single`) |
| --- | --- | --- |
| VPCS IP checks | 9 of 9 | 9 of 9 |
| LAN pairs tested | 36 | 36 |
| Packets sent | 108 | 108 |
| Packets received | 108 | 108 |
| Packet loss | 0% | 0% |

These sample pings ran in `network_fac`.

`PC1> ping 192.168.9.2 -c 3`

```text
84 bytes from 192.168.9.2 icmp_seq=1 ttl=60 time=19.500 ms
84 bytes from 192.168.9.2 icmp_seq=2 ttl=60 time=13.234 ms
84 bytes from 192.168.9.2 icmp_seq=3 ttl=60 time=9.250 ms
```

`PC4> ping 192.168.9.2 -c 3`

```text
84 bytes from 192.168.9.2 icmp_seq=1 ttl=59 time=8.828 ms
84 bytes from 192.168.9.2 icmp_seq=2 ttl=59 time=20.726 ms
84 bytes from 192.168.9.2 icmp_seq=3 ttl=59 time=16.586 ms
```

These sample pings ran in `network_fac_single`.

`PC1> ping 192.168.9.2 -c 3`

```text
84 bytes from 192.168.9.2 icmp_seq=1 ttl=60 time=26.416 ms
84 bytes from 192.168.9.2 icmp_seq=2 ttl=60 time=10.865 ms
84 bytes from 192.168.9.2 icmp_seq=3 ttl=60 time=21.413 ms
```

`PC4> ping 192.168.9.2 -c 3`

```text
84 bytes from 192.168.9.2 icmp_seq=1 ttl=59 time=18.345 ms
84 bytes from 192.168.9.2 icmp_seq=2 ttl=59 time=35.601 ms
84 bytes from 192.168.9.2 icmp_seq=3 ttl=59 time=10.988 ms
```

## Link failure convergence and recovery

Each project shut down `eth1` on `R1` and `eth1` on `R2`, and then brought both ports back up.

| Measurement | Multi-Area OSPF (`network_fac`) | Single-Area OSPF (`network_fac_single`) |
| --- | --- | --- |
| Baseline route | [110/20] via 10.0.12.2 eth1 | [110/20] via 10.0.12.2 eth1 |
| Ping loss before fault | 0% | 0% |
| Failover route | [110/30] via 10.0.13.2 eth2 | [110/30] via 10.0.13.2 eth2 |
| Failover time (s) | 0.1 | 0.1 |
| Ping loss during fault | 0% | 0% |
| Recovery time (s) | 10.2 | 10.0 |
| Ping loss after recovery | 0% | 0% |

`R1` printed this routing table during the fault in `network_fac`.

`R1# show ip route ospf`

```text
Codes: K - kernel route, C - connected, L - local, S - static,
       R - RIP, O - OSPF, I - IS-IS, B - BGP, E - EIGRP, N - NHRP,
       T - Table, v - VNC, V - VNC-Direct, A - Babel, F - PBR,
       f - OpenFabric, t - Table-Direct,
       > - selected route, * - FIB route, q - queued, r - rejected, b - backup
       t - trapped, o - offload failure

IPv4 unicast VRF default:
O   1.1.1.1/32 [110/0] is directly connected, lo, weight 1, 00:09:59
O>* 2.2.2.2/32 [110/20] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 3.3.3.3/32 [110/10] via 10.0.13.2, eth2, weight 1, 00:09:45
O>* 4.4.4.4/32 [110/30] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 5.5.5.5/32 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 6.6.6.6/32 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 7.7.7.7/32 [110/20] via 10.0.13.2, eth2, weight 1, 00:09:27
O>* 8.8.8.8/32 [110/30] via 10.0.13.2, eth2, weight 1, 00:09:22
O>* 9.9.9.9/32 [110/30] via 10.0.13.2, eth2, weight 1, 00:09:23
O   10.0.13.0/30 [110/10] is directly connected, eth2, weight 1, 00:09:59
O>  10.0.23.0/30 [110/20] via 10.0.12.2, eth1 inactive, weight 1, 00:00:00
  *                       via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 10.0.24.0/30 [110/30] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 10.0.37.0/30 [110/20] via 10.0.13.2, eth2, weight 1, 00:09:45
O>* 10.0.45.0/30 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 10.0.46.0/30 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 10.0.56.0/30 [110/50] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 10.0.78.0/30 [110/30] via 10.0.13.2, eth2, weight 1, 00:09:27
O>* 10.0.79.0/30 [110/30] via 10.0.13.2, eth2, weight 1, 00:09:27
O>* 10.0.89.0/30 [110/40] via 10.0.13.2, eth2, weight 1, 00:09:23
O   192.168.1.0/24 [110/10] is directly connected, eth0, weight 1, 00:09:59
O>* 192.168.2.0/24 [110/30] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 192.168.3.0/24 [110/20] via 10.0.13.2, eth2, weight 1, 00:09:45
O>* 192.168.4.0/24 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 192.168.5.0/24 [110/50] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 192.168.6.0/24 [110/50] via 10.0.13.2, eth2, weight 1, 00:00:00
O>* 192.168.7.0/24 [110/30] via 10.0.13.2, eth2, weight 1, 00:09:27
O>* 192.168.8.0/24 [110/40] via 10.0.13.2, eth2, weight 1, 00:09:22
O>* 192.168.9.0/24 [110/40] via 10.0.13.2, eth2, weight 1, 00:09:23
```

`R1` printed this routing table during the fault in `network_fac_single`.

`R1# show ip route ospf`

```text
Codes: K - kernel route, C - connected, L - local, S - static,
       R - RIP, O - OSPF, I - IS-IS, B - BGP, E - EIGRP, N - NHRP,
       T - Table, v - VNC, V - VNC-Direct, A - Babel, F - PBR,
       f - OpenFabric, t - Table-Direct,
       > - selected route, * - FIB route, q - queued, r - rejected, b - backup
       t - trapped, o - offload failure

IPv4 unicast VRF default:
O   1.1.1.1/32 [110/0] is directly connected, lo, weight 1, 00:13:53
O>* 2.2.2.2/32 [110/20] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 3.3.3.3/32 [110/10] via 10.0.13.2, eth2, weight 1, 00:04:00
O>* 4.4.4.4/32 [110/30] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 5.5.5.5/32 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 6.6.6.6/32 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 7.7.7.7/32 [110/20] via 10.0.13.2, eth2, weight 1, 00:03:51
O>* 8.8.8.8/32 [110/30] via 10.0.13.2, eth2, weight 1, 00:03:51
O>* 9.9.9.9/32 [110/30] via 10.0.13.2, eth2, weight 1, 00:03:51
O   10.0.13.0/30 [110/10] is directly connected, eth2, weight 1, 00:13:53
O>  10.0.23.0/30 [110/20] via 10.0.12.2, eth1 inactive, weight 1, 00:00:01
  *                       via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 10.0.24.0/30 [110/30] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 10.0.37.0/30 [110/20] via 10.0.13.2, eth2, weight 1, 00:04:00
O>* 10.0.45.0/30 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 10.0.46.0/30 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 10.0.56.0/30 [110/50] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 10.0.78.0/30 [110/30] via 10.0.13.2, eth2, weight 1, 00:03:51
O>* 10.0.79.0/30 [110/30] via 10.0.13.2, eth2, weight 1, 00:03:51
O>* 10.0.89.0/30 [110/40] via 10.0.13.2, eth2, weight 1, 00:03:51
O   192.168.1.0/24 [110/10] is directly connected, eth0, weight 1, 00:13:53
O>* 192.168.2.0/24 [110/30] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 192.168.3.0/24 [110/20] via 10.0.13.2, eth2, weight 1, 00:04:00
O>* 192.168.4.0/24 [110/40] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 192.168.5.0/24 [110/50] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 192.168.6.0/24 [110/50] via 10.0.13.2, eth2, weight 1, 00:00:01
O>* 192.168.7.0/24 [110/30] via 10.0.13.2, eth2, weight 1, 00:03:51
O>* 192.168.8.0/24 [110/40] via 10.0.13.2, eth2, weight 1, 00:03:51
O>* 192.168.9.0/24 [110/40] via 10.0.13.2, eth2, weight 1, 00:03:51
```

## Cold restart configuration persistence

Each project stopped and started all 18 nodes one at a time and sent no config commands.

| Measurement | Multi-Area OSPF (`network_fac`) | Single-Area OSPF (`network_fac_single`) |
| --- | --- | --- |
| Nodes stopped and started | 18 of 18 | 18 of 18 |
| Convergence time (s) | 15.8 | 16.3 |
| Router configs intact | 9 of 9 | 9 of 9 |
| VPCS configs intact | 9 of 9 | 9 of 9 |
| Post-restart pings | 3 of 3 with 0% loss | 3 of 3 with 0% loss |
