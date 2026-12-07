# OSPF lab verification map

This directory is the maintained source for verifying the user-visible behavior of the two OSPFv2 labs. `network_fac` runs Multi-Area OSPF, and `network_fac_single` runs Single-Area OSPF on the same topology. Read this index before you drive a lab, and then use the matching feature file as the recipe.

## Baseline preconditions

- The local GNS3 server is running, and compute `local` is connected.
- `reconcile --project <key>` has built the lab, or `launch --project <key>` has started an existing build.
- `doctor --project <key>` reports `"ok": true` for each project that you plan to drive.
- No other command of this script is running, and no one is typing in a GNS3 console.

## Driving conventions

- Run every command from the repository root with `python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py`.
- Pick the lab with `--project multi` for `network_fac`, `--project single` for `network_fac_single`, or `--project both`. The default is `both`, which drives `network_fac` first.
- Start every recipe from the healthy baseline. `link-failover` and `persistence` restore that baseline at the end.
- Treat every command as literal. Keep node names, IP addresses, and flags unchanged.
- Router commands run in Cisco IOS on `R1` to `R9`. Host commands run in VPCS on `PC1` to `PC9`.
- Run `cleanup` after an interrupted run.

## Proof and skip reporting

- Each `verify` run writes one file, `artifacts/verification-report.md`, and replaces the previous report. Pass `--report-file <path>` to write it to another path. The script writes no JSON files, no transcripts, and no subfolders.
- The report gives an executive summary, the `doctor` checks, one section for each feature that ran, and a `Failed checks` table when any check failed.
- The stdout JSON of `verify` lists the pass count and the failed check names of each feature for each project.
- A feature passes on a project only when every one of its checks passes. The executive summary counts it in `Features passed`.
- If `doctor` fails on a project, each feature of that project reports the check `doctor healthy before driving` as failed. Do not report that feature as verified.
- Do not report a feature as verified through a different feature ID or a different project.
- Run `verify --project both --feature all` to get every section in one report.

## Feature entry contract

Each feature file starts with an H1 title and one paragraph that describes the user-visible behavior. It then uses exactly four H2 sections in this order.

1. `Sub-features` lists short IDs with one line for each behavior.
2. `How to get to it (user POV)` lists every user entry point.
3. `Driving it with verify_network_fac.py` starts with `Preconditions:` and uses labeled bullets that pair each user action with an exact command and an observable result.
4. `Gotchas` lists traps that can waste or invalidate a verification run.

Keep implementation details out of the map. Name only user paths, stable handles, required state, commands, and observable proof.

## Features

- [OSPF routing](./ospf-routing.md) is feature ID `ospf-routing`. It covers `FULL/-` adjacencies, the 8 remote LAN routes at distance `110`, interface area and cost `1`, the ABR line, and `Router` and `Summary Net` LSAs on all 9 routers. It also records the `R2` comparison, including the cost to `192.168.9.0/24`.
- [LAN end-to-end reachability](./lan-end-to-end-reachability.md) is feature ID `lan-reachability`. It covers VPCS addressing and all 36 distinct LAN pairs.
- [Link failure convergence](./link-failure-convergence.md) is feature ID `link-failover`. It covers the fault on `FastEthernet1/0` between `R1` and `R2`, the backup path `[110/3] via 10.0.13.2 FastEthernet1/1`, and recovery of `[110/2] via 10.0.12.2 FastEthernet1/0`.
- [Config persistence](./config-persistence.md) is feature ID `persistence`. It covers a stop and start of the 18 nodes, one node per request, with no new config commands.
