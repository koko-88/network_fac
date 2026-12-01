---
name: verify-network-fac
description: Builds and verifies the network_fac GNS3 Multi-Area OSPFv2 lab from specs.md. Drives the GNS3 REST API, FRR vtysh router consoles, and VPCS host consoles to prove OSPF adjacencies, routes, LAN pings, link failover, and restart persistence, and saves the evidence. Use when building, checking, or demonstrating the Dr. Emad faculty network project.
disable-model-invocation: true
---

# Verify network_fac

`scripts/verify_network_fac.py` is the harness for the GNS3 project `network_fac`. It encodes `specs.md` as one typed model with 9 FRR routers, 9 VPCS hosts, 20 links, and 3 OSPF areas. It drives the real lab through the GNS3 REST API and the Telnet consoles of the nodes. Every assertion and every router command comes from that model.

Run every command from the repository root.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py <command> [options]
```

Every command prints JSON to stdout. Exit code `0` means success and exit code `1` means a failed check or an error.

## Isolation

The lab runs as a single instance. There is one GNS3 server on `localhost:3080`, one GNS3 VM with `compute_id: vm`, and one project `network_fac` with ID `c3207814-8c82-45bd-a0e9-b0f87678e8c0`. You cannot start a second copy beside it.

- Run one command at a time. Do not start `reconcile`, `launch`, `verify`, or `cleanup` while another command is running.
- Do not type in GNS3 GUI consoles during a run. The GUI and the script share the same router and VPCS console, so typed text breaks prompt matching.
- Do not drive a different GNS3 project with this script. The project ID is fixed in the script.

## Server and auth

The script reads `GNS3_SERVER_URL`, `GNS3_USERNAME`, and `GNS3_PASSWORD` first. If a value is unset, the script reads it from the `[Server]` section of `%APPDATA%/GNS3/2.2/gns3_server.ini`. That section supplies `host`, `port`, `protocol`, `user`, and `password`. The script sends HTTP Basic auth when it has a user and a password. The default URL is `http://localhost:3080`.

## Launch

Start GNS3 and the GNS3 VM first. Then pick the path that matches the state of the lab.

To build or repair the lab from `specs.md`, run the plan first and then apply it.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py reconcile --dry-run
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py reconcile
```

`reconcile --dry-run` uses GET requests only and does not open a console. Its JSON lists the nodes to create, rename, move, and start. It also lists the links to delete, create, and repair, the drawings to delete and create, and the full `vtysh` and VPCS command blocks.

`reconcile` applies these steps in order. Each step reads the current state and applies only the difference, so a second run changes nothing.

1. It opens `network_fac` and sets `show_interface_labels` to `true`.
2. It creates missing `R1` to `R9` one at a time from template `FRRDockerLite` and creates missing `PC1` to `PC9` from template `VPCS` on compute `vm`. It fixes drifted names and canvas coordinates.
3. It deletes links that are not in the spec and creates the missing ones. It clears `suspend` and packet filters.
4. It replaces stray canvas drawings with 3 area rectangles and 3 area titles.
5. It starts the 18 nodes, configures all 9 routers, and runs `write memory`. It removes stray `ip address`, `network`, and `ospf router-id` lines first.
6. It configures all 9 VPCS hosts with `ip` and `save`.
7. It waits for 22 `Full/-` OSPF neighbor entries and all 9 LAN routes on all 9 routers.

The lab is ready when `reconcile` exits `0` with `"ok": true` and `"adjacencies": {"full": 22, ...}`.

To start a lab that is already built, run `launch`.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py launch --timeout 90
```

`launch` opens the project and starts stopped nodes. It sends no config. It waits until every router answers in `vtysh`, every VPCS shows its prompt, and the lab has 22 `Full/-` neighbor entries. It exits `1` and prints `missing_nodes` when the topology is incomplete. Run `reconcile` in that case.

To tear down, run `cleanup --stop-nodes`. See [Cleanup](#cleanup).

## Doctor

Run `doctor` first whenever anything looks wrong.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py doctor
```

`doctor` is read-only. Its API client refuses every request that is not a GET, and it sends only `show` commands to the consoles. It checks these conditions:

- The GNS3 server answers and compute `vm` is connected.
- `network_fac` is open.
- Exactly the 18 expected nodes exist on `vm`, and all of them are `started`.
- Exactly the 20 expected links exist, and none is suspended or filtered.
- No two nodes are closer than 80 px on the canvas.
- Each router reports its router ID, from `1.1.1.1` to `9.9.9.9`.
- All 22 expected OSPF neighbor entries are `Full/-` and all 9 routers installed all 9 LAN routes.

`"healthy": true` with exit code `0` means the instance is worth driving. Each failed check carries a `detail` field that names the missing node, link, or neighbor.

## Drive

Read [the feature map](features/README.md) before you drive a feature. Each feature file is the recipe for one feature ID.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --feature ospf-multi-area
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --feature lan-reachability
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --feature link-failover
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --feature persistence
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --feature all --run-id demo-day
```

`verify` runs `doctor` first. If `doctor` fails, the script records the failure and does not drive the lab.

The script uses these stable handles:

- GNS3 node names `R1` to `R9` and `PC1` to `PC9`. Router port `ethN` is GNS3 `adapter_number` N with `port_number` 0.
- Console address and port from `console_host` and `console` in `GET /v2/projects/<project_id>/nodes`.
- The FRR prompt `R<n>#`, or `R<n>(config...)#` in config mode. The VPCS prompt is `PC<n>>`.
- The FRR JSON commands `show ip ospf neighbor json`, `show ip route ospf json`, `show ip ospf interface json`, `show ip ospf json`, and `show ip ospf database json`.
- VPCS `ping <ip> -c 3`. The script counts the `bytes from <ip> icmp_seq=` reply lines, because VPCS prints no loss summary.

## Evidence

Each `verify` run writes to `artifacts/verify-network-fac/<run-id>/` under the repository root. Pass `--artifacts-dir` to change the root folder.

- `doctor.json` holds the health check that gated the run.
- `<feature>.txt` holds each driven console command with its node name, timestamp, and full output. Polling reads go into the check details instead.
- `<feature>.json` holds each check with `ok` and `detail`, plus start and finish times.
- `summary.json` holds the pass count and the failed check names for each feature, plus the overall `ok`.

A proof meets these standards:

- It drives the real lab through the consoles the student uses during the discussion. It uses no mocks and no internal shortcuts.
- It records the action and the resulting state. `link-failover` records the route before the fault, during the fault, and after recovery.
- It checks side effects with a second view. `persistence` reads `show running-config` and VPCS `show ip` after a full stop and start.
- `reconcile --dry-run` sends GET requests only. The client raises an error for any other method, and no console opens.

## Cleanup

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py cleanup
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py cleanup --stop-nodes
```

`cleanup` clears `suspend` and packet filters on the 20 spec links. It sends `no shutdown` to `eth0` and to each WAN port on every running router. With `--stop-nodes`, it also stops the 18 spec nodes. It never deletes nodes, links, drawings, or files, and it leaves `artifacts/verify-network-fac/` untouched. The script creates no scratch state, so there is nothing else to remove.

Run `cleanup` after any interrupted `link-failover` run.

## Helpers

`scripts/verify_network_fac.py` uses only the Python 3.14 standard library. It implements Telnet directly on `socket`, because Python 3.14 has no `telnetlib`.

- `reconcile [--dry-run] [--convergence-timeout 90]` builds or repairs the lab and waits for convergence.
- `launch [--timeout 90]` starts the built lab and waits for convergence.
- `doctor` runs the read-only health check.
- `verify --feature <ospf-multi-area|lan-reachability|link-failover|persistence|all> [--run-id <id>] [--artifacts-dir <dir>]` drives features and writes evidence.
- `cleanup [--stop-nodes]` clears link faults and brings spec interfaces back up.

Run `python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py <command> --help` for the flags of one command.

## Gotchas

- FRR consoles take a bare carriage return. A `\r\n` line ending counts as two Enter presses and prints two prompts. VPCS takes `\r\n` and prints one prompt.
- `watchfrr` writes log lines such as `watchfrr[114]: [HKQ2F-8D0MY] Thread Starvation: {...}` to the router console at any time. The script removes them before it matches prompts or parses JSON.
- `reconcile` runs `write memory` and VPCS `save`, so it changes the saved startup config on purpose. `link-failover` never runs `write memory`.
- Template `FRRDockerLite` is bound to compute `vm`. The script sends no `compute_id` for routers and creates them one at a time, because parallel Docker creation can time out. Template `VPCS` has no compute, so the script sends `compute_id: vm` for hosts.
- After starting all nodes in GNS3 GUI, wait about 15 seconds or confirm all 9 LAN routes appear in `show ip route ospf` before pinging across areas. OSPF `lsaMinIntervalMsecs` delays Type 3 summary LSAs by up to 5 seconds after neighbors reach `Full/-`.
