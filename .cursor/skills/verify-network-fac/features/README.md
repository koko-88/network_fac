# network_fac verification map

This directory is the maintained source for verifying the user-visible behavior of the `network_fac` Multi-Area OSPFv2 lab. Read this index before you drive the lab, and then use the matching feature file as the recipe.

## Baseline preconditions

- GNS3 2.2.61 runs on the host, and the GNS3 VM is connected as compute `vm`.
- `reconcile` has built the lab, or `launch` has started an existing build.
- `doctor` reports `"healthy": true`.
- No other command of this script is running, and no one is typing in a GNS3 console.

## Driving conventions

- Run every command from the repository root with `python .cursor/skills/verify-network-fac/scripts/verify_network_fac.py`.
- Start every recipe from the healthy baseline. `link-failover` and `persistence` restore that baseline at the end.
- Treat every command as literal. Keep node names, IP addresses, and flags unchanged.
- Router commands run in FRR `vtysh` on `R1` to `R9`. Host commands run in VPCS on `PC1` to `PC9`.
- Run `cleanup` after an interrupted run.

## Proof and skip reporting

- Each run writes `doctor.json`, `<feature>.txt`, `<feature>.json`, and `summary.json` to `artifacts/verify-network-fac/<run-id>/`.
- The `.txt` transcript holds the node, the command, the time, and the full console output for every driven step. Polling reads go into the check details instead.
- The `.json` report holds every check with `ok` and `detail`.
- A feature passes only when every check in its `.json` report passes.
- If `doctor` fails, the feature reports the check `doctor healthy before driving` as failed. Do not report that feature as verified.
- Do not report a feature as verified through a different feature ID.

## Feature entry contract

Each feature file starts with an H1 title and one paragraph that describes the user-visible behavior. It then uses exactly four H2 sections in this order.

1. `Sub-features` lists short IDs with one line for each behavior.
2. `How to get to it (user POV)` lists every user entry point.
3. `Driving it with verify_network_fac.py` starts with `Preconditions:` and uses labeled bullets that pair each user action with an exact command and an observable result.
4. `Gotchas` lists traps that can waste or invalidate a verification run.

Keep implementation details out of the map. Name only user paths, stable handles, required state, commands, and observable proof.

## Features

- [OSPF multi-area routing](./ospf-multi-area-routing.md) is feature ID `ospf-multi-area`. It covers adjacencies, routes, interface roles, ABR area counts, and the LSDB on all 9 routers.
- [LAN end-to-end reachability](./lan-end-to-end-reachability.md) is feature ID `lan-reachability`. It covers VPCS addressing and all 36 distinct LAN pairs across areas.
- [Link failure convergence](./link-failure-convergence.md) is feature ID `link-failover`. It covers the fault on the `R1` to `R2` link, the backup path through `R3`, and recovery.
- [Config persistence](./config-persistence.md) is feature ID `persistence`. It covers a full stop and start of the 18 nodes with no new config.
