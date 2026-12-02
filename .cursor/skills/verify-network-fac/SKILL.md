---
name: verify-network-fac
description: Builds and verifies the two GNS3 OSPFv2 labs from specs.md, the Multi-Area project network_fac and the Single-Area project network_fac_single. Drives the GNS3 REST API, FRR vtysh router consoles, and VPCS host consoles to prove OSPF adjacencies, areas, LSDB contents, routes, LAN pings, link failover, and restart persistence, and writes one Markdown report. Use when building, checking, comparing, or demonstrating the Dr. Emad faculty network project.
disable-model-invocation: true
---

# Verify network_fac and network_fac_single

`scripts/verify_network_fac.py` builds and checks two GNS3 projects that share one physical topology. `network_fac` runs Multi-Area OSPF in 3 areas, and `network_fac_single` runs Single-Area OSPF with every router in `area 0`. Both projects have 9 FRR routers, 9 VPCS hosts, and 20 links with the same ports, addresses, router IDs, and canvas positions. The script encodes `specs.md` as one typed model. A `VariantSpec` holds only what differs between the projects, which is the area of each interface, the canvas zones, and the project name and ID. Every assertion and every router command comes from that model.

Run every command from the repository root.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py <command> [--project <key>] [options]
```

Every command accepts `--project`. The key `multi` selects `network_fac`, `single` selects `network_fac_single`, and `both` runs `multi` first and then `single`. The default is `both`.

Every command prints one JSON object to stdout with `"ok"` and a `"projects"` map keyed by project name. Exit code `0` means that every selected project passed. Exit code `1` means a failed check or an error.

## Projects

| `--project` | GNS3 project | Project ID | Project file | OSPF areas | Canvas drawings |
| --- | --- | --- | --- | --- | --- |
| `multi` | `network_fac` | `c3207814-8c82-45bd-a0e9-b0f87678e8c0` | `network_fac/network_fac.gns3` | `0`, `1`, and `2`, with ABRs `R2` and `R3` | 6 |
| `single` | `network_fac_single` | `698f2316-d91b-43ab-b57f-6f6c20033570` | `network_fac_single/network_fac_single.gns3` | `0` only, with no ABR | 2 |

The script finds each project by name in `GET /v2/projects`. When the name appears more than once, it picks the entry with the project ID from the table. When the GNS3 server has not loaded the project, the commands behave as follows.

- `doctor` and `reconcile --dry-run` stay read-only. They report the project as not loaded and change nothing.
- If the project file exists, `reconcile`, `launch`, and `cleanup` load it with `POST /v2/projects/load`.
- If the project file is missing, `reconcile` creates the project in its folder with the project ID from the table. `launch` and `cleanup` exit `1` and name `reconcile --project <key>` as the next step.
- `verify` runs `doctor` first, so it reports a project that is not loaded as a failed check.

## Isolation

The lab runs on one GNS3 server on `localhost:3080` with one GNS3 VM as `compute_id: vm`. With `--project both`, the script handles `network_fac` first and `network_fac_single` second.

- Run one command at a time. Do not start `reconcile`, `launch`, `verify`, or `cleanup` while another command is running.
- Do not type in GNS3 GUI consoles during a run. The GUI and the script share the same router and VPCS console, so typed text breaks prompt matching.
- Do not drive another GNS3 project with this script. The script knows only the two projects in the table.

## Server and auth

The script reads `GNS3_SERVER_URL`, `GNS3_USERNAME`, and `GNS3_PASSWORD` first. If a value is unset, the script reads it from the `[Server]` section of `%APPDATA%/GNS3/2.2/gns3_server.ini`. That section supplies `host`, `port`, `protocol`, `user`, and `password`. The script sends HTTP Basic auth when it has a user and a password. The default URL is `http://localhost:3080`.

## Launch

Start GNS3 and the GNS3 VM first. Then pick the path that matches the state of the lab.

To build or repair a lab from `specs.md`, run the plan first and then apply it.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py reconcile --project both --dry-run
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py reconcile --project both
```

`reconcile --dry-run` sends GET requests only and opens no console. For each project, its JSON lists the project state and the nodes to create, rename, move, and start. It also lists the links to delete, create, and repair, the drawings to delete and create, and the full `vtysh` and VPCS command blocks. The value of `expected.drawings` is `6` for `network_fac` and `2` for `network_fac_single`. A project that the server has not loaded shows `"status": "missing_or_unloaded"` and `"create_or_load": true`.

`reconcile` applies these steps to each selected project in order. Each step reads the current state and applies only the difference, so a second run changes nothing.

1. It finds, loads, or creates the project, opens it, and sets `show_interface_labels` to `true`.
2. It creates missing `R1` to `R9` one at a time from template `FRRDockerLite` and creates missing `PC1` to `PC9` from template `VPCS` on compute `vm`. It fixes drifted names and canvas coordinates.
3. It deletes links that are not in the spec and creates the missing ones. It clears `suspend` and packet filters.
4. It replaces stray canvas drawings with the area zones of the project. `network_fac` gets 3 rectangles and 3 titles for `Area 1`, `Area 0 (Backbone)`, and `Area 2`. `network_fac_single` gets 1 rectangle and 1 title for `Area 0 (Single-Area OSPF)`.
5. It starts the 18 nodes one at a time. It configures all 9 routers with the areas of the project and runs `write memory`. It removes stray `ip address`, `network`, and `ospf router-id` lines first, so it can move a router from one area plan to the other.
6. It configures all 9 VPCS hosts with `ip` and `save`.
7. It waits for 22 `Full/-` OSPF neighbor entries and all 9 LAN routes on all 9 routers. If fewer than 22 entries are `Full/-` at the timeout, it stops and starts each router that still misses a `Full/-` neighbor, one at a time, and waits once more.

The lab is ready when `reconcile` exits `0` and each project shows `"ok": true` and `"adjacencies": {"ready": true, "full": 22, ...}`. The `"restarted"` field lists any router that step 7 restarted.

To start a lab that is already built, run `launch`.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py launch --project both --timeout 90
```

`launch` loads and opens each project and starts stopped nodes one at a time. It sends no config. It waits until every router answers in `vtysh`, every VPCS shows its prompt, and the lab has 22 `Full/-` neighbor entries. If fewer than 22 entries are `Full/-` at the timeout, it stops and starts each stalled router once and waits again. The `"restarted"` field lists those routers. `launch` exits `1` and prints `missing_nodes` when the topology is incomplete. Run `reconcile` in that case.

To tear down, run `cleanup --stop-nodes`. See [Cleanup](#cleanup).

## Doctor

Run `doctor` first whenever anything looks wrong.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py doctor --project both
```

`doctor` is read-only. Its API client refuses every request that is not a GET, so it never loads or opens a project. It sends only `show` commands to the consoles. It checks these conditions for each project:

- The GNS3 server answers and compute `vm` is connected.
- The project is loaded and open. The check is named `network_fac opened` or `network_fac_single opened`.
- Exactly the 18 expected nodes exist on `vm`, and all of them are `started`.
- Exactly the 20 expected links exist, and none is suspended or filtered.
- No two nodes are closer than 80 px on the canvas.
- Each router reports its router ID, from `1.1.1.1` to `9.9.9.9`.
- All 22 expected OSPF neighbor entries are `Full/-` and all 9 routers installed all 9 LAN routes.

A project with `"ok": true` is worth driving. Each failed check carries a `detail` field that names the missing node, link, or neighbor. A project that the server has not loaded fails its `opened` check with the detail `project not loaded on GNS3 server`.

## Drive

Read [the feature map](features/README.md) before you drive a feature. Each feature file is the recipe for one feature ID.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --project both --feature ospf-routing
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --project both --feature lan-reachability
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --project both --feature link-failover
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --project both --feature persistence
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py verify --project both --feature all
```

`verify` runs `doctor` on each project first. If `doctor` fails on a project, the script records the failure for every requested feature of that project and does not drive it.

The script uses these stable handles:

- GNS3 node names `R1` to `R9` and `PC1` to `PC9`. Router port `ethN` is GNS3 `adapter_number` N with `port_number` 0.
- Console address and port from `console_host` and `console` in `GET /v2/projects/<project_id>/nodes`.
- The FRR prompt `R<n>#`, or `R<n>(config...)#` in config mode. The VPCS prompt is `PC<n>>`.
- The FRR JSON commands `show ip ospf neighbor json`, `show ip route ospf json`, `show ip ospf interface json`, `show ip ospf json`, and `show ip ospf database json`.
- The FRR text lines `This router is an ABR`, `Router Link States`, `Summary Link States`, and `N IA`.
- VPCS `ping <ip> -c 3`. The script counts the `bytes from <ip> icmp_seq=` reply lines, because VPCS prints no loss summary.

## Report

Each `verify` run writes one Markdown file, `artifacts/verification-report.md` under the repository root. Pass `--report-file <path>` to write it to another path. The script first writes `verification-report.md.tmp` in the same folder and then renames it over the report, so a crash never leaves a partial report. It writes no JSON files, no text transcripts, and no subfolders. Each run replaces the whole report, so run `verify --project both --feature all` to get every section.

The report has these sections in this order:

1. `# OSPF verification report` gives the time, the GNS3 server version, the compute host, and an executive summary table with one row for each project.
2. `## Topology and health check` lists every `doctor` check for each project.
3. `## Multi-Area OSPF control plane (network_fac)` and `## Single-Area OSPF control plane (network_fac_single)` come from `ospf-routing`. Each section gives the pass count and the `R2` output of `show ip ospf`, `show ip ospf neighbor`, `show ip ospf database`, and `show ip ospf route`.
4. `## Multi-Area and Single-Area comparison on R2` appears when `ospf-routing` ran on both projects. It compares the attached areas, the ABR role, the Router LSAs and Type 3 Summary LSAs in `Area 0.0.0.0`, the `N IA` routes, and the cost to `192.168.9.0/24`.
5. `## End-to-end LAN reachability` comes from `lan-reachability`.
6. `## Link failure convergence and recovery` comes from `link-failover`.
7. `## Cold restart configuration persistence` comes from `persistence`.
8. `## Failed checks` appears only when a `doctor` check or a feature check failed. Each row gives the project, the feature, the check, and its detail.

The stdout JSON of `verify` gives `"report_file"` and, for each project, the pass count and the failed check names of each feature.

A proof meets these standards:

- It drives the real lab through the consoles that the student uses during the discussion. It uses no mocks and no internal shortcuts.
- It records the action and the resulting state. `link-failover` records the route before the fault, during the fault, and after recovery.
- It checks side effects with a second view. `persistence` reads `show running-config` and VPCS `show ip` after a full stop and start.
- `doctor` and `reconcile --dry-run` send GET requests only. The client raises an error for any other method, and the dry run opens no console.

## Cleanup

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py cleanup --project both
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py cleanup --project both --stop-nodes
```

`cleanup` clears `suspend` and packet filters on the 20 spec links of each project. It sends `no shutdown` to `eth0` and to each WAN port on every running router. With `--stop-nodes`, it also stops the 18 spec nodes one at a time. It never deletes nodes, links, drawings, or files, and it leaves `artifacts/verification-report.md` untouched. Its JSON names that file in `"report_file"`. The script creates no scratch state, so there is nothing else to remove.

Run `cleanup` after any interrupted `link-failover` run.

## Helpers

`scripts/verify_network_fac.py` uses only the Python 3.14 standard library. It implements Telnet directly on `socket`, because Python 3.14 has no `telnetlib`.

- `reconcile [--project <key>] [--dry-run] [--convergence-timeout 90]` builds or repairs the labs and waits for convergence.
- `launch [--project <key>] [--timeout 90]` starts the built labs and waits for convergence.
- `doctor [--project <key>]` runs the read-only health check.
- `verify [--project <key>] --feature <ospf-routing|lan-reachability|link-failover|persistence|all> [--report-file <path>]` drives features and writes the report.
- `cleanup [--project <key>] [--stop-nodes]` clears link faults and brings spec interfaces back up.

The value of `<key>` is `multi`, `single`, or `both`, and the default is `both`. Run `python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py <command> --help` for the flags of one command.

## Gotchas

- FRR consoles take a bare carriage return. A `\r\n` line ending counts as two Enter presses and prints two prompts. VPCS takes `\r\n` and prints one prompt.
- `watchfrr` writes log lines such as `watchfrr[114]: [HKQ2F-8D0MY] Thread Starvation: {...}` to the router console at any time. The script removes them before it matches prompts or parses JSON.
- `reconcile` runs `write memory` and VPCS `save`, so it changes the saved startup config on purpose. `link-failover` never runs `write memory`.
- Template `FRRDockerLite` is bound to compute `vm`. The script sends no `compute_id` for routers and creates them one at a time, because parallel Docker creation can time out. Template `VPCS` has no compute, so the script sends `compute_id: vm` for hosts.
- Never start or stop all Docker routers in parallel. The bulk call `POST /v2/projects/<project_id>/nodes/stop` and **Start/Resume all nodes** in the GNS3 GUI can leave one side of a `ubridge` link detached, and both neighbors then stay in `Init/-`. The script starts and stops each node with its own call, and `launch` and `reconcile` restart a stalled router once.
- After you start all nodes in the GNS3 GUI, wait about 15 seconds or confirm that all 9 LAN routes appear in `show ip route ospf` before you ping another LAN. In `network_fac`, OSPF `lsaMinIntervalMsecs` delays Type 3 summary LSAs by up to 5 seconds after neighbors reach `Full/-`.
