---
name: verify-network-fac
description: Builds and verifies the two GNS3 OSPFv2 labs from specs.md, the Multi-Area project network_fac and the Single-Area project network_fac_single. Drives the GNS3 REST API and Cisco IOS and VPCS consoles on the local compute to prove OSPF adjacencies, areas, LSDB contents, routes, LAN pings, link failover, and restart persistence, and writes one Markdown report. Use when building, checking, comparing, or demonstrating the Dr. Emad faculty network project.
disable-model-invocation: true
---

# Verify network_fac and network_fac_single

`scripts/verify_network_fac.py` builds and checks two GNS3 projects that share one physical topology. `network_fac` runs Multi-Area OSPF in 3 areas. `network_fac_single` runs Single-Area OSPF with every router in `area 0`. Both projects have 9 Dynamips `c7200` routers, 9 VPCS hosts, and 20 links with the same ports, addresses, router IDs, and canvas positions. The script encodes `specs.md` as one typed model. A `VariantSpec` holds only what differs between the projects, which is the area of each interface, the canvas zones, and the project name and ID. Every assertion and every router command comes from that model.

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

The lab runs on one local GNS3 server. Router and VPCS nodes use `compute_id` `local`. With `--project both`, the script handles `network_fac` first and `network_fac_single` second.

- Run one command at a time. Do not start `reconcile`, `launch`, `verify`, or `cleanup` while another command is running.
- Do not type in GNS3 GUI consoles during a run. The GUI and the script share the same router and VPCS console, so typed text breaks prompt matching.
- Do not drive another GNS3 project with this script. The script knows only the two projects in the table.

## Server and auth

The script reads `GNS3_SERVER_URL`, `GNS3_USERNAME`, and `GNS3_PASSWORD` first. If a value is unset, the script reads it from the `[Server]` section of `%APPDATA%/GNS3/2.2/gns3_server.ini`. That section supplies `host`, `port`, `protocol`, `user`, and `password`. The script sends HTTP Basic auth when it has a user and a password. The default URL is `http://localhost:3080`.

## Launch

Start the local GNS3 server first. Then pick the path that matches the state of the lab.

To build or repair a lab from `specs.md`, run the plan first and then apply it.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py reconcile --project both --dry-run
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py reconcile --project both
```

`reconcile --dry-run` sends GET requests only and opens no console. For each project, its JSON lists the resolved router template, the project state, and the nodes to create, rename, move, and start. It also lists the links to delete, create, and repair, the drawings to delete and create, and the Cisco IOS and VPCS command blocks. The value of `expected.drawings` is `6` for `network_fac` and `2` for `network_fac_single`. A project that the server has not loaded shows `"status": "missing_or_unloaded"` and `"create_or_load": true`.

`reconcile` applies these steps to each selected project in order. Each step reads the current state and applies only the difference, so a second run changes nothing when the lab already matches.

1. It resolves the Dynamips template at runtime. The template `template_type` is `dynamips`, and the script picks the template whose image file is `c7200-adventerprisek9-mz.153-3.XB12.image`. If no image matches, it picks the template named `c7200`. It then checks platform `c7200`, RAM `512`, and slots `C7200-IO-FE`, `PA-2FE-TX`, `PA-2FE-TX`. There is no router template UUID in the script. A missing or drifted template raises an error and stops the project.
2. It finds, loads, or creates the project, opens it, and sets `show_interface_labels` to `true`.
3. It creates missing `R1` to `R9` from that template and missing `PC1` to `PC9` from VPCS template `19021f99-e36f-394d-b4a1-8aaa902ab9cc`. Every create sends `compute_id` `local`. It creates, renames, and moves one node per request.
4. It deletes links that are not in the spec and creates the missing ones. It clears `suspend` and packet filters.
5. It replaces stray canvas drawings with the area zones of the project. `network_fac` gets 3 rectangles and 3 titles for `Area 1`, `Area 0 (Backbone)`, and `Area 2`. `network_fac_single` gets 1 rectangle and 1 title for `Area 0 (Single-Area OSPF)`.
6. It starts each of the 18 nodes that is not already started, one node per request.
7. It waits up to `--convergence-timeout` seconds (default `90`) for every console. If a console stays silent, it returns `"ok": false` and does not send config.
8. It configures all 9 routers for the project areas and ends each router with `write memory`. On each interface it writes `ip address` with a dotted mask. On each WAN interface it also writes `ip ospf network point-to-point`. Under `router ospf 1` it writes `router-id`, `passive-interface FastEthernet0/0`, and `network` lines with a wildcard mask. It sends `no shutdown` on `FastEthernet0/0` and on every WAN port. It does not send `ip ospf cost`. Before writing a block, it removes stray lines that start with `ip address `, `network `, or `passive-interface `.
9. It configures all 9 VPCS hosts with `ip <address>/24 <gateway>` and `save`.
10. It waits up to another `--convergence-timeout` seconds for 22 `FULL/-` OSPF neighbor entries and for the 8 remote LAN routes on all 9 routers. It does not start a router a second time when that wait ends early.

The lab is ready when `reconcile` exits `0` and each project shows `"ok": true` and `"adjacencies": {"ready": true, "full": 22, ...}`.

To start a lab that is already built, run `launch`.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py launch --project both --timeout 90
```

`launch` loads and opens each project and starts each stopped node with its own request. It sends no config. It waits for consoles, then waits for 22 `FULL/-` neighbor entries and the 8 remote LAN routes. Each wait uses `--timeout` (default `90`) from the moment that wait starts. `launch` exits `1` and prints `missing_nodes` when a spec node is absent. Run `reconcile` in that case.

To tear down, run `cleanup --stop-nodes`. See [Cleanup](#cleanup).

## Doctor

Run `doctor` first whenever anything looks wrong.

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py doctor --project both
```

`doctor` is read-only. Its API client refuses every request that is not a GET, so it never loads or opens a project. It sends only `show` commands to the consoles. For each project it checks these conditions in order.

- The GNS3 server answers.
- Compute `local` is connected.
- The resolved Dynamips `c7200` template matches image `c7200-adventerprisek9-mz.153-3.XB12.image`, RAM `512`, and slots `C7200-IO-FE`, `PA-2FE-TX`, `PA-2FE-TX`.
- The project is loaded and open. The check is named `network_fac opened` or `network_fac_single opened`. A failed open check stops the remaining checks for that project.
- Exactly the 18 expected nodes exist on compute `local`.
- `R1` to `R9` run `c7200` with `512` MB RAM and slots `C7200-IO-FE`, `PA-2FE-TX`, `PA-2FE-TX`.
- All 18 nodes are `started`.
- Exactly the 20 expected links exist, and none is suspended or filtered.
- No two nodes are closer than 80 px on the canvas.
- Each router reports its router ID, from `1.1.1.1` to `9.9.9.9`, in `show ip protocols`.
- All 22 expected OSPF neighbor entries are `FULL/-`, and all 9 routers have the 8 remote LAN routes at distance `110`.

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

`verify` runs `doctor` on each project first. If `doctor` fails on a project, the script records the failure for every requested feature of that project and does not drive it. The failed feature check is `doctor healthy before driving`.

The script uses these stable handles.

- GNS3 node names `R1` to `R9` and `PC1` to `PC9`.
- IOS names `FastEthernet0/0` (adapter `0`, port `0`), `FastEthernet1/0` (adapter `1`, port `0`), `FastEthernet1/1` (adapter `1`, port `1`), `FastEthernet2/0` (adapter `2`, port `0`), and `Loopback0`.
- Console address and port from `console_host` and `console` in `GET /v2/projects/<project_id>/nodes`.
- The IOS prompt `R<n>#`. A prompt that contains parentheses is config mode, and the script sends `end` before `terminal length 0`. The VPCS prompt is `PC<n>>`.
- The IOS show commands `show ip ospf neighbor`, `show ip route ospf`, `show ip ospf interface brief`, `show ip protocols`, and `show ip ospf database`.
- Neighbor text `FULL/  -`, stored as `FULL/-`.
- Inter-area route code `O IA`.
- LSDB headings `Router Link States` and `Summary Net Link States`.
- The ABR line `It is an area border router`.
- VPCS `ping <ip> -c 3`. The script counts `bytes from <ip> icmp_seq=` reply lines.

## Report

Each `verify` run writes one Markdown file, `artifacts/verification-report.md` under the repository root. Pass `--report-file <path>` to write it to another path. The script first writes `verification-report.md.tmp` in the same folder and then renames it over the report, so a crash never leaves a partial report. It writes no JSON files, no text transcripts, and no subfolders. Each run replaces the whole report, so run `verify --project both --feature all` to get every section.

The report has these sections in this order.

1. `# OSPF verification report` gives the time, the GNS3 server version, the compute host, and an executive summary table with one row for each project.
2. `## Topology and health check` lists every `doctor` check for each project.
3. `## Multi-Area OSPF control plane (network_fac)` and `## Single-Area OSPF control plane (network_fac_single)` come from `ospf-routing`. Each section gives the pass count and the `R2` output of the five IOS show commands.
4. `## Multi-Area and Single-Area comparison on R2` appears when `ospf-routing` ran on both projects. It records attached areas, the ABR role, `Area 0.0.0.0` Router LSAs, `Summary Net` LSAs in `Area 0.0.0.0`, inter-area `O IA` routes, and the cost to `192.168.9.0/24`. The script records that cost and does not require it to equal a fixed number.
5. `## End-to-end LAN reachability` comes from `lan-reachability`.
6. `## Link failure convergence and recovery` comes from `link-failover`.
7. `## Cold restart configuration persistence` comes from `persistence`.
8. `## Failed checks` appears only when a `doctor` check or a feature check failed. Each row gives the project, the feature, the check, and its detail.

The stdout JSON of `verify` gives `"report_file"` and, for each project, the pass count and the failed check names of each feature.

A proof meets these standards.

- It drives the real lab through the consoles that the student uses during the discussion.
- It records the action and the resulting state. `link-failover` records the route before the fault, during the fault, and after recovery.
- It checks side effects with a second view. `persistence` reads `show running-config` and VPCS `show ip` after a full stop and start.
- `doctor` and `reconcile --dry-run` send GET requests only. The client raises an error for any other method, and the dry run opens no console.

## Cleanup

```bash
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py cleanup --project both
python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py cleanup --project both --stop-nodes
```

`cleanup` clears `suspend` and packet filters on the spec links of each project. On every router console it can open, it sends `no shutdown` to `FastEthernet0/0` and to each WAN port. It does not change `Loopback0`. With `--stop-nodes`, it also stops each of the 18 spec nodes that is not already stopped, one node per request. It never deletes nodes, links, drawings, or files, and it leaves `artifacts/verification-report.md` untouched. Its JSON names that file in `"report_file"`. The script creates no scratch state, so there is nothing else to remove. A router console that does not answer is listed in `"skipped"`, and the command still returns `"ok": true`.

Run `cleanup` after any interrupted `link-failover` run.

## Helpers

`scripts/verify_network_fac.py` uses the Python standard library. It implements Telnet on `socket`.

- `reconcile [--project <key>] [--dry-run] [--convergence-timeout 90]` builds or repairs the labs and waits for convergence.
- `launch [--project <key>] [--timeout 90]` starts the built labs and waits for convergence.
- `doctor [--project <key>]` runs the read-only health check.
- `verify [--project <key>] --feature <ospf-routing|lan-reachability|link-failover|persistence|all> [--report-file <path>]` drives features and writes the report.
- `cleanup [--project <key>] [--stop-nodes]` clears link faults and brings LAN and WAN interfaces back up.

The value of `<key>` is `multi`, `single`, or `both`, and the default is `both`. Run `python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py <command> --help` for the flags of one command.

## Gotchas

- IOS consoles take a bare carriage return. A CR LF line ending counts as two Enter presses. VPCS takes CR LF and prints one prompt.
- The script removes IOS log lines that match `%FACILITY-severity-MNEMONIC` before it matches prompts or parses show output.
- At wake-up the script answers `[yes/no]:` with `no`, sends Enter at `RETURN to get started!`, and sends `enable` at the user EXEC prompt. It then sends `terminal length 0`.
- `reconcile` runs `write memory` and VPCS `save`, so it changes the saved startup config on purpose. `link-failover` does not run `write memory`.
- The first `write memory` on this IOS image asks `Overwrite the previous NVRAM configuration?[confirm]` because the base startup config was written by another image. The script answers that prompt with one carriage return.
- A ping that must show 0% loss is sent up to 3 times, and the check keeps the first clean sample. One 3-packet burst on this host can drop the first packets while a router is busy or while ARP for a new next hop is still incomplete.
- The router template is resolved when the command runs. `doctor` fails when the server has no matching Dynamips template, or when the image, RAM, or slots differ from the contract in section 1 of `specs.md`.
- `show ip ospf neighbor` prints `FULL/  -`. The script stores that state as `FULL/-`.
- A numeric area such as `0` in `show ip ospf interface brief`, and the same form in a `show ip ospf database` heading, is read as `0.0.0.0`.
- The route check requires the 8 remote LAN prefixes at administrative distance `110`. It does not treat the connected LAN as one of those routes.
- The `R2` comparison records the metric of `192.168.9.0/24`. No check requires that metric to be a particular number.
- `show ip ospf interface brief` must show cost `1` on every OSPF interface, including `Loopback0`. The generated config has no `ip ospf cost` line.
