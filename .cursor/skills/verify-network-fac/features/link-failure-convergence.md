# Link failure convergence

When `FastEthernet1/0` fails on both `R1` and `R2`, OSPF moves the route from `R1` to `192.168.2.0/24` onto the path through `R3`. The ping from `PC1` to `PC2` keeps 0% loss. When both ports return, the direct route comes back. The three links of the middle triangle are in `area 0` in both projects, so `network_fac` and `network_fac_single` use the same route text.

## Sub-features

- `failover-baseline` shows the route from `R1` to `192.168.2.0/24` at `[110/2] via 10.0.12.2 FastEthernet1/0`.
- `failover-fault` shuts down `FastEthernet1/0` on `R1` and on `R2`.
- `failover-backup` shows the route at `[110/3] via 10.0.13.2 FastEthernet1/1` within 20 seconds, with 0% ping loss.
- `failover-recovery` brings both ports back up, shows `2.2.2.2` as `FULL/-` on `R1`, and shows the route back at `[110/2] via 10.0.12.2 FastEthernet1/0` within 35 seconds.

## How to get to it (user POV)

- On `R1`, run `show ip route ospf` and find `192.168.2.0/24`.
- On `R1` and on `R2`, run `configure terminal`, `interface FastEthernet1/0`, and `shutdown`.
- On `R1`, run `show ip route ospf`.
- From `PC1`, run `ping 192.168.2.2 -c 3`.
- On both routers, run `no shutdown` on `FastEthernet1/0` to restore the link.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor --project both` reports `"ok": true` for each project.
- `R1` reaches `192.168.2.0/24` through `FastEthernet1/0`. If it does not, run `cleanup` and then `launch`.

- **Check the baseline.** Run `verify --project both --feature link-failover`. The run reads `show ip route ospf` on `R1` and pings from `PC1` to `192.168.2.2`. The check `before fault R1 reaches 192.168.2.0/24 at [110/2] via 10.0.12.2 FastEthernet1/0` passes, and the check `before fault PC1 ping 192.168.2.2 has 0% loss` passes. If one fails, the run stops before the fault.
- **Cause the fault.** The run sends `configure terminal`, `interface FastEthernet1/0`, `shutdown`, and `end` to `R1` and then to `R2`. It does not run `write memory`.
- **Watch the failover.** The run polls `R1` for up to 20 seconds. The check `after fault R1 reaches 192.168.2.0/24 at [110/3] via 10.0.13.2 FastEthernet1/1` passes, and its detail records the seconds it took. The check `during fault PC1 ping 192.168.2.2 has 0% loss` passes.
- **Recover.** The run sends `no shutdown` to `FastEthernet1/0` on both routers in a `finally` block, so recovery runs after the fault commands have started. The check `after recovery 2.2.2.2 is FULL/- and 192.168.2.0/24 is back at [110/2] via 10.0.12.2 FastEthernet1/0` passes within 35 seconds. The check `after recovery PC1 ping 192.168.2.2 has 0% loss` passes.
- **Proof.** Open the section `Link failure convergence and recovery` in `artifacts/verification-report.md`. For each project, its table shows `Baseline route`, `Failover route`, `Failover time (s)`, `Recovery time (s)`, and the ping loss before the fault, during the fault, and after recovery. The section also holds the `R1` output of `show ip route ospf` during the fault.

## Gotchas

- The script shuts down `FastEthernet1/0` on `R1` and on `R2`. It does not suspend the GNS3 link.
- The script matches the full route labels above. It does not split those metrics into per-interface costs.
- An interrupted run can leave `FastEthernet1/0` shut down on `R1` or `R2`. Run `cleanup --project <key>` to send `no shutdown` to every LAN and WAN port. `cleanup` does not change `Loopback0`. `reconcile` also sends `no shutdown` on those FastEthernet ports.
