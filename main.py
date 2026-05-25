"""
main.py – Travel Planner CLI

Usage:
    python main.py

Features:
    1. Shortest path (Dijkstra) by time, cost, or distance
    2. Fewest-stops path (BFS)
    3. Explore reachable cities (DFS)
    4. List direct routes from a city
    5. City info lookup
"""

from loader import load_graph
from graph import Graph

# ANSI colour helpers (degrade gracefully on Windows)
try:
    import os
    _colours = os.name != "nt" or "ANSICON" in os.environ
except Exception:
    _colours = False

def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _colours else text

BOLD   = lambda t: _c("1", t)
CYAN   = lambda t: _c("96", t)
GREEN  = lambda t: _c("92", t)
YELLOW = lambda t: _c("93", t)
RED    = lambda t: _c("91", t)
DIM    = lambda t: _c("2", t)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def resolve_city(name: str, city_index: dict) -> str | None:
    """Return canonical city name, or None if not found."""
    # Exact match first
    if name in city_index.values():
        return name
    # Case-insensitive
    return city_index.get(name.strip().lower())


def print_header():
    print()
    print(BOLD(CYAN("╔══════════════════════════════════════════╗")))
    print(BOLD(CYAN("║        🌍  TRAVEL PLANNER  🌍            ║")))
    print(BOLD(CYAN("║   Dijkstra · BFS · DFS  Route Finder     ║")))
    print(BOLD(CYAN("╚══════════════════════════════════════════╝")))
    print()


def print_route_result(total: float, path: list, details: list, unit: str):
    """Pretty-print a Dijkstra or BFS result."""
    if not path:
        print(RED("  No route found."))
        return

    print(GREEN(f"\n  ✔  Route found  ({len(path)-1} hop(s))"))
    print(f"  Total {unit}: {BOLD(f'{total:.2f}')}")
    print()

    for i, hop in enumerate(details):
        mode_icon = "✈" if hop["mode"] == "plane" else "🚌" if hop["mode"] == "bus" else "🚗"
        print(
            f"  {i+1:>2}. {BOLD(hop['from']):30s} → {BOLD(hop['to'])}"
        )
        print(
            f"       {mode_icon} {hop['mode']:6s}  |  "
            f"weight: {hop['weight']:.2f} {unit}  |  "
            f"extra: {hop['label']}"
        )
        if hop["notes"]:
            print(DIM(f"       notes: {hop['notes'][:80]}"))
    print()
    print(YELLOW("  Path: ") + " → ".join(path))
    print()


def menu_dijkstra(graph: Graph, city_index: dict, cities_meta: dict, weight_by: str):
    print(BOLD("\n── Dijkstra's Shortest Path ──"))
    src_raw = input("  Source city      : ").strip()
    dst_raw = input("  Destination city : ").strip()

    src = resolve_city(src_raw, city_index)
    dst = resolve_city(dst_raw, city_index)

    if not src:
        print(RED(f"  City '{src_raw}' not found."))
        return
    if not dst:
        print(RED(f"  City '{dst_raw}' not found."))
        return

    unit_map = {"time": "hours", "cost": "USD", "distance": "km"}
    unit = unit_map[weight_by]

    try:
        total, path, details = graph.dijkstra(src, dst)
    except ValueError as e:
        print(RED(f"  Error: {e}"))
        return

    if total is None:
        print(RED(f"  No route found between {src} and {dst}."))
        return

    print_route_result(total, path, details, unit)


def menu_bfs(graph: Graph, city_index: dict):
    print(BOLD("\n── BFS: Fewest Stops ──"))
    src_raw = input("  Source city      : ").strip()
    dst_raw = input("  Destination city : ").strip()

    src = resolve_city(src_raw, city_index)
    dst = resolve_city(dst_raw, city_index)

    if not src:
        print(RED(f"  City '{src_raw}' not found."))
        return
    if not dst:
        print(RED(f"  City '{dst_raw}' not found."))
        return

    hops, path = graph.bfs(src, dst)

    if hops is None:
        print(RED(f"  No route found between {src} and {dst}."))
        return

    print(GREEN(f"\n  ✔  Fewest-stops path: {hops} hop(s)"))
    print(YELLOW("  Path: ") + " → ".join(path))
    print()


def menu_dfs(graph: Graph, city_index: dict):
    print(BOLD("\n── DFS: Reachable Cities ──"))
    src_raw = input("  Start city : ").strip()

    src = resolve_city(src_raw, city_index)
    if not src:
        print(RED(f"  City '{src_raw}' not found."))
        return

    reachable = graph.dfs(src)
    print(GREEN(f"\n  {len(reachable)} cities reachable from {BOLD(src)}:"))
    # Print in columns of 4
    cols = 4
    for i, city in enumerate(reachable):
        end = "\n" if (i + 1) % cols == 0 else ""
        print(f"  {city:<35s}", end=end)
    print("\n")


def menu_direct_routes(graph: Graph, city_index: dict):
    print(BOLD("\n── Direct Routes from a City ──"))
    src_raw = input("  City : ").strip()

    src = resolve_city(src_raw, city_index)
    if not src:
        print(RED(f"  City '{src_raw}' not found."))
        return

    neighbours = graph.neighbours(src)
    if not neighbours:
        print(YELLOW(f"  No direct routes from {src}."))
        return

    print(f"\n  Direct routes from {BOLD(src)} ({len(neighbours)} route(s)):\n")
    for dst, weight, mode, label, notes in sorted(neighbours, key=lambda x: x[1]):
        icon = "✈" if mode == "plane" else "🚌"
        print(f"  {icon} {dst:<35s}  {mode:<6s}  weight={weight:.2f}  ({label})")
    print()


def menu_city_info(city_index: dict, cities_meta: dict):
    print(BOLD("\n── City Info ──"))
    raw = input("  City name : ").strip()
    city = resolve_city(raw, city_index)
    if not city:
        print(RED(f"  City '{raw}' not found."))
        return
    meta = cities_meta.get(city, {})
    print(f"\n  City    : {BOLD(city)}")
    print(f"  Country : {meta.get('country', 'N/A')}")
    print(f"  Lat/Lon : {meta.get('lat', 'N/A')}, {meta.get('lon', 'N/A')}")
    print()


def choose_weight() -> str:
    print(BOLD("\nOptimise routes by:"))
    print("  1. Travel time  (hours)")
    print("  2. Cost         (USD)")
    print("  3. Distance     (km)")
    while True:
        choice = input("  Choice [1/2/3]: ").strip()
        if choice == "1":
            return "time"
        elif choice == "2":
            return "cost"
        elif choice == "3":
            return "distance"
        print(RED("  Please enter 1, 2, or 3."))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    print_header()

    weight_by = choose_weight()
    print(f"\n  Loading graph (weight = {BOLD(weight_by)}) …", end="", flush=True)
    graph, cities_meta, city_index = load_graph(weight_by=weight_by)
    stats = graph.stats()
    print(GREEN(f"  done.  {stats['nodes']} cities, {stats['edges']} routes.\n"))

    MENU = {
        "1": ("Shortest path          (Dijkstra)", lambda: menu_dijkstra(graph, city_index, cities_meta, weight_by)),
        "2": ("Fewest stops           (BFS)",      lambda: menu_bfs(graph, city_index)),
        "3": ("Explore reachable cities (DFS)",    lambda: menu_dfs(graph, city_index)),
        "4": ("List direct routes from a city",    lambda: menu_direct_routes(graph, city_index)),
        "5": ("City info",                         lambda: menu_city_info(city_index, cities_meta)),
        "q": ("Quit",                              None),
    }

    while True:
        print(BOLD(CYAN("─── Main Menu ───────────────────────")))
        for key, (label, _) in MENU.items():
            print(f"  {BOLD(key)}.  {label}")
        print()
        choice = input("  Select option: ").strip().lower()
        if choice == "q":
            print(CYAN("\n  Safe travels! Goodbye. 🌏\n"))
            break
        if choice in MENU:
            _, action = MENU[choice]
            action()
        else:
            print(RED("  Invalid choice. Please try again.\n"))


if __name__ == "__main__":
    main()
