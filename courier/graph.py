"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
import heapq
import math

INF = math.inf


class Graph:
    """Undirected weighted customer graph stored as an adjacency list.
    Node 0 is the depot (courier hub)."""

    def __init__(self, n):
        self.n = n
        self.adj = {i: [] for i in range(n)}

    def add_edge(self, u, v, w):
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))


def dijkstra(g, src):
    """Binary-heap Dijkstra. Time O((V+E) log V), Space O(V).
    Returns (dist, parent)."""
    dist = {i: INF for i in range(g.n)}
    parent = {i: None for i in range(g.n)}
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in g.adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(pq, (dist[v], v))
    return dist, parent


def path_to(parent, dst):
    p = []
    while dst is not None:
        p.append(dst); dst = parent[dst]
    return p[::-1]


def nearest_neighbor_tsp(g, stops, depot=0):
    """Nearest-neighbour TSP approximation on shortest-path distances.
    Starts and ends at the depot. Time O(k * (V+E) log V) with k stops
    (one Dijkstra per stop) + O(k^2) for the greedy walk.
    Returns (route, total_length, legs) ; legs = list of (u, v, dist, path)."""
    stops = sorted(set(stops) - {depot})
    nodes = [depot] + stops
    sp = {u: dijkstra(g, u) for u in nodes}        # all-pairs among needed nodes
    route, total, legs = [depot], 0, []
    cur, left = depot, set(stops)
    while left:
        nxt = min(left, key=lambda v: (sp[cur][0][v], v))
        d = sp[cur][0][nxt]
        legs.append((cur, nxt, d, path_to(sp[cur][1], nxt)))
        total += d; route.append(nxt); left.remove(nxt); cur = nxt
    d = sp[cur][0][depot]
    legs.append((cur, depot, d, path_to(sp[cur][1], depot)))
    total += d; route.append(depot)
    return route, total, legs


def brute_force_tsp(g, stops, depot=0):
    """Exact TSP (only for tiny k) - used to measure approximation quality."""
    from itertools import permutations
    stops = sorted(set(stops) - {depot})
    sp = {u: dijkstra(g, u)[0] for u in [depot] + stops}
    best = INF
    for perm in permutations(stops):
        cur, tot = depot, 0
        for v in perm:
            tot += sp[cur][v]; cur = v
        tot += sp[cur][depot]
        best = min(best, tot)
    return best
