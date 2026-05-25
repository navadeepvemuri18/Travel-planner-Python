"""
loader.py – Parse cities.csv and routes.csv and build a Graph.

cities.csv  columns: country, city, latitude, longitude
routes.csv  columns: from_city, to_city, mode, time_hrs, cost_usd, notes
"""

import csv
import math
from pathlib import Path
from graph import Graph

# Paths relative to this file
DATA_DIR = Path(__file__).parent
CITIES_FILE = DATA_DIR / "cities.csv"
ROUTES_FILE = DATA_DIR / "routes.csv"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km between two lat/lon points."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def load_cities(filepath: Path = CITIES_FILE) -> dict:
    """
    Return a dict mapping city_name -> {country, lat, lon}.
    Skips malformed rows.
    """
    cities = {}
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 4:
                continue
            country, city, lat, lon = row[0].strip(), row[1].strip(), row[2].strip(), row[3].strip()
            try:
                cities[city] = {
                    "country": country,
                    "lat": float(lat),
                    "lon": float(lon),
                }
            except ValueError:
                continue
    return cities


def load_graph(weight_by: str = "time") -> tuple[Graph, dict, dict]:
    """
    Build and return (graph, cities_meta, city_index).

    Parameters
    ----------
    weight_by : "time" | "cost" | "distance"
        Which metric to use as the Dijkstra edge weight.

    Returns
    -------
    graph       – populated Graph object
    cities_meta – city -> {country, lat, lon}
    city_index  – lower-case city name -> canonical city name (for lookup)
    """
    assert weight_by in ("time", "cost", "distance"), (
        "weight_by must be 'time', 'cost', or 'distance'"
    )

    cities_meta = load_cities()
    graph = Graph()

    # Add all known cities as nodes
    for city in cities_meta:
        graph.add_node(city)

    # Build a lower-case index for fuzzy lookup
    city_index = {c.lower(): c for c in cities_meta}

    skipped = 0
    with open(ROUTES_FILE, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 5:
                skipped += 1
                continue
            from_city = row[0].strip()
            to_city   = row[1].strip()
            mode      = row[2].strip().lower() if len(row) > 2 else "unknown"
            notes     = row[5].strip() if len(row) > 5 else ""

            try:
                time_hrs = float(row[3])
                cost_usd = float(row[4])
            except ValueError:
                skipped += 1
                continue

            # Compute distance if both cities have coordinates
            dist_km = 0.0
            meta_from = cities_meta.get(from_city)
            meta_to   = cities_meta.get(to_city)
            if meta_from and meta_to:
                dist_km = haversine_km(
                    meta_from["lat"], meta_from["lon"],
                    meta_to["lat"],   meta_to["lon"],
                )

            if weight_by == "time":
                weight = time_hrs
                label  = f"${cost_usd:.0f}"
            elif weight_by == "cost":
                weight = cost_usd
                label  = f"{time_hrs:.1f}h"
            else:  # distance
                weight = dist_km if dist_km > 0 else time_hrs * 800  # fallback estimate
                label  = f"{time_hrs:.1f}h / ${cost_usd:.0f}"

            graph.add_edge(
                from_city, to_city,
                weight=weight,
                mode=mode,
                label=label,
                notes=notes,
            )

    return graph, cities_meta, city_index
