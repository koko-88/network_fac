# Graph Report - network_project  (2026-12-07)

## Corpus Check
- 12 files · ~106,640 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 213 file(s) not represented in the graph (top: (none) 101, .log 54, .cfg 36)
- WARNING: 213 of 280 files seen (76%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 304 nodes · 707 edges · 11 communities (10 shown, 1 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 72 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4fb3939d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Verify network_fac
- verify_network_fac.py
- Practical Project: OSPF Routing Using GNS3 or EVE-NG
- connect
- Source Documents
- Consoles
- extract_json
- Gns3
- project.yml
- verification-report.md
- VariantRun

## God Nodes (most connected - your core abstractions)
1. `VariantSpec` - 32 edges
2. `Gns3` - 28 edges
3. `reconcile_variant()` - 27 edges
4. `Practical Project: OSPF Routing Using GNS3 or EVE-NG` - 25 edges
5. `Consoles` - 24 edges
6. `verify_ospf_routing()` - 21 edges
7. `plan_variant()` - 19 edges
8. `RouterSpec` - 17 edges
9. `verify_link_failover()` - 17 edges
10. `verify_persistence()` - 17 edges

## Surprising Connections (you probably didn't know these)
- `Faculty Project` --semantically_similar_to--> `Practical Project: OSPF Routing Using GNS3 or EVE-NG`  [INFERRED] [semantically similar]
  AGENTS.md → graphify-out/converted/Practical Project_cc437588.md
- `Verify network_fac and network_fac_single` --references--> `VariantSpec`  [INFERRED]
  .cursor/skills/verify-network-fac/SKILL.md → .cursor/skills/verify-network-fac/scripts/verify_network_fac.py
- `Open Questions` --conceptually_related_to--> `Link Failure Alternative Path`  [INFERRED]
  AGENTS.md → graphify-out/converted/Practical Project_cc437588.md
- `Practical Project: OSPF Routing Using GNS3 or EVE-NG` --references--> `Practical Project.docx`  [EXTRACTED]
  graphify-out/converted/Practical Project_cc437588.md → AGENTS.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Required OSPF Understanding** — graphify_out_converted_practical_project_cc437588_configuring_ospfv2, graphify_out_converted_practical_project_cc437588_ospf_neighbor_relationships, graphify_out_converted_practical_project_cc437588_single_area_ospf, graphify_out_converted_practical_project_cc437588_multi_area_ospf, graphify_out_converted_practical_project_cc437588_abr, graphify_out_converted_practical_project_cc437588_routing_tables, graphify_out_converted_practical_project_cc437588_ospf_metrics, graphify_out_converted_practical_project_cc437588_network_connectivity, graphify_out_converted_practical_project_cc437588_fault_recovery, graphify_out_converted_practical_project_cc437588_ospf_router_id, graphify_out_converted_practical_project_cc437588_lan_reachability [EXTRACTED 1.00]
- **Required OSPF Verification Outputs** — graphify_out_converted_practical_project_cc437588_show_ip_ospf_neighbor, graphify_out_converted_practical_project_cc437588_show_ip_route_ospf, graphify_out_converted_practical_project_cc437588_show_ip_ospf_interface_brief, graphify_out_converted_practical_project_cc437588_show_ip_protocols, graphify_out_converted_practical_project_cc437588_show_ip_ospf_database, graphify_out_converted_practical_project_cc437588_ping [EXTRACTED 1.00]
- **Three Routers per Area in Triangular Form** — graphify_out_converted_practical_project_cc437588_at_least_nine_routers_in_three_areas_with_one_lan_each, graphify_out_converted_practical_project_cc437588_backbone_area_a0, graphify_out_converted_practical_project_cc437588_area_a1, graphify_out_converted_practical_project_cc437588_area_a2, graphify_out_converted_practical_project_cc437588_triangular_router_connection [EXTRACTED 1.00]

## Communities (11 total, 1 thin omitted)

### Community 0 - "Verify network_fac"
Cohesion: 0.05
Nodes (37): Config persistence, Driving it with verify_network_fac.py, Gotchas, How to get to it (user POV), Sub-features, Driving it with verify_network_fac.py, Gotchas, How to get to it (user POV) (+29 more)

### Community 1 - "verify_network_fac.py"
Cohesion: 0.08
Nodes (43): area_id(), brief_name(), CanvasZoneSpec, configure_pc(), configure_router(), drawing_key(), expected_neighbor_ids(), Feature (+35 more)

### Community 2 - "Practical Project: OSPF Routing Using GNS3 or EVE-NG"
Cohesion: 0.07
Nodes (38): Faculty Project, graph.json, Open Questions, Practical Project.docx, 10-Mark Project Evaluation, ABR, All Will Be Asked, Area A1 (+30 more)

### Community 3 - "connect"
Cohesion: 0.12
Nodes (20): build_parser(), cell(), command_cleanup(), command_doctor(), command_launch(), command_reconcile(), command_verify(), connect() (+12 more)

### Community 4 - "Source Documents"
Cohesion: 0.17
Nodes (11): 1. بيئة العمل والتقنيات, 2. المتطلبات المعتمدة من ملف الدكتور, 3. تصميم الطوبولوجيا وتوزيع المناطق والمنافذ, 4. خطة العنونة المشتركة بين المشروعين, 5. سلوكيات النظام وقواعد الضبط والحفظ, 6. أوامر الفحص والمقارنة بين Multi-Area وSingle-Area, 7. سيناريو سقوط الوصلة بين R1 وR2, 8. قواعد الفريق والتقييم وتوثيق التحقق (+3 more)

### Community 5 - "Consoles"
Cohesion: 0.12
Nodes (27): adjacency_report(), cli_block(), Consoles, describe_route(), Evidence, loss_percent(), parse_neighbors(), parse_routes() (+19 more)

### Community 6 - "extract_json"
Cohesion: 0.24
Nodes (5): clean(), Console, ConsoleError, Dialect, parse_telnet()

### Community 7 - "Gns3"
Cohesion: 0.18
Nodes (21): apply_drawing_plan(), apply_link_plan(), apply_node_plan(), cleanup_variant(), create_node(), Gns3, Gns3Error, launch_variant() (+13 more)

### Community 8 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 10 - "VariantRun"
Cohesion: 0.39
Nodes (8): code_blocks(), column(), metric_table(), render_lan_reachability(), render_link_failover(), render_ospf_routing(), render_persistence(), VariantRun

## Ambiguous Edges - Review These
- `All Will Be Asked` → `Team of One to Four Students`  [AMBIGUOUS]
  graphify-out/converted/Practical Project_cc437588.md · relation: conceptually_related_to

## Knowledge Gaps
- **13 isolated node(s):** `ABR`, `Area A1`, `Area A2`, `Backbone Area A0`, `Configuring OSPFv2` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 103 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `VariantSpec` connect `verify_network_fac.py` to `Verify network_fac`, `connect`, `Consoles`, `Gns3`, `VariantRun`?**
  _High betweenness centrality (0.177) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `reconcile_variant()` (e.g. with `.call()` and `.drawings()`) actually correct?**
  _`reconcile_variant()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ABR`, `Area A1`, `Area A2` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Verify network_fac` be split into smaller, more focused modules?**
  _Cohesion score 0.046511627906976744 - nodes in this community are weakly interconnected._
- **Why does `Verify network_fac and network_fac_single` connect `Verify network_fac` to `verify_network_fac.py`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._
- **Should `verify_network_fac.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08395989974937343 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `All Will Be Asked` and `Team of One to Four Students`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._