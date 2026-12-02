# OSPF routing

The 9 routers run OSPFv2 in both projects with the same links, costs, and router IDs. In `network_fac`, the routers use 3 areas. `R2` joins `area 0` and `area 1`, and `R3` joins `area 0` and `area 2`. In `network_fac_single`, every interface is in `area 0` and no router is an ABR. In both projects, each router forms `Full/-` adjacencies with its direct neighbors only and learns all 9 LAN subnets at administrative distance `110`.

## Sub-features

- `ospf-neighbors` shows 22 `Full/-` neighbor entries in each project. `R2`, `R3`, `R4`, and `R7` have 3 neighbors each, and the other 5 routers have 2 each.
- `ospf-routes` shows `192.168.1.0/24` to `192.168.9.0/24` at distance `110` on every router. The local LAN has metric `10` on `eth0`. `R2` reaches `192.168.9.0/24` at cost `40` in both projects.
- `ospf-interfaces` shows `eth0` as passive with `Cost: 10`, each WAN port as `POINTOPOINT` with `Cost: 10`, and `lo` as `LOOPBACK` with `Cost: 0`. Each interface is in the area that its project assigns to it.
- `ospf-process` shows router IDs `1.1.1.1` to `9.9.9.9`. In `network_fac`, the attached area count is `2` on `R2` and `R3` and `1` on the other routers. Only `R2` and `R3` print `This router is an ABR`. In `network_fac_single`, the count is `1` on all 9 routers and no router prints that line.
- `ospf-lsdb` shows `Router Link States` on every router, with one Router LSA from each router attached to the area. In `network_fac`, `area 0` has 3 Router LSAs, and `area 1` and `area 2` have 4 each. In `network_fac_single`, `area 0` has all 9. `Summary Link States` appear in every area of `network_fac` and nowhere in `network_fac_single`.
- `ospf-inter-area` shows `N IA` routes in `show ip ospf route` on every router of `network_fac` and on no router of `network_fac_single`.

## How to get to it (user POV)

- Open the console of `R2` in GNS3 and run `show ip ospf neighbor`, `show ip route ospf`, `show ip ospf route`, `show ip ospf interface`, `show ip ospf`, and `show ip ospf database`. These commands are the FRR equivalents of the commands in `Practical Project.docx`, as Section 6 of `specs.md` maps them.
- Run the same commands on `R2` in the other project to compare Multi-Area and Single-Area OSPF.
- Run the same commands on `R3` or on any other router from `R1` to `R9`.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor --project both` reports `"ok": true` for each project.
- No spec port is shut down. Run `cleanup` if a previous `link-failover` run was interrupted.

- **Show `R2` first.** Run `verify --project both --feature ospf-routing`. In each project, the run sends the 6 `show` commands to `R2`, then to `R3`, and then to `R1` and `R4` to `R9`.
- **Check neighbors.** The run parses `show ip ospf neighbor json` on each router. The check `R2 has 3 Full/- neighbors` passes, and the check `22 Full/- adjacencies in total` passes.
- **Check routes.** The run parses `show ip route ospf json`. The check `<router> has all 9 LAN routes with distance 110` passes on all 9 routers.
- **Check interfaces.** The run parses `show ip ospf interface json`. The check `<router> OSPF interfaces match role, area, and cost` passes on all 9 routers.
- **Check the process and the ABR role.** The run parses `show ip ospf json` and reads `show ip ospf`. The checks `<router> router ID and attached area count` and `<router> ABR role matches <n> attached areas` pass on all 9 routers.
- **Check the LSDB.** The run parses `show ip ospf database json` and reads `show ip ospf database` and `show ip ospf route`. The check `<router> LSDB router and summary LSAs match the area plan` passes on all 9 routers. In `network_fac`, the checks `<router> LSDB lists Summary Link States` and `<router> OSPF route table has N IA routes` pass. In `network_fac_single`, the checks `<router> LSDB has no Summary Link States` and `<router> OSPF route table has no N IA routes` pass.
- **Proof.** Open `artifacts/verification-report.md`. The sections `Multi-Area OSPF control plane (network_fac)` and `Single-Area OSPF control plane (network_fac_single)` give the pass count and the `R2` output of `show ip ospf`, `show ip ospf neighbor`, `show ip ospf database`, and `show ip ospf route`. With `--project both`, the section `Multi-Area and Single-Area comparison on R2` compares the attached areas, the ABR role, the Router LSAs and Type 3 Summary LSAs in `Area 0.0.0.0`, the `N IA` routes, and the cost to `192.168.9.0/24`.

## Gotchas

- FRR has no `show ip ospf interface brief` or `show ip protocols`. Use `show ip ospf interface` and `show ip ospf` during the discussion, as Section 6 of `specs.md` maps them.
- FRR can print an area ID as `0.0.0.0` or as `0`. The script converts both forms to dotted quads before it compares them.
- FRR prints Type 3 summary LSAs under the heading `Summary Link States`, not Cisco's `Summary Net Link States`. In `network_fac`, that heading stays missing until an ABR has its inter-area link up.
- The local LAN appears in `show ip route ospf` with metric `10` but is not installed, because the connected route wins. That result is correct.
- If `network_fac_single` shows `Summary Link States` or `N IA` routes, a router still has a `network` line in `area 1` or `area 2`. Run `reconcile --project single` to remove it.
