"""
tests.py – Unit tests for Travel Planner

Run with:  python tests.py
"""

import unittest
from graph import Graph
from loader import load_graph, haversine_km


# ---------------------------------------------------------------------------
# Graph algorithm tests (synthetic data)
# ---------------------------------------------------------------------------

class TestGraph(unittest.TestCase):

    def setUp(self):
        """
        Simple weighted graph:

             A --1-- B --2-- C
             |               |
             4               1
             |               |
             D ------3------ E
        """
        self.g = Graph()
        for city in ["A", "B", "C", "D", "E"]:
            self.g.add_node(city)
        edges = [
            ("A", "B", 1), ("B", "C", 2), ("A", "D", 4),
            ("D", "E", 3), ("C", "E", 1),
        ]
        for s, d, w in edges:
            self.g.add_edge(s, d, w)

    # -- Dijkstra -----------------------------------------------------------

    def test_dijkstra_direct(self):
        total, path, _ = self.g.dijkstra("A", "B")
        self.assertAlmostEqual(total, 1.0)
        self.assertEqual(path, ["A", "B"])

    def test_dijkstra_shortest(self):
        # A→B→C→E = 1+2+1=4, A→D→E = 4+3=7; shortest is 4
        total, path, _ = self.g.dijkstra("A", "E")
        self.assertAlmostEqual(total, 4.0)
        self.assertEqual(path, ["A", "B", "C", "E"])

    def test_dijkstra_no_path(self):
        # E has no outgoing edges → cannot reach A
        total, path, details = self.g.dijkstra("E", "A")
        self.assertIsNone(total)
        self.assertEqual(path, [])

    def test_dijkstra_same_city(self):
        total, path, _ = self.g.dijkstra("A", "A")
        self.assertAlmostEqual(total, 0.0)
        self.assertEqual(path, ["A"])

    def test_dijkstra_unknown_city(self):
        with self.assertRaises(ValueError):
            self.g.dijkstra("A", "Z")

    # -- BFS ----------------------------------------------------------------

    def test_bfs_fewest_hops(self):
        # Direct path A→D is 1 hop even though weight=4
        hops, path = self.g.bfs("A", "D")
        self.assertEqual(hops, 1)
        self.assertEqual(path, ["A", "D"])

    def test_bfs_no_path(self):
        hops, path = self.g.bfs("E", "A")
        self.assertIsNone(hops)
        self.assertEqual(path, [])

    # -- DFS ----------------------------------------------------------------

    def test_dfs_reachable(self):
        reachable = self.g.dfs("A")
        self.assertIn("A", reachable)
        self.assertIn("E", reachable)
        self.assertEqual(len(reachable), 5)

    def test_dfs_from_sink(self):
        # E has no outgoing edges
        reachable = self.g.dfs("E")
        self.assertEqual(reachable, ["E"])

    # -- Stats --------------------------------------------------------------

    def test_stats(self):
        stats = self.g.stats()
        self.assertEqual(stats["nodes"], 5)
        self.assertEqual(stats["edges"], 5)


# ---------------------------------------------------------------------------
# Haversine distance test
# ---------------------------------------------------------------------------

class TestHaversine(unittest.TestCase):

    def test_london_paris(self):
        # London (51.5, -0.1), Paris (48.85, 2.35) ≈ 341 km
        d = haversine_km(51.5, -0.1, 48.85, 2.35)
        self.assertAlmostEqual(d, 341, delta=5)

    def test_same_point(self):
        self.assertAlmostEqual(haversine_km(0, 0, 0, 0), 0.0)


# ---------------------------------------------------------------------------
# Integration test – real dataset
# ---------------------------------------------------------------------------

class TestRealGraph(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.graph, cls.meta, cls.index = load_graph(weight_by="time")

    def test_graph_loaded(self):
        stats = self.graph.stats()
        self.assertGreater(stats["nodes"], 100)
        self.assertGreater(stats["edges"], 1000)

    def test_known_route(self):
        # Abu Dhabi → London exists in the dataset (direct edge)
        neighbours = {n for n, *_ in self.graph.neighbours("Abu Dhabi")}
        self.assertIn("London", neighbours)

    def test_dijkstra_real(self):
        total, path, details = self.graph.dijkstra("London", "Singapore")
        self.assertIsNotNone(total)
        self.assertGreater(len(path), 1)
        self.assertIn("London", path)
        self.assertIn("Singapore", path)

    def test_bfs_real(self):
        hops, path = self.graph.bfs("London", "Singapore")
        self.assertIsNotNone(hops)
        self.assertGreaterEqual(hops, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
