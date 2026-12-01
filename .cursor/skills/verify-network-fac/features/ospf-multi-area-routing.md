# OSPF multi-area routing

The 9 routers run OSPFv2 in 3 areas. `R2` joins `area 0` and `area 1`, and `R3` joins `area 0` and `area 2`. Each router forms `Full/-` adjacencies with its direct neighbors only, learns all 9 LAN subnets at administrative distance `110`, and lists inter-area summaries in its LSDB.

## Sub-features

- `ospf-neighbors` shows 22 `Full/-` neighbor entries. `R2`, `R3`, `R4`, and `R7` have 3 neighbors each, and the other 5 routers have 2 each.
- `ospf-routes` shows `192.168.1.0/24` to `192.168.9.0/24` at distance `110` on every router. The local LAN has metric `10` on `eth0`.
- `ospf-interfaces` shows `eth0` as passive with `Cost: 10`, each WAN port as `POINTOPOINT` with `Cost: 10`, and `lo` as `LOOPBACK` with `Cost: 0`. Each interface is in its spec area.
- `ospf-process` shows router IDs `1.1.1.1` to `9.9.9.9`. The attached area count is `2` on `R2` and `R3` and `1` on the other routers.
- `ospf-lsdb` shows `Router Link States` and `Summary Link States` on every router.

## How to get to it (user POV)

- Open the console of `R2` in GNS3 and run `show ip ospf neighbor`, `show ip route ospf`, `show ip ospf interface`, `show ip ospf`, and `show ip ospf database`. These commands are the FRR equivalents of the commands in `Practical Project.docx`.
- Run the same commands on `R3` to show the second ABR.
- Run the same commands on any other router from `R1` to `R9`.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor` reports `"healthy": true`.
- No spec port is shut down. Run `cleanup` if a previous `link-failover` run was interrupted.

- **Show the ABR first.** Run `verify --feature ospf-multi-area`. The transcript `ospf-multi-area.txt` starts with the 5 `show` commands on `R2`, then on `R3`, and then on `R1` and `R4` to `R9`.
- **Check neighbors.** The same run parses `show ip ospf neighbor json` on each router. The check `R2 has 3 Full/- neighbors` passes, and the check `22 Full/- adjacencies in total` passes.
- **Check routes.** The run parses `show ip route ospf json`. The check `<router> has all 9 LAN routes with distance 110` passes on all 9 routers.
- **Check interfaces.** The run parses `show ip ospf interface json`. The check `<router> OSPF interfaces match role, area, and cost` passes on all 9 routers.
- **Check the process and the LSDB.** The run parses `show ip ospf json` and reads `show ip ospf database`. The checks `<router> router ID and attached area count` and `<router> LSDB lists Summary Link States` pass on all 9 routers.
- **Proof.** Open `artifacts/verify-network-fac/<run-id>/ospf-multi-area.json`. Every check has `"ok": true`, and `summary.json` reports `"ok": true`.

## Gotchas

- FRR has no `show ip ospf interface brief` or `show ip protocols`. Use `show ip ospf interface` and `show ip ospf` during the discussion, as Section 6 of `specs.md` maps them.
- FRR can print an area ID as `0.0.0.0` or as `0`. The script converts both forms to dotted quads before it compares them.
- FRR prints Type 3 summary LSAs under the heading `Summary Link States` rather than Cisco's `Summary Net Link States`. That heading stays missing until an ABR has its inter-area link up.
- The local LAN appears in `show ip route ospf` with metric `10` but is not installed, because the connected route wins. That result is correct.
