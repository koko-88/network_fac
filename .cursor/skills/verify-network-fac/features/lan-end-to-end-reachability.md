# LAN end-to-end reachability

Every VPCS host has a fixed address in the LAN of its router. In `network_fac`, hosts reach the other areas through the ABRs `R2` and `R3`. In `network_fac_single`, all traffic stays in `area 0`. In both projects, a ping of 3 packets from one LAN to another gets 3 replies with 0% loss.

## Sub-features

- `lan-addressing` shows `PC<n>` at `192.168.<n>.2/24` with gateway `192.168.<n>.1` on all 9 hosts.
- `lan-all-pairs` pings every distinct pair of the 9 LANs, 36 pairs in total from `PC1` through `PC8` to every higher-numbered host.

## How to get to it (user POV)

- Open the console of any VPCS host in GNS3 and run `show ip`.
- Run `ping 192.168.9.2 -c 3` from `PC1` or `PC4`, as Section 6 of `specs.md` shows.
- Run `ping <host ip> -c 3` from any host to any other host.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor --project both` reports `"ok": true` for each project.

- **Check addressing.** Run `verify --project both --feature lan-reachability`. The run sends `show ip` to each host from `PC1` to `PC9`. The check `PC<n> uses 192.168.<n>.2/24 with gateway 192.168.<n>.1` passes on all 9 hosts.
- **Ping every LAN pair.** The same run sends 36 pings with `ping <ip> -c 3`, which covers every distinct pair among the 9 LANs. Each check `<source> ping <ip> has 0% loss` passes with `"received": 3`.
- **Proof.** Open the section `End-to-end LAN reachability` in `artifacts/verification-report.md`. For each project, its table shows `VPCS IP checks` at `9 of 9`, `LAN pairs tested` at `36`, `Packets sent` and `Packets received` at `108`, and `Packet loss` at `0%`. The section also holds the `PC1` and `PC4` pings to `192.168.9.2`.

## Gotchas

- VPCS prints no packet loss summary. The script counts the `84 bytes from <ip> icmp_seq=` lines. A line such as `<ip> icmp_seq=1 timeout` or `host (<ip>) not reachable` counts as a lost packet.
- A host that shows `0.0.0.0/0` in `show ip` lost its `startup.vpc`. Run `reconcile --project <key>` to restore it.
- In `network_fac`, a ping that fails only across areas points at an ABR. Check `R2 eth3` and `R3 eth3` with `verify --project multi --feature ospf-routing`.
