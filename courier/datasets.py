"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
import csv
import json
import random
from .models import Parcel
from .graph import Graph


def generate_graph(n, seed=1, extra_edge_ratio=2):
    """Connected random graph: random spanning tree + extra edges."""
    rnd = random.Random(seed)
    g = Graph(n)
    edges = set()
    for v in range(1, n):
        u = rnd.randrange(0, v)
        w = rnd.randint(2, 20)
        g.add_edge(u, v, w); edges.add((u, v))
    for _ in range(n * extra_edge_ratio):
        u, v = rnd.sample(range(n), 2)
        if (min(u, v), max(u, v)) in edges:
            continue
        edges.add((min(u, v), max(u, v)))
        g.add_edge(u, v, rnd.randint(2, 20))
    return g


def generate_parcels(m, n_nodes, seed=1):
    rnd = random.Random(seed)
    return [Parcel(i + 1, rnd.randint(1, n_nodes - 1), rnd.randint(1, 15),
                   rnd.randint(1, 10), rnd.randint(1, 48)) for i in range(m)]


def save_parcels_csv(parcels, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pid", "dest", "weight", "priority", "deadline"])
        for p in parcels:
            w.writerow([p.pid, p.dest, p.weight, p.priority, p.deadline])


def load_parcels_csv(path):
    with open(path) as f:
        return [Parcel(**{k: int(v) for k, v in r.items()}) for r in csv.DictReader(f)]


def save_graph_json(g, path):
    edges = sorted({(min(u, v), max(u, v), w) for u in g.adj for v, w in g.adj[u]})
    with open(path, "w") as f:
        json.dump({"nodes": g.n, "edges": edges}, f)


def load_graph_json(path):
    with open(path) as f:
        d = json.load(f)
    g = Graph(d["nodes"])
    for u, v, w in d["edges"]:
        g.add_edge(u, v, w)
    return g
