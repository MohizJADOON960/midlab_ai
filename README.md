# AI-Based Network Pathfinding & Attack Simulation System
**Course:** Artificial Intelligence (CSC 262)  
**Instructor:** Zeenat Zulfiqar  
**Sections:** BCS-4C, BCS-8A, BCS-4B

---

## Real-World Scenario
This project simulates a **nation-state APT (Advanced Persistent Threat)** attack on 
Pakistan's national cyber infrastructure. An attacker starts at a **compromised ISP edge 
router in Islamabad** and tries to reach the **NADRA National Database Server** through 
multiple hops across routers, firewalls, government networks, and cloud infrastructure.

Six AI search algorithms find and compare attack paths, while Minimax models the 
attacker-vs-defender game.

---

## How to Run

### Requirements
```
pip install rich matplotlib networkx tabulate
```

### Run the simulation
```bash
python main.py
```

---

## Project Structure
```
netattack_sim/
├── main.py          — Main CLI application (entry point)
├── algorithms.py    — All 6 AI algorithms from scratch
├── network_data.py  — Real-world network topology (14 nodes, 16 edges)
├── visualizer.py    — Matplotlib graph visualization
└── README.md        — This file
```

---

## Algorithms Implemented (from scratch)

| # | Algorithm | Type | Optimal? | Complete? |
|---|-----------|------|----------|-----------|
| 1 | **BFS** — Breadth-First Search | Uninformed | ✔ (unweighted) | ✔ |
| 2 | **DFS** — Depth-First Search | Uninformed | ✗ | ✔ |
| 3 | **UCS** — Uniform Cost Search | Informed | ✔ | ✔ |
| 4 | **A\*** — A-Star Search | Informed | ✔ | ✔ |
| 5 | **Hill Climbing** | Local Search | ✗ | ✗ (local maxima) |
| 6 | **Minimax + Alpha-Beta Pruning** | Adversarial | — | — |

---

## Network Nodes (Islamabad Cyber Infrastructure)

| ID | Node | Role |
|----|------|------|
| N0 | Compromised-ISP-Edge | **START (Attacker Entry)** |
| N1 | PTCL-Core-Router | ISP Backbone |
| N2 | Jazz-Backbone-Switch | ISP Backbone |
| N3 | COMSATS-University-Server | Academic |
| N4 | CUI-DMZ-Firewall | Perimeter Security |
| N5 | CUI-Internal-Web | Web Server |
| N6 | FIA-Cyber-Wing-Gateway | Government |
| N7 | MOI-Govt-Network | Government |
| N8 | NTC-Exchange | Telecom Exchange |
| N9 | NADRA-Proxy | NADRA Perimeter |
| N10 | NADRA-DB-Server | **GOAL (Target)** |
| N11 | PTA-Regulation-Node | Regulator |
| N12 | Cloudflare-CDN-Pakistan | CDN |
| N13 | AWS-AP-South-LB | Cloud |

Edge weights represent **attack difficulty / traversal cost** (1 = easy, 10 = hard).

---

## Output
- **Terminal:** Rich-formatted comparison table with all metrics
- **PNG:** `network_attack_visualization.png` — Visual graph with highlighted paths

---

## Learning Objectives Covered
- ✔ Model real-world network topographies using graph data structures
- ✔ Implement BFS, DFS, UCS, A*, Hill Climbing, Minimax+AB from scratch
- ✔ Analyze attack path discovery in cybersecurity context
- ✔ Evaluate algorithmic performance (cost, nodes expanded, execution time)
- ✔ Synthesize AI concepts into a practical real-world application
