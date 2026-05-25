"""
graph.py – Core graph data structure for the Travel Planner.

Stores cities as nodes and routes as directed weighted edges.
Supports Dijkstra's, BFS, and DFS traversal.
"""

import heapq
from collections import defaultdict, deque


class Graph:
    """
    Weighted directed graph using an adjacency list.

    Each edge stores:
        weight  – numeric value used by Dijkstra (time, cost, or distance)
        mode    – transport mode ('plane' | 'bus' | …)
        label   – human-readable secondary info (e.g. cost when weight=time)
        notes   – raw source notes from the dataset
    """

    def __init__(self):
        # adjacency list: city -> list of (neighbour, weight, mode, label, notes)
        self._adj: dict[str, list] = defaultdict(list)
        self._nodes: set[str] = set()

    # ------------------------------------------------------------------
    # Building the graph
    # ------------------------------------------------------------------

    def add_node(self, city: str) -> None:
        self._nodes.add(city)

    def add_edge(
        self,
        src: str,
        dst: str,
        weight: float,
        mode: str = "",
        label: str = "",
        notes: str = "",
    ) -> None:
        """Add a directed edge from *src* to *dst*."""
        self._nodes.add(src)
        self._nodes.add(dst)
        self._adj[src].append((dst, weight, mode, label, notes))

    # ------------------------------------------------------------------
    # Basic accessors
    # ------------------------------------------------------------------

    @property
    def nodes(self) -> set[str]:
        return self._nodes

    def neighbours(self, city: str) -> list:
        """Return list of (neighbour, weight, mode, label, notes) tuples."""
        return self._adj.get(city, [])

    def __contains__(self, city: str) -> bool:
        return city in self._nodes

    # ------------------------------------------------------------------
    # Dijkstra's Algorithm – O((V + E) log V)
    # ------------------------------------------------------------------

    def dijkstra(self, source: str, target: str):
        """
        Find the shortest (min-weight) path from *source* to *target*.

        Returns
        -------
        (total_weight, path, edge_details)
            total_weight  – sum of weights along the path
            path          – ordered list of city names
            edge_details  – list of dicts with per-hop info
        Raises ValueError if either city is unknown or no path exists.
        """
        if source not in self._nodes:
            raise ValueError(f"Source city '{source}' not found in graph.")
        if target not in self._nodes:
            raise ValueError(f"Target city '{target}' not found in graph.")

        dist = {node: float("inf") for node in self._nodes}
        dist[source] = 0.0
        prev: dict[str, tuple | None] = {node: None for node in self._nodes}

        # min-heap: (tentative_distance, city)
        heap = [(0.0, source)]

        visited: set[str] = set()

        while heap:
            current_dist, current = heapq.heappop(heap)

            if current in visited:
                continue
            visited.add(current)

            if current == target:
                break

            for neighbour, weight, mode, label, notes in self.neighbours(current):
                new_dist = current_dist + weight
                if new_dist < dist[neighbour]:
                    dist[neighbour] = new_dist
                    prev[neighbour] = (current, weight, mode, label, notes)
                    heapq.heappush(heap, (new_dist, neighbour))

        if dist[target] == float("inf"):
            return None, [], []

        # Reconstruct path
        path = []
        edge_details = []
        node = target
        while node != source:
            path.append(node)
            parent, weight, mode, label, notes = prev[node]
            edge_details.append(
                {
                    "from": parent,
                    "to": node,
                    "weight": weight,
                    "mode": mode,
                    "label": label,
                    "notes": notes,
                }
            )
            node = parent
        path.append(source)
        path.reverse()
        edge_details.reverse()

        return dist[target], path, edge_details

    # ------------------------------------------------------------------
    # BFS – finds path with fewest hops (ignores weights)
    # ------------------------------------------------------------------

    def bfs(self, source: str, target: str):
        """
        Breadth-first search: path with the fewest stops.

        Returns (hop_count, path) or (None, []) if unreachable.
        """
        if source not in self._nodes or target not in self._nodes:
            return None, []

        visited = {source}
        queue = deque([(source, [source])])

        while queue:
            current, path = queue.popleft()
            if current == target:
                return len(path) - 1, path
            for neighbour, *_ in self.neighbours(current):
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append((neighbour, path + [neighbour]))

        return None, []

    # ------------------------------------------------------------------
    # DFS – explores all reachable cities (returns them)
    # ------------------------------------------------------------------

    def dfs(self, source: str) -> list[str]:
        """
        Depth-first traversal from *source*.

        Returns the list of cities reachable from *source* in DFS order.
        """
        if source not in self._nodes:
            return []

        visited: list[str] = []
        seen: set[str] = set()
        stack = [source]

        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            visited.append(node)
            # Push neighbours in reverse so left-most is processed first
            for neighbour, *_ in reversed(self.neighbours(node)):
                if neighbour not in seen:
                    stack.append(neighbour)

        return visited

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------

    def stats(self) -> dict:
        edge_count = sum(len(v) for v in self._adj.values())
        return {"nodes": len(self._nodes), "edges": edge_count}
