# Graph Report - network_project  (2026-12-01)

## Corpus Check
- 28 files · ~60,932 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 1, .tsv 1, .gns3 1)

## Summary
- 217 nodes · 474 edges · 7 communities
- Extraction: 88% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 54 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Verify network_fac
- verify_network_fac.py
- Practical Project: OSPF Routing Using GNS3 or EVE-NG
- command_reconcile
- Source Documents
- Consoles
- extract_json

## God Nodes (most connected - your core abstractions)
1. `Consoles` - 26 edges
2. `Practical Project: OSPF Routing Using GNS3 or EVE-NG` - 25 edges
3. `command_reconcile()` - 22 edges
4. `Gns3` - 18 edges
5. `verify_persistence()` - 16 edges
6. `RouterSpec` - 15 edges
7. `run_doctor()` - 15 edges
8. `Evidence` - 14 edges
9. `verify_link_failover()` - 14 edges
10. `show()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `Doctor` --references--> `show()`  [INFERRED]
  .cursor/skills/verify-network-fac/SKILL.md → .cursor/skills/verify-network-fac/scripts/verify_network_fac.py
- `Faculty Project` --semantically_similar_to--> `Practical Project: OSPF Routing Using GNS3 or EVE-NG`  [INFERRED] [semantically similar]
  AGENTS.md → graphify-out/converted/Practical Project_cc437588.md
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

## Communities (7 total, 0 thin omitted)

### Community 0 - "Verify network_fac"
Cohesion: 0.05
Nodes (36): Config persistence, Driving it with verify_network_fac.py, Gotchas, How to get to it (user POV), Sub-features, Driving it with verify_network_fac.py, Gotchas, How to get to it (user POV) (+28 more)

### Community 1 - "verify_network_fac.py"
Cohesion: 0.10
Nodes (32): adjacency_report(), area_id(), CanvasZoneSpec, configure_pc(), configure_router(), drawing_key(), expected_neighbor_ids(), interface_problems() (+24 more)

### Community 2 - "Practical Project: OSPF Routing Using GNS3 or EVE-NG"
Cohesion: 0.07
Nodes (38): Faculty Project, graph.json, Open Questions, Practical Project.docx, 10-Mark Project Evaluation, ABR, All Will Be Asked, Area A1 (+30 more)

### Community 3 - "command_reconcile"
Cohesion: 0.13
Nodes (20): apply_drawing_plan(), apply_link_plan(), apply_node_plan(), build_parser(), command_cleanup(), command_doctor(), command_launch(), command_reconcile() (+12 more)

### Community 4 - "Source Documents"
Cohesion: 0.17
Nodes (11): 1. بيئة العمل والتقنيات, 2. المتطلبات المعتمدة من ملف الدكتور, 3. تصميم الطوبولوجيا وتوزيع المناطق والمنافذ, 4. خطة العنونة الكاملة, 5. سلوكيات النظام وقواعد الضبط والحفظ, 6. أوامر الفحص ومعايير التحقق, 7. سيناريو سقوط الوصلة وإجابة السؤال الخامس, 8. قواعد الفريق والتقييم (+3 more)

### Community 5 - "Consoles"
Cohesion: 0.22
Nodes (14): command_verify(), Consoles, Evidence, now(), pc_config_ok(), ping_check(), ping_replies(), set_interface() (+6 more)

### Community 6 - "extract_json"
Cohesion: 0.13
Nodes (14): clean(), Console, ConsoleError, Dialect, extract_json(), Gns3Error, parse_telnet(), poll() (+6 more)

## Ambiguous Edges - Review These
- `All Will Be Asked` → `Team of One to Four Students`  [AMBIGUOUS]
  graphify-out/converted/Practical Project_cc437588.md · relation: conceptually_related_to

## Knowledge Gaps
- **13 isolated node(s):** `ABR`, `Area A1`, `Area A2`, `Backbone Area A0`, `Configuring OSPFv2` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 68 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `show()` connect `Consoles` to `Verify network_fac`, `verify_network_fac.py`?**
  _High betweenness centrality (0.216) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `verify_persistence()` (e.g. with `verify_network_fac.py` and `.close()`) actually correct?**
  _`verify_persistence()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ABR`, `Area A1`, `Area A2` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Verify network_fac` be split into smaller, more focused modules?**
  _Cohesion score 0.047619047619047616 - nodes in this community are weakly interconnected._
- **Why does `Doctor` connect `Verify network_fac` to `Consoles`?**
  _High betweenness centrality (0.212) - this node is a cross-community bridge._
- **Should `verify_network_fac.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09634146341463415 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `All Will Be Asked` and `Team of One to Four Students`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._