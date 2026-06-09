"""
algorithms.py
=============
Core AI Search Algorithms — from scratch (no networkx for search logic).
Implements: BFS, DFS, UCS, A*, Hill Climbing, Minimax + Alpha-Beta Pruning
"""

import heapq
import time
import math
from dataclasses import dataclass, field
from typing import Optional


# ─────────────────────────────────────────────
#  Result container
# ─────────────────────────────────────────────
@dataclass
class SearchResult:
    algorithm:      str
    path:           Optional[list]
    path_labels:    Optional[list]
    total_cost:     float
    nodes_expanded: int
    exec_time_ms:   float
    found:          bool
    notes:          str = ""


# ─────────────────────────────────────────────
#  Graph helpers
# ─────────────────────────────────────────────
def get_neighbors(graph: dict, node: str) -> list:
    """Return list of (neighbor_id, weight) tuples."""
    return [(nbr, data["weight"]) for nbr, data in graph.get(node, {}).items()]


def path_cost(graph: dict, path: list) -> float:
    cost = 0
    for i in range(len(path) - 1):
        nbrs = graph.get(path[i], {})
        cost += nbrs.get(path[i + 1], {}).get("weight", 0)
    return round(cost, 2)


def euclidean_heuristic(positions: dict, node: str, goal: str) -> float:
    """Straight-line distance heuristic for A*."""
    if node not in positions or goal not in positions:
        return 0
    x1, y1 = positions[node]
    x2, y2 = positions[goal]
    return round(math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2), 4)


# ─────────────────────────────────────────────
#  1. BFS — Breadth-First Search
# ─────────────────────────────────────────────
def bfs(graph: dict, start: str, goal: str, node_labels: dict) -> SearchResult:
    t0 = time.perf_counter()
    queue = [[start]]
    visited = {start}
    expanded = []

    while queue:
        path = queue.pop(0)
        current = path[-1]
        expanded.append(current)

        if current == goal:
            cost = path_cost(graph, path)
            t1 = time.perf_counter()
            return SearchResult(
                algorithm="BFS",
                path=path,
                path_labels=[node_labels[n] for n in path],
                total_cost=cost,
                nodes_expanded=len(expanded),
                exec_time_ms=round((t1 - t0) * 1000, 4),
                found=True,
                notes="Optimal for unweighted graphs. Guarantees shortest hops."
            )

        for nbr, _ in get_neighbors(graph, current):
            if nbr not in visited:
                visited.add(nbr)
                queue.append(path + [nbr])

    t1 = time.perf_counter()
    return SearchResult("BFS", None, None, float('inf'), len(expanded),
                        round((t1-t0)*1000,4), False, "No path found.")


# ─────────────────────────────────────────────
#  2. DFS — Depth-First Search
# ─────────────────────────────────────────────
def dfs(graph: dict, start: str, goal: str, node_labels: dict) -> SearchResult:
    t0 = time.perf_counter()
    stack = [[start]]
    visited = set()
    expanded = []

    while stack:
        path = stack.pop()
        current = path[-1]

        if current in visited:
            continue
        visited.add(current)
        expanded.append(current)

        if current == goal:
            cost = path_cost(graph, path)
            t1 = time.perf_counter()
            return SearchResult(
                algorithm="DFS",
                path=path,
                path_labels=[node_labels[n] for n in path],
                total_cost=cost,
                nodes_expanded=len(expanded),
                exec_time_ms=round((t1 - t0) * 1000, 4),
                found=True,
                notes="Not guaranteed optimal. Fast for deep solutions."
            )

        for nbr, _ in get_neighbors(graph, current):
            if nbr not in visited:
                stack.append(path + [nbr])

    t1 = time.perf_counter()
    return SearchResult("DFS", None, None, float('inf'), len(expanded),
                        round((t1-t0)*1000,4), False, "No path found.")


# ─────────────────────────────────────────────
#  3. UCS — Uniform Cost Search
# ─────────────────────────────────────────────
def ucs(graph: dict, start: str, goal: str, node_labels: dict) -> SearchResult:
    t0 = time.perf_counter()
    # (cost, path)
    heap = [(0, [start])]
    visited = {}
    expanded = []
    counter = 0  # tie-breaker

    while heap:
        cost, path = heapq.heappop(heap)
        current = path[-1]

        if current in visited:
            continue
        visited[current] = cost
        expanded.append(current)

        if current == goal:
            t1 = time.perf_counter()
            return SearchResult(
                algorithm="UCS",
                path=path,
                path_labels=[node_labels[n] for n in path],
                total_cost=round(cost, 2),
                nodes_expanded=len(expanded),
                exec_time_ms=round((t1 - t0) * 1000, 4),
                found=True,
                notes="Optimal for weighted graphs. Explores by cumulative cost."
            )

        for nbr, w in get_neighbors(graph, current):
            if nbr not in visited:
                counter += 1
                heapq.heappush(heap, (cost + w, path + [nbr]))

    t1 = time.perf_counter()
    return SearchResult("UCS", None, None, float('inf'), len(expanded),
                        round((t1-t0)*1000,4), False, "No path found.")


# ─────────────────────────────────────────────
#  4. A* Search
# ─────────────────────────────────────────────
def a_star(graph: dict, start: str, goal: str,
           node_labels: dict, positions: dict) -> SearchResult:
    t0 = time.perf_counter()

    def h(n): return euclidean_heuristic(positions, n, goal)

    heap = [(h(start), 0, 0, [start])]
    g_score = {start: 0}
    expanded = []
    counter = 0

    while heap:
        f, g, _, path = heapq.heappop(heap)
        current = path[-1]

        if current in expanded:
            continue
        expanded.append(current)

        if current == goal:
            t1 = time.perf_counter()
            return SearchResult(
                algorithm="A*",
                path=path,
                path_labels=[node_labels[n] for n in path],
                total_cost=round(g, 2),
                nodes_expanded=len(expanded),
                exec_time_ms=round((t1 - t0) * 1000, 4),
                found=True,
                notes=f"Optimal & efficient. Heuristic = Euclidean distance. h(start)={h(start):.2f}"
            )

        for nbr, w in get_neighbors(graph, current):
            new_g = g + w
            if nbr not in g_score or new_g < g_score[nbr]:
                g_score[nbr] = new_g
                counter += 1
                heapq.heappush(heap, (new_g + h(nbr), new_g, counter, path + [nbr]))

    t1 = time.perf_counter()
    return SearchResult("A*", None, None, float('inf'), len(expanded),
                        round((t1-t0)*1000,4), False, "No path found.")


# ─────────────────────────────────────────────
#  5. Hill Climbing (Local Search)
# ─────────────────────────────────────────────
def hill_climbing(graph: dict, start: str, goal: str,
                  node_labels: dict, positions: dict) -> SearchResult:
    t0 = time.perf_counter()

    def h(n): return euclidean_heuristic(positions, n, goal)

    current = start
    path = [current]
    visited = {current}
    expanded = [current]
    trapped = False

    while current != goal:
        neighbors = [(nbr, w) for nbr, w in get_neighbors(graph, current)
                     if nbr not in visited]

        if not neighbors:
            trapped = True
            break

        # Greedy: pick neighbor with lowest heuristic to goal
        best = min(neighbors, key=lambda x: h(x[0]))

        if h(best[0]) >= h(current):
            trapped = True  # Local maximum — can't improve
            break

        current = best[0]
        path.append(current)
        visited.add(current)
        expanded.append(current)

        if len(path) > len(graph) + 5:
            trapped = True
            break

    cost = path_cost(graph, path)
    found = (current == goal)
    note = ""
    if trapped:
        note = (f"⚠ TRAPPED at LOCAL MAXIMUM at '{node_labels.get(current, current)}'! "
                f"No better neighbor exists. Hill Climbing fails here — "
                f"requires random restart or simulated annealing to escape.")
    else:
        note = "Reached goal via greedy local improvement. Fast but not always optimal."

    t1 = time.perf_counter()
    return SearchResult(
        algorithm="Hill Climbing",
        path=path if found else path,
        path_labels=[node_labels[n] for n in path],
        total_cost=round(cost, 2),
        nodes_expanded=len(expanded),
        exec_time_ms=round((t1 - t0) * 1000, 4),
        found=found,
        notes=note
    )


# ─────────────────────────────────────────────
#  6. Minimax + Alpha-Beta Pruning
# ─────────────────────────────────────────────
_minimax_stats = {"nodes_visited": 0, "prunes": 0}


def minimax_alpha_beta(graph: dict, start: str, goal: str,
                       node_labels: dict, positions: dict,
                       max_depth: int = 6) -> SearchResult:
    t0 = time.perf_counter()
    _minimax_stats["nodes_visited"] = 0
    _minimax_stats["prunes"] = 0

    def h(n): return euclidean_heuristic(positions, n, goal)

    def minimax(node, depth, alpha, beta, is_maximizer, visited):
        _minimax_stats["nodes_visited"] += 1

        if depth == 0 or node == goal:
            return -h(node)  # negative: lower h = better for attacker

        neighbors = [nbr for nbr, _ in get_neighbors(graph, node)
                     if nbr not in visited]

        if not neighbors:
            return -h(node)

        new_visited = visited | {node}

        if is_maximizer:
            max_eval = float('-inf')
            for nbr in neighbors:
                val = minimax(nbr, depth - 1, alpha, beta, False, new_visited)
                max_eval = max(max_eval, val)
                alpha = max(alpha, val)
                if beta <= alpha:
                    _minimax_stats["prunes"] += 1
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for nbr in neighbors:
                val = minimax(nbr, depth - 1, alpha, beta, True, new_visited)
                min_eval = min(min_eval, val)
                beta = min(beta, val)
                if beta <= alpha:
                    _minimax_stats["prunes"] += 1
                    break
            return min_eval

    score = minimax(start, max_depth, float('-inf'), float('inf'), True, {start})

    t1 = time.perf_counter()
    notes = (
        f"Attacker (Maximizer) vs Defender (Minimizer). "
        f"Minimax score={score:.4f}. "
        f"Alpha-Beta pruned {_minimax_stats['prunes']} branches "
        f"(visited {_minimax_stats['nodes_visited']} nodes vs "
        f"~{2**max_depth} without pruning). "
        f"Depth={max_depth}."
    )

    return SearchResult(
        algorithm="Minimax+AB",
        path=None,
        path_labels=None,
        total_cost=round(score, 4),
        nodes_expanded=_minimax_stats["nodes_visited"],
        exec_time_ms=round((t1 - t0) * 1000, 4),
        found=True,
        notes=notes
    )
