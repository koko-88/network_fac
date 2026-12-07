# LAN end-to-end reachability

Every VPCS host has a fixed address in the LAN of its router. In `network_fac`, `R2` has interfaces in area 0 and area 1, and `R3` has interfaces in area 0 and area 2. In `network_fac_single`, every LAN is in `area 0`. In both projects, a ping of 3 packets from one LAN to another gets 3 replies with 0% loss.

## Sub-features

- `lan-addressing` shows `PC<n>` at `192.168.<n>.2/24` with gateway `192.168.<n>.1` on all 9 hosts.
- `lan-all-pairs` pings every distinct pair of the 9 LANs, 36 pairs in total, from `PC1` through `PC8` to every higher-numbered host.

## How to get to it (user POV)

- Open the console of any VPCS host in GNS3 and run `show ip`.
- Run `ping 192.168.9.2 -c 3` from `PC1` or `PC4`, as Section 6 of `specs.md` shows.
- Run `ping <host ip> -c 3` from any host to any other host.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor --project both` reports `"ok": true` for each project.

- **Check addressing.** Run `verify --project both --feature lan-reachability`. The run sends `show ip` to each host from `PC1` to `PC9`. The check `PC<n> uses 192.168.<n>.2/24 with gateway 192.168.<n>.1` passes on all 9 hosts.
- **Ping every LAN pair.** The same run sends 36 pings with `ping <ip> -c 3`. Each check `<source> ping <ip> has 0% loss` passes with `"received": 3`.
- **Proof.** Open the section `End-to-end LAN reachability` in `artifacts/verification-report.md`. For each project, a passing run shows `VPCS IP checks` as `9 of 9`, `LAN pairs tested` as `36`, `Packets sent` and `Packets received` as `108`, and `Packet loss` as `0%`. The section also holds the `PC1` and `PC4` pings to `192.168.9.2`.

## Gotchas

- VPCS prints no packet-loss summary. The script counts lines that contain `bytes from <ip> icmp_seq=`. Any other ping line counts as a lost packet.
- The address check reads the `IP/MASK` and `GATEWAY` lines of `show ip`. When either line differs from the spec, run `reconcile --project <key>` so the host receives `ip` and `save` again.
- In `network_fac`, LAN traffic between area 1 and area 2 crosses `R2 FastEthernet2/0` and `R3 FastEthernet2/0`. Inspect those ports with `verify --project multi --feature ospf-routing` when a cross-area ping fails.
