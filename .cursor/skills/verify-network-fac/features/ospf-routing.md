# OSPF routing

The 9 routers run OSPFv2 in both projects with the same links and router IDs. In `network_fac`, the routers use 3 areas. `R2` joins `area 0` and `area 1`, and `R3` joins `area 0` and `area 2`. In `network_fac_single`, every interface is in `area 0` and no router is an ABR. In both projects, each router forms `FULL/-` adjacencies with its direct neighbors and installs the 8 remote LAN routes at administrative distance `110`.

## Sub-features

- `ospf-neighbors` shows 22 `FULL/-` neighbor entries in each project. `R2`, `R3`, `R4`, and `R7` have 3 neighbors each, and the other 5 routers have 2 each. The console text `FULL/  -` is stored as `FULL/-`.
- `ospf-routes` requires `192.168.1.0/24` through `192.168.9.0/24`, except the router's own LAN, at distance `110`. In `network_fac` every router has at least one `O IA` route. In `network_fac_single` no router has an `O IA` route. The `R2` comparison records the metric of `192.168.9.0/24` and does not require a fixed metric.
- `ospf-interfaces` reads `show ip ospf interface brief`. Every OSPF interface, including `Loopback0` (`Lo0`), has cost `1`. `Lo0` is `LOOP`. Each WAN brief name (`Fa1/0`, `Fa1/1`, `Fa2/0`) is `P2P`. `Fa0/0` must not be `DOWN`. Area `0` is read as `0.0.0.0`. The generated config has no `ip ospf cost` line.
- `ospf-process` reads `show ip protocols`. Router IDs are `1.1.1.1` through `9.9.9.9`. The passive set is exactly `FastEthernet0/0`. In `network_fac`, `Number of areas in this router is 2` on `R2` and `R3` and `1` on the other routers. Only `R2` and `R3` contain the line `It is an area border router`. In `network_fac_single` the count is `1` on all 9 routers and that line is absent.
- `ospf-lsdb` reads `show ip ospf database`. `Router Link States` lists one router LSA from each router attached to the area. In `network_fac`, area `0.0.0.0` has router IDs `1.1.1.1`, `2.2.2.2`, and `3.3.3.3`. Area `0.0.0.1` has `2.2.2.2`, `4.4.4.4`, `5.5.5.5`, and `6.6.6.6`. Area `0.0.0.2` has `3.3.3.3`, `7.7.7.7`, `8.8.8.8`, and `9.9.9.9`. In `network_fac_single`, area `0.0.0.0` has `1.1.1.1` through `9.9.9.9`. In `network_fac`, each area on a router has at least one `Summary Net` LSA. In `network_fac_single`, that count is zero.

## How to get to it (user POV)

- Open the console of `R2` in GNS3 and run `show ip ospf neighbor`, `show ip route ospf`, `show ip ospf interface brief`, `show ip protocols`, and `show ip ospf database`. These are the commands in `Practical Project.docx`, as Section 6 of `specs.md` states them.
- Run the same five commands on `R2` in the other project to compare Multi-Area and Single-Area OSPF.
- Run the same five commands on `R3` or on any other router from `R1` to `R9`.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor --project both` reports `"ok": true` for each project.
- No spec FastEthernet port is shut down. Run `cleanup` if a previous `link-failover` run was interrupted.

- **Show `R2` first.** Run `verify --project both --feature ospf-routing`. In each project, the run sends the five `show` commands to `R2`, then to `R3`, then to `R1`, and then to `R4` through `R9`.
- **Check neighbors.** The run parses `show ip ospf neighbor` on each router. The check `R2 has 3 FULL/- neighbors` passes, and the check `22 FULL/- adjacencies in total` passes.
- **Check routes.** The run parses `show ip route ospf`. The check `<router> has the 8 remote LAN routes at distance 110` passes on all 9 routers. In `network_fac` the check `<router> route table has O IA routes` passes. In `network_fac_single` the check `<router> route table has no O IA routes` passes.
- **Check interfaces.** The run parses `show ip ospf interface brief`. The check `<router> OSPF interfaces match area, cost 1, and state` passes on all 9 routers.
- **Check the process and the ABR role.** The run parses `show ip protocols`. The checks `<router> router ID, area count, and passive interface` and `<router> ABR role matches <n> attached areas` pass on all 9 routers.
- **Check the LSDB.** The run parses `show ip ospf database`. The check `<router> LSDB Router and Summary Net LSAs match the area plan` passes on all 9 routers.
- **Proof.** Open `artifacts/verification-report.md`. The sections `Multi-Area OSPF control plane (network_fac)` and `Single-Area OSPF control plane (network_fac_single)` give the pass count and the `R2` output of the five show commands. With `--project both`, the section `Multi-Area and Single-Area comparison on R2` records `Attached areas`, `ABR role`, `Area 0.0.0.0 Router LSAs`, `Summary Net LSAs in Area 0.0.0.0`, `Inter-area O IA routes`, and `Cost to 192.168.9.0/24`.

## Gotchas

- The interface check fails when any OSPF row, including `Lo0`, shows a cost other than `1`.
- Area `0` in the brief table, and area `0` in a database heading, is accepted as `0.0.0.0`.
- The summary heading the parser accepts is `Summary Net Link States`. The ABR line the parser accepts is `It is an area border router`.
- The connected LAN is not one of the 8 remote routes. Its absence from `show ip route ospf` does not fail the route check.
- `Cost to 192.168.9.0/24` is the metric `R2` printed. The check does not compare it with a fixed number.
- If `network_fac_single` shows `Summary Net Link States` or an `O IA` route, a router still has a `network` line in `area 1` or `area 2`. Run `reconcile --project single` to remove it.
