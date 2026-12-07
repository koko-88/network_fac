# Config persistence

The lab keeps its configuration when GNS3 stops and starts every node. Each router loads the startup config that `write memory` saved, and each VPCS host loads the address that `save` wrote. OSPF then installs 22 `FULL/-` adjacencies and the 8 remote LAN routes with no new config commands.

## Sub-features

- `persist-stop` stops all 18 nodes, one node per request, and confirms that each one is `stopped`.
- `persist-start` starts all 18 nodes, one node per request, and sends no config commands.
- `persist-ospf` shows 22 `FULL/-` neighbor entries and the 8 remote LAN routes on all 9 routers before 90 seconds have passed since the start calls returned.
- `persist-config` shows every generated line in `show running-config` on `R1` to `R9`, including `router ospf 1`, `router-id`, `passive-interface FastEthernet0/0`, the wildcard `network` lines, and `ip ospf network point-to-point` on WAN ports. `show ip` on `PC1` to `PC9` still shows the spec address and gateway.
- `persist-pings` pings from `PC1` to `192.168.9.2`, from `PC4` to `192.168.9.2`, and from `PC9` to `192.168.4.2` with 0% loss.

## How to get to it (user POV)

- Stop every node in the open GNS3 project, and then start every node again.
- Close the project and open it again on the day of the discussion.
- After the restart, run `show running-config` on a router and `show ip` on a host, and then ping another LAN.

## Driving it with verify_network_fac.py

Preconditions:

- `doctor --project both` reports `"ok": true` for each project.
- `reconcile` has run `write memory` on every router and `save` on every host since the last config change.

- **Stop the lab.** Run `verify --project both --feature persistence`. The run calls `POST /v2/projects/<project_id>/nodes/<node_id>/stop` for each spec node that is not already stopped. The check `all 18 nodes stopped` passes.
- **Start the lab.** The run starts each spec node that is not already started and sends no config. The check `all 18 nodes started again without config commands` passes.
- **Wait for OSPF.** The console wait and the adjacency wait share one 90 second deadline that starts when the start calls return. The checks `all 18 consoles answer after restart` and `22 FULL/- adjacencies and the 8 remote LAN routes installed after restart` pass.
- **Read the config back.** The run sends `show running-config` to each router and `show ip` to each host. The checks `<router> running-config survived restart` and `<host> kept <ip>/24 with gateway <gateway>` pass.
- **Ping other LANs.** The three `after restart` ping checks pass with `"received": 3`.
- **Proof.** Open the section `Cold restart configuration persistence` in `artifacts/verification-report.md`. For each project, a passing run shows `Nodes stopped and started` as `18 of 18`, `Router configs intact` as `9 of 9`, `VPCS configs intact` as `9 of 9`, and `Post-restart pings` as `3 of 3 with 0% loss`. `Convergence time (s)` is the measured time from the end of the start calls.

## Gotchas

- The feature stops every node in the selected project, so it interrupts any open GNS3 console.
- A router change made without `write memory`, or a VPCS change made without `save`, is lost on restart, and this feature then fails. That failure is correct. Run `reconcile --project <key>` to save the spec config again.
- The feature waits until the shared 90 second deadline. It does not start a node a second time.
- The running-config check looks for the IOS lines from Section 5 of `specs.md`. It does not look for an `ip ospf cost` line.
