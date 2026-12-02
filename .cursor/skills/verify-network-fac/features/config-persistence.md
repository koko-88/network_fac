# Config persistence

The lab keeps its full configuration when GNS3 stops and starts every node. Routers load the `/etc/frr/frr.conf` file that `write memory` saved, and VPCS hosts load the `startup.vpc` file that `save` wrote. OSPF converges again with no new config commands, and the hosts reach the other LANs again.

## Sub-features

- `persist-stop` stops all 18 nodes one at a time through the GNS3 API and confirms that each one is `stopped`.
- `persist-start` starts all 18 nodes one at a time and sends no config commands.
- `persist-ospf` shows 22 `Full/-` neighbor entries and all 9 LAN routes installed on all 9 routers within 90 seconds of the restart.
- `persist-config` shows every spec line in `show running-config` on `R1` to `R9` and the spec address in `show ip` on `PC1` to `PC9`. Each router keeps the `network` lines with the areas of its project.
- `persist-pings` pings from `PC1` to `192.168.9.2`, from `PC4` to `192.168.9.2`, and from `PC9` to `192.168.4.2` with 0% loss.

## How to get to it (user POV)

- In the GNS3 toolbar, choose **Stop all nodes**, and then choose **Start/Resume all nodes**.
- Close the project and open it again on the day of the discussion.
- After the restart, run `show running-config` on a router and `show ip` on a host, and then ping another LAN.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor --project both` reports `"ok": true` for each project.
- `reconcile` has run `write memory` on every router and `save` on every host since the last config change.

- **Stop the lab.** Run `verify --project both --feature persistence`. The run calls `POST /v2/projects/<project_id>/nodes/<node_id>/stop` for each node, one at a time. The check `all 18 nodes stopped` passes.
- **Start the lab.** The run starts the 18 nodes one at a time and sends no config. The check `all 18 nodes started again without config commands` passes.
- **Wait for OSPF.** The run waits up to 90 seconds. The checks `all 18 consoles answer after restart` and `22 Full/- adjacencies and all LAN routes installed after restart` pass.
- **Read the config back.** The run sends `show running-config` to each router and `show ip` to each host. The checks `<router> running-config survived restart` and `<host> kept <ip>/24 with gateway <gateway>` pass.
- **Ping other LANs.** The three `after restart` ping checks pass with `"received": 3`.
- **Proof.** Open the section `Cold restart configuration persistence` in `artifacts/verification-report.md`. For each project, its table shows `Nodes stopped and started` at `18 of 18` and the convergence time in seconds after the last node start. It also shows `Router configs intact` at `9 of 9`, `VPCS configs intact` at `9 of 9`, and `Post-restart pings` at `3 of 3 with 0% loss`.

## Gotchas

- The feature stops every node in the selected project, so it interrupts any open GNS3 console.
- A config change made without `write memory` or `save` is lost on restart, and this feature then fails. That failure is correct. Run `reconcile --project <key>` to save the spec config again.
- The feature never calls the bulk `POST /v2/projects/<project_id>/nodes/stop`. A parallel stop or start of the Docker routers can leave one side of a `ubridge` link detached, and both neighbors then stay in `Init/-`. **Start/Resume all nodes** in the GNS3 GUI has the same risk. Run `launch --project <key>` to restart a stalled router.
- The feature does not restart stalled routers by itself, because a restart would hide a persistence failure.
- Docker routers take longer to boot than VPCS hosts. In `network_fac`, OSPF `lsaMinIntervalMsecs` delays Type 3 summary origination by up to 5 seconds after `Full/-`. Wait until all 9 routers install all 9 LAN routes before you ping another LAN.
