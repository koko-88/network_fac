# Link failure convergence

When the direct link between `R1` and `R2` fails, OSPF moves the route from `R1` to `192.168.2.0/24` onto the backup path through `R3`. The ping from `PC1` to `PC2` keeps 0% loss. When the link returns, the direct route comes back. The three links of the middle triangle are in `area 0` in both projects, so `network_fac` and `network_fac_single` show the same routes and costs. This behavior answers question 5 of `Practical Project.docx`.

## Sub-features

- `failover-baseline` shows the route from `R1` to `192.168.2.0/24` at `[110/20]` through `10.0.12.2` on `eth1`.
- `failover-fault` shuts down `eth1` on both `R1` and `R2`.
- `failover-backup` shows the route at `[110/30]` through `10.0.13.2` on `eth2` within 20 seconds, with 0% ping loss.
- `failover-recovery` brings both ports back up, shows `2.2.2.2` as `Full/-` on `R1`, and shows the route back at `[110/20]` within 35 seconds.

## How to get to it (user POV)

- On `R1`, run `show ip route ospf` and find `192.168.2.0/24`.
- On `R1` and on `R2`, run `configure terminal`, `interface eth1`, and `shutdown`.
- On `R1`, run `show ip ospf neighbor`, `show ip route ospf`, and `show ip ospf database`.
- From `PC1`, run `ping 192.168.2.2 -c 3`.
- On both routers, run `no shutdown` on `eth1` to restore the link.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor --project both` reports `"ok": true` for each project.
- `R1` reaches `192.168.2.0/24` through `eth1`. If it does not, run `cleanup` and then `launch`.

- **Check the baseline.** Run `verify --project both --feature link-failover`. The run reads `show ip route ospf json` on `R1` and pings from `PC1` to `192.168.2.2`. Both baseline checks pass. If one fails, the run stops before the fault.
- **Cause the fault.** The run sends `configure terminal`, `interface eth1`, `shutdown`, and `end` to `R1` and then to `R2`. It does not run `write memory`.
- **Watch the failover.** The run polls `R1` for up to 20 seconds. The check `after fault R1 reaches 192.168.2.0/24 at [110/30] via 10.0.13.2 eth2` passes, and its detail records the seconds it took. The check `during fault PC1 ping 192.168.2.2 has 0% loss` passes.
- **Recover.** The run sends `no shutdown` to `eth1` on both routers in a `finally` block, so recovery runs even after an error. The recovery check passes within 35 seconds, and the check `after recovery PC1 ping 192.168.2.2 has 0% loss` passes.
- **Proof.** Open the section `Link failure convergence and recovery` in `artifacts/verification-report.md`. For each project, its table shows the baseline route, the failover route, the failover time and the recovery time in seconds, and the ping loss before the fault, during the fault, and after recovery. The section also holds the `R1` output of `show ip route ospf` during the fault.

## Gotchas

- Shut down `eth1` on both routers. A GNS3 link suspend or a shutdown on one side leaves the other port up inside `ubridge`. OSPF then waits for the 40 second dead timer before it moves the route.
- The `[110/30]` cost is `10` for `R1 eth2`, `10` for `R3 eth2`, and `10` for `R2 eth0`. The `[110/20]` cost is `10` for `R1 eth1` and `10` for `R2 eth0`.
- An interrupted run can leave `eth1` shut down on `R1` or `R2`. Run `cleanup --project <key>` to send `no shutdown` to every spec port. `reconcile` also sends `no shutdown`.
