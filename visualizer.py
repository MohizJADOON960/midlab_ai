"""
visualizer.py
=============
Network graph visualizer using Matplotlib + NetworkX (for layout only).
Saves PNG output of the network topology with highlighted attack paths.
"""

import matplotlib
matplotlib.use('Agg')  # non-interactive backend for server/colab
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from network_data import GRAPH, NODE_LABELS, NODE_POSITIONS, START_NODE, GOAL_NODE


# Color scheme
COLORS = {
    "bg":      "#0a0f1a",
    "node":    "#1a3a5c",
    "start":   "#00c853",
    "goal":    "#ff1744",
    "path":    "#ffea00",
    "explored":"#37474f",
    "edge":    "#1e3a5c",
    "path_edge":"#ffea00",
    "text":    "#e0f0ff",
    "label":   "#80c8ff",
}

ALGO_COLORS = {
    "BFS":           "#00bcd4",
    "DFS":           "#ff9800",
    "UCS":           "#69f0ae",
    "A*":            "#ce93d8",
    "Hill Climbing": "#ff5722",
    "Minimax+AB":    "#ffd740",
}


def build_nx_graph():
    G = nx.Graph()
    for node in GRAPH:
        G.add_node(node)
    for n, nbrs in GRAPH.items():
        for m, data in nbrs.items():
            if not G.has_edge(n, m):
                G.add_edge(n, m, weight=data["weight"])
    return G


def draw_network(results: list = None, save_path: str = "network_topology.png"):
    """
    Draw the full network and overlay algorithm results as subplots.
    results: list of SearchResult objects
    """
    G = build_nx_graph()
    pos = {n: (x, y) for n, (x, y) in NODE_POSITIONS.items()}

    # Short display labels
    display_labels = {}
    for n, full in NODE_LABELS.items():
        parts = full.split("-")
        display_labels[n] = "\n".join(parts[:2]) if len(parts) > 2 else full.replace("-", "\n")

    valid_results = [r for r in (results or []) if r and r.path]
    n_plots = max(1, len(valid_results)) + 1  # +1 for overview
    cols = min(3, n_plots)
    rows = (n_plots + cols - 1) // cols

    fig = plt.figure(figsize=(cols * 7, rows * 6))
    fig.patch.set_facecolor(COLORS["bg"])

    fig.suptitle(
        "AI Network Attack Simulation — Islamabad Cyber Infrastructure",
        color=COLORS["text"], fontsize=14, fontweight='bold', y=1.0
    )

    # ── Plot 1: Full topology overview ──
    ax0 = fig.add_subplot(rows, cols, 1)
    _draw_base(ax0, G, pos, display_labels, title="Network Topology Overview")

    # ── Subsequent plots: one per algorithm ──
    for i, res in enumerate(valid_results):
        ax = fig.add_subplot(rows, cols, i + 2)
        color = ALGO_COLORS.get(res.algorithm, "#ffffff")
        _draw_base(ax, G, pos, display_labels,
                   highlight_path=res.path,
                   title=f"{res.algorithm}",
                   path_color=color)

        # Annotation box
        info = (f"Cost: {res.total_cost}  |  "
                f"Expanded: {res.nodes_expanded}  |  "
                f"Time: {res.exec_time_ms}ms")
        ax.set_xlabel(info, color=color, fontsize=8, labelpad=6)

    plt.tight_layout(pad=2.0)
    plt.savefig(save_path, dpi=130, bbox_inches='tight',
                facecolor=COLORS["bg"], edgecolor='none')
    plt.close()
    return save_path


def _draw_base(ax, G, pos, display_labels,
               highlight_path=None, title="", path_color="#ffea00"):
    ax.set_facecolor(COLORS["bg"])
    ax.set_title(title, color=COLORS["text"], fontsize=10, fontweight='bold', pad=8)
    ax.axis('off')

    # Determine path edges
    path_edges = set()
    if highlight_path:
        for i in range(len(highlight_path) - 1):
            a, b = highlight_path[i], highlight_path[i+1]
            path_edges.add((a, b)); path_edges.add((b, a))

    # Draw regular edges
    regular_edges = [(u, v) for u, v in G.edges()
                     if (u, v) not in path_edges and (v, u) not in path_edges]
    nx.draw_networkx_edges(G, pos, edgelist=regular_edges, ax=ax,
                           edge_color=COLORS["edge"], width=1.2, alpha=0.6)

    # Draw path edges
    if path_edges:
        pe_list = [(u, v) for u, v in G.edges()
                   if (u, v) in path_edges or (v, u) in path_edges]
        nx.draw_networkx_edges(G, pos, edgelist=pe_list, ax=ax,
                               edge_color=path_color, width=3.5, alpha=0.95)

    # Node colors
    node_colors = []
    for n in G.nodes():
        if n == START_NODE:          node_colors.append(COLORS["start"])
        elif n == GOAL_NODE:         node_colors.append(COLORS["goal"])
        elif highlight_path and n in highlight_path:
            node_colors.append(path_color)
        else:                        node_colors.append(COLORS["node"])

    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors,
                           node_size=900, alpha=0.95)

    # Labels
    nx.draw_networkx_labels(G, pos, labels=display_labels, ax=ax,
                            font_color=COLORS["text"], font_size=5.5,
                            font_weight='bold')

    # Edge weights
    edge_labels = {(u, v): G[u][v]['weight'] for u, v in G.edges()}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=ax,
                                 font_color="#4a8ab0", font_size=6.5,
                                 bbox=dict(boxstyle='round,pad=0.1',
                                           facecolor='#0a0f1a', alpha=0.7))

    # Path step numbers
    if highlight_path:
        for step, nid in enumerate(highlight_path):
            x, y = pos[nid]
            ax.annotate(str(step + 1), (x, y),
                        fontsize=8, color="#000", fontweight='bold',
                        ha='center', va='center')

    # Legend
    patches = [
        mpatches.Patch(color=COLORS["start"], label=f"Start: {NODE_LABELS[START_NODE]}"),
        mpatches.Patch(color=COLORS["goal"],  label=f"Goal: {NODE_LABELS[GOAL_NODE]}"),
    ]
    if highlight_path:
        patches.append(mpatches.Patch(color=path_color, label="Attack Path"))
    ax.legend(handles=patches, loc='lower left', fontsize=6,
              facecolor='#0a1525', edgecolor='#1e3a5c',
              labelcolor=COLORS["text"], framealpha=0.8)
