"""
main.py
=======
AI-Based Network Pathfinding & Attack Simulation System
Course: Artificial Intelligence (CSC 262)
Instructor: Zeenat Zulfiqar — BCS-4C, BCS-8A, BCS-4B

Real-world Scenario: APT Attack Path Simulation on Islamabad Cyber Infrastructure
"""

import os
import sys
import time

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.columns import Columns
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.rule import Rule
from rich import box

from algorithms import bfs, dfs, ucs, a_star, hill_climbing, minimax_alpha_beta
from network_data import (GRAPH, NODE_LABELS, NODE_POSITIONS,
                          START_NODE, GOAL_NODE,
                          SCENARIO_TITLE, SCENARIO_DESC)
from visualizer import draw_network

console = Console()

ALGO_STYLES = {
    "BFS":           "cyan",
    "DFS":           "yellow",
    "UCS":           "green",
    "A*":            "magenta",
    "Hill Climbing": "red",
    "Minimax+AB":    "bright_yellow",
}


# ──────────────────────────────────────────────
#  BANNER
# ──────────────────────────────────────────────
def print_banner():
    console.print()
    banner = Text()
    banner.append("  ╔══════════════════════════════════════════════════════╗\n", style="cyan")
    banner.append("  ║   ", style="cyan")
    banner.append("NetAttack AI Simulator", style="bold white")
    banner.append(" v1.0                      ║\n", style="cyan")
    banner.append("  ║   AI-Based Network Pathfinding & Attack Simulation   ║\n", style="cyan")
    banner.append("  ║   Course: CSC 262 · Instructor: Zeenat Zulfiqar      ║\n", style="dim cyan")
    banner.append("  ║   BCS-4C · BCS-8A · BCS-4B                          ║\n", style="dim cyan")
    banner.append("  ╚══════════════════════════════════════════════════════╝\n", style="cyan")
    console.print(banner)


# ──────────────────────────────────────────────
#  SCENARIO INFO
# ──────────────────────────────────────────────
def print_scenario():
    console.print(Panel(
        f"[bold cyan]{SCENARIO_TITLE}[/bold cyan]\n\n"
        f"[dim]{SCENARIO_DESC}[/dim]\n\n"
        f"[green]▶ Start Node:[/green] [bold]{NODE_LABELS[START_NODE]}[/bold] ({START_NODE})\n"
        f"[red]▶ Goal Node :[/red] [bold]{NODE_LABELS[GOAL_NODE]}[/bold] ({GOAL_NODE})\n"
        f"[white]▶ Nodes     :[/white] {len(NODE_LABELS)} network entities\n"
        f"[white]▶ Edges     :[/white] {sum(len(v) for v in GRAPH.values()) // 2} communication links",
        title="[bold yellow]🔴 SCENARIO BRIEFING[/bold yellow]",
        border_style="cyan",
        padding=(1, 2)
    ))


# ──────────────────────────────────────────────
#  NETWORK MAP (text)
# ──────────────────────────────────────────────
def print_network_table():
    console.print(Rule("[bold cyan]Network Topology[/bold cyan]"))
    t = Table(box=box.SIMPLE_HEAVY, header_style="bold cyan",
              show_lines=True, style="dim")
    t.add_column("ID",    style="yellow",   width=5)
    t.add_column("Node",  style="white",    width=28)
    t.add_column("Type",  style="dim",      width=10)
    t.add_column("Connected To (ID · Cost)", style="cyan", width=40)

    for nid, label in NODE_LABELS.items():
        tag = ""
        if nid == START_NODE: tag = " [green](START)[/green]"
        elif nid == GOAL_NODE: tag = " [red](GOAL)[/red]"

        nbrs = []
        for nbr, data in GRAPH.get(nid, {}).items():
            nbrs.append(f"{nbr}:{data['weight']}")

        t.add_row(nid, label + tag, "node", "  ·  ".join(nbrs))

    console.print(t)


# ──────────────────────────────────────────────
#  RUN ONE ALGORITHM
# ──────────────────────────────────────────────
def run_one(algo_name: str, result, show_notes=True):
    style = ALGO_STYLES.get(result.algorithm, "white")

    if result.found and result.path:
        path_str = " → ".join(
            f"[{style}]{NODE_LABELS[n]}[/{style}]" for n in result.path
        )
    elif result.found:
        path_str = f"[{style}]Score: {result.total_cost}[/{style}]"
    else:
        path_str = "[red]NO PATH FOUND[/red]"

    cost_str  = f"[yellow]{result.total_cost}[/yellow]"
    exp_str   = f"[white]{result.nodes_expanded}[/white]"
    time_str  = f"[green]{result.exec_time_ms} ms[/green]"

    console.print(f"\n  [bold {style}]▶ {result.algorithm}[/bold {style}]")
    console.print(f"    Path       : {path_str}")
    console.print(f"    Total Cost : {cost_str}")
    console.print(f"    Expanded   : {exp_str} nodes")
    console.print(f"    Exec Time  : {time_str}")

    if show_notes and result.notes:
        console.print(f"    [dim]ℹ  {result.notes}[/dim]")


# ──────────────────────────────────────────────
#  COMPARISON TABLE
# ──────────────────────────────────────────────
def print_comparison_table(results: list):
    console.print()
    console.print(Rule("[bold yellow]📊 Empirical Comparison Table[/bold yellow]"))

    t = Table(box=box.DOUBLE_EDGE, header_style="bold white",
              show_lines=True, title="Algorithm Performance — Same Network Scenario")

    t.add_column("Algorithm",     style="bold",  width=16)
    t.add_column("Path Found",    width=8,  justify="center")
    t.add_column("Discovered Path", width=50)
    t.add_column("Total Cost",    width=11, justify="right")
    t.add_column("Nodes Exp.",    width=10, justify="right")
    t.add_column("Time (ms)",     width=10, justify="right")

    # Highlight best cost
    valid = [r for r in results if r.found and r.path]
    best_cost = min((r.total_cost for r in valid), default=None)
    best_exp  = min((r.nodes_expanded for r in valid), default=None)

    for res in results:
        style = ALGO_STYLES.get(res.algorithm, "white")
        found_sym = "[green]✔[/green]" if res.found else "[red]✗[/red]"

        if res.path:
            path_disp = " → ".join(NODE_LABELS[n].split("-")[0] for n in res.path)
            if len(path_disp) > 48: path_disp = path_disp[:45] + "..."
        else:
            path_disp = "[dim]N/A (adversarial score)[/dim]" if res.found else "[red]No path[/red]"

        cost_fmt = f"[yellow bold]{res.total_cost}[/yellow bold]" \
            if (res.total_cost == best_cost and res.path) \
            else str(res.total_cost)

        exp_fmt = f"[green bold]{res.nodes_expanded}[/green bold]" \
            if (res.nodes_expanded == best_exp and res.path) \
            else str(res.nodes_expanded)

        t.add_row(
            f"[{style}]{res.algorithm}[/{style}]",
            found_sym,
            path_disp,
            cost_fmt,
            exp_fmt,
            str(res.exec_time_ms),
        )

    console.print(t)
    console.print("  [dim]★ Best Cost and ★ Fewest Nodes Expanded are highlighted.[/dim]")


# ──────────────────────────────────────────────
#  ANALYSIS REPORT
# ──────────────────────────────────────────────
def print_analysis(results: list):
    console.print()
    console.print(Rule("[bold cyan]🔬 Comparative Analysis Report[/bold cyan]"))

    valid = [r for r in results if r.path and r.found]
    if not valid:
        console.print("[red]No valid paths found for analysis.[/red]")
        return

    best_cost = min(valid, key=lambda r: r.total_cost)
    best_exp  = min(valid, key=lambda r: r.nodes_expanded)
    fastest   = min(results, key=lambda r: r.exec_time_ms)

    report = Panel(
        f"[bold green]Optimal Path (Lowest Cost):[/bold green] "
        f"[cyan]{best_cost.algorithm}[/cyan] — Cost = [yellow]{best_cost.total_cost}[/yellow]\n"
        f"  Path: {' → '.join(NODE_LABELS[n] for n in best_cost.path)}\n\n"

        f"[bold green]Most Efficient Search:[/bold green] "
        f"[cyan]{best_exp.algorithm}[/cyan] — Only [yellow]{best_exp.nodes_expanded}[/yellow] nodes expanded\n\n"

        f"[bold green]Fastest Execution:[/bold green] "
        f"[cyan]{fastest.algorithm}[/cyan] — [yellow]{fastest.exec_time_ms} ms[/yellow]\n\n"

        "[bold yellow]Key Observations:[/bold yellow]\n"
        "  [cyan]BFS[/cyan]       — Finds shortest hop-path, ignores weights. Good for unweighted.\n"
        "  [yellow]DFS[/yellow]       — Deep exploration, non-optimal. Fast on lucky runs.\n"
        "  [green]UCS[/green]       — Optimal for weighted graphs (like Dijkstra's).\n"
        "  [magenta]A*[/magenta]        — Optimal + efficient using Euclidean heuristic. Best balance.\n"
        "  [red]Hill Climb[/red] — Fast greedy, but susceptible to LOCAL MAXIMA traps.\n"
        "  [bright_yellow]Minimax[/bright_yellow]   — Models attacker vs defender. Alpha-Beta prunes redundant paths.\n\n"

        "[bold]Real-World Implication:[/bold]\n"
        "  [dim]A* best mimics how modern AI-driven attack tools (like MITRE ATT&CK automation)\n"
        "  plan lateral movement. Defenders should use Minimax-based IDS to predict next hops.[/dim]",
        title="[bold white]📋 Analysis Summary[/bold white]",
        border_style="dim cyan",
        padding=(1, 2)
    )
    console.print(report)


# ──────────────────────────────────────────────
#  INTERACTIVE MENU
# ──────────────────────────────────────────────
def interactive_menu(all_results):
    while True:
        console.print()
        console.print(Rule("[bold]Main Menu[/bold]"))
        console.print("  [cyan]1[/cyan] · Run single algorithm")
        console.print("  [cyan]2[/cyan] · Run ALL algorithms + comparison table")
        console.print("  [cyan]3[/cyan] · Show network map")
        console.print("  [cyan]4[/cyan] · Show analysis report")
        console.print("  [cyan]5[/cyan] · Save visualization (PNG)")
        console.print("  [cyan]6[/cyan] · Change start/goal node")
        console.print("  [cyan]0[/cyan] · Exit")
        console.print()

        choice = console.input("  [bold yellow]Select option ▶[/bold yellow] ").strip()

        if choice == "1":
            console.print("\n  Choose algorithm:")
            console.print("  [cyan]1[/cyan] BFS   [yellow]2[/yellow] DFS   [green]3[/green] UCS   "
                          "[magenta]4[/magenta] A*   [red]5[/red] Hill Climbing   [bright_yellow]6[/bright_yellow] Minimax+AB")
            a = console.input("  ▶ ").strip()
            res = run_selected(a)
            if res:
                run_one(res.algorithm, res)
                all_results[res.algorithm] = res

        elif choice == "2":
            run_all_and_compare(all_results)

        elif choice == "3":
            print_network_table()

        elif choice == "4":
            print_analysis(list(all_results.values()))

        elif choice == "5":
            save_visualization(list(all_results.values()))

        elif choice == "6":
            change_nodes()

        elif choice == "0":
            console.print("\n[cyan]Simulation terminated. Stay secure.[/cyan]\n")
            sys.exit(0)


def run_selected(choice):
    algo_map = {
        "1": ("BFS",           lambda: bfs(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS)),
        "2": ("DFS",           lambda: dfs(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS)),
        "3": ("UCS",           lambda: ucs(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS)),
        "4": ("A*",            lambda: a_star(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS, NODE_POSITIONS)),
        "5": ("Hill Climbing", lambda: hill_climbing(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS, NODE_POSITIONS)),
        "6": ("Minimax+AB",    lambda: minimax_alpha_beta(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS, NODE_POSITIONS)),
    }
    if choice not in algo_map:
        console.print("[red]Invalid choice.[/red]")
        return None

    name, fn = algo_map[choice]
    with Progress(SpinnerColumn(), TextColumn(f"[cyan]Running {name}..."),
                  transient=True) as p:
        p.add_task("", total=None)
        result = fn()
    return result


def run_all_and_compare(all_results):
    console.print()
    console.print(Rule("[bold cyan]Running All Algorithms[/bold cyan]"))

    algos = [
        ("BFS",           lambda: bfs(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS)),
        ("DFS",           lambda: dfs(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS)),
        ("UCS",           lambda: ucs(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS)),
        ("A*",            lambda: a_star(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS, NODE_POSITIONS)),
        ("Hill Climbing", lambda: hill_climbing(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS, NODE_POSITIONS)),
        ("Minimax+AB",    lambda: minimax_alpha_beta(GRAPH, START_NODE, GOAL_NODE, NODE_LABELS, NODE_POSITIONS)),
    ]

    results = []
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                  transient=True, console=console) as prog:
        for name, fn in algos:
            task = prog.add_task(f"[cyan]Running {name}...", total=None)
            res = fn()
            all_results[name] = res
            results.append(res)
            prog.update(task, completed=True)
            time.sleep(0.05)

    for res in results:
        run_one(res.algorithm, res, show_notes=True)

    print_comparison_table(results)
    print_analysis(results)


def save_visualization(results):
    console.print()
    os.makedirs("imgs", exist_ok=True)
    path = os.path.join("imgs", "network_attack_visualization.png")
    with Progress(SpinnerColumn(), TextColumn("[cyan]Generating network graph..."),
                  transient=True) as p:
        p.add_task("", total=None)
        saved = draw_network(results, save_path=path)
    console.print(f"[green]✔ Visualization saved:[/green] [bold]{saved}[/bold]")
    return saved


def change_nodes():
    global START_NODE, GOAL_NODE
    import network_data as nd
    console.print("\n  [bold]Available Nodes:[/bold]")
    for nid, lbl in NODE_LABELS.items():
        marker = ""
        if nid == nd.START_NODE: marker = " [green](START)[/green]"
        if nid == nd.GOAL_NODE:  marker = " [red](GOAL)[/red]"
        console.print(f"    {nid}: {lbl}{marker}")
    s = console.input("\n  New start node ID ▶ ").strip().upper()
    g = console.input("  New goal node ID  ▶ ").strip().upper()
    if s in NODE_LABELS and g in NODE_LABELS and s != g:
        nd.START_NODE = s
        nd.GOAL_NODE  = g
        import algorithms
        console.print(f"[green]✔ Start: {NODE_LABELS[s]}, Goal: {NODE_LABELS[g]}[/green]")
    else:
        console.print("[red]Invalid IDs or same node. No change.[/red]")


# ──────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────
def main():
    print_banner()
    print_scenario()
    print_network_table()

    all_results = {}

    console.print()
    console.print(Panel(
        "[bold cyan]Running all algorithms automatically...[/bold cyan]\n"
        "[dim]This demonstrates the full comparative analysis as required by the project.[/dim]",
        border_style="dim cyan", padding=(0, 2)
    ))

    run_all_and_compare(all_results)
    save_visualization(list(all_results.values()))

    interactive_menu(all_results)


if __name__ == "__main__":
    main()
