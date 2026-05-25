# 🌍 Travel Planner — Graph-Based Route Finder

A Python CLI application that finds optimal travel routes between world cities using classic graph algorithms. Built on ~200 city nodes and ~1,978 real-world routes (planes and buses) sourced from a travel dataset.

---

## Features

| Feature | Algorithm | What it solves |
|---|---|---|
| **Shortest path** | Dijkstra's | Minimise time, cost, or distance |
| **Fewest stops** | BFS | Minimum layovers/hops |
| **Explore reachable cities** | DFS | All cities reachable from a source |
| **List direct routes** | Adjacency list | Instant neighbour lookup |
| **City info** | Dataset lookup | Country, latitude, longitude |

---

## Project Structure

```
travel_planner/
├── graph.py        # Graph data structure + Dijkstra, BFS, DFS
├── loader.py       # CSV parser → Graph builder (with Haversine distance)
├── main.py         # Interactive CLI
├── tests.py        # Unit + integration tests
├── cities.csv      # ~200 world capitals with coordinates
└── routes.csv      # ~1,978 real-world routes (plane/bus)
```

---

## Getting Started

**Requirements:** Python 3.10+ (no third-party packages needed)

```bash
# Clone the repo
git clone https://github.com/<your-username>/travel-planner.git
cd travel-planner

# Run the app
python main.py

# Run tests
python tests.py
```

---

## Usage Walkthrough

```
╔══════════════════════════════════════════╗
║        🌍  TRAVEL PLANNER  🌍            ║
║   Dijkstra · BFS · DFS  Route Finder     ║
╚══════════════════════════════════════════╝

Optimise routes by:
  1. Travel time  (hours)
  2. Cost         (USD)
  3. Distance     (km)
  Choice [1/2/3]: 1

Loading graph (weight = time) …  done.  338 cities, 1978 routes.

─── Main Menu ───────────────────────
  1.  Shortest path          (Dijkstra)
  2.  Fewest stops           (BFS)
  3.  Explore reachable cities (DFS)
  4.  List direct routes from a city
  5.  City info
  q.  Quit
```

### Example — Shortest path (by time)

```
Source city      : London
Destination city : Singapore

  ✔  Route found  (1 hop(s))
  Total hours: 13.00

   1. London                          → Singapore
       ✈ plane   |  weight: 13.00 hours  |  extra: $692
```

---

## Dataset

| File | Rows | Columns |
|---|---|---|
| `cities.csv` | 200 | country, city, latitude, longitude |
| `routes.csv` | 1,978 | from, to, mode, time_hrs, cost_usd, notes |

Original data from [Dijkstra-Travel-Planner](https://github.com/sanjaynair/Dijkstra-Travel-Planner) by Sanjay Nair (University of Florida, 2013). Route information sourced from Momondo, Kayak, and Lonely Planet.

---

## Algorithms Implemented

### Dijkstra's Algorithm
- Time complexity: **O((V + E) log V)** using a min-heap (priority queue)
- Finds the globally optimal path when all edge weights are non-negative
- Weight can be travel time (hours), cost (USD), or great-circle distance (km)

### BFS (Breadth-First Search)
- Time complexity: **O(V + E)**
- Finds the path with the fewest hops regardless of edge weights
- Ideal when you want to minimise layovers/connections

### DFS (Depth-First Search)
- Time complexity: **O(V + E)**
- Explores all cities reachable from a source
- Implemented iteratively using an explicit stack

### Graph Representation
- **Adjacency list** — space-efficient for sparse graphs
- Directed and weighted edges
- Each edge stores: destination, weight, transport mode, secondary label, source notes

---

## Learning Outcomes

Working through this project covers:

- Graph theory: nodes, directed/undirected edges, weighted graphs
- Adjacency list representation and trade-offs vs adjacency matrix
- Priority queues and min-heaps for efficient shortest-path computation
- Dijkstra's algorithm — proof of correctness and implementation
- BFS for unweighted shortest paths
- DFS for reachability / connected components
- Real-world data wrangling: CSV parsing, missing values, fuzzy city name lookup
- Haversine formula for geographic distance

---

## Running Tests

```bash
python tests.py -v
```

Tests cover:
- Synthetic graph: Dijkstra correctness, BFS fewest-hops, DFS reachability
- Edge cases: same source/destination, unreachable nodes, unknown city names
- Haversine distance (London–Paris ≈ 341 km)
- Integration tests against the real dataset

---

## License

Educational use. Route data originally compiled for academic purposes.
