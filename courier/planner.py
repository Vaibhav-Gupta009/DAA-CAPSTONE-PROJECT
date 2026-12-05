"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
import time
from .sorting import merge_sort
from .knapsack import knapsack
from .graph import nearest_neighbor_tsp


def plan_trip(parcels, graph, capacity, depot=0):
    """Full pipeline for one delivery trip:
    1) sort by urgency  2) DP knapsack picks parcels  3) Dijkstra + NN-TSP route.
    Returns dict with results and per-step runtimes (seconds)."""
    t = {}
    s = time.perf_counter(); ordered = merge_sort(parcels); t["sort"] = time.perf_counter() - s
    s = time.perf_counter(); best, chosen, dp = knapsack(ordered, capacity); t["knapsack"] = time.perf_counter() - s
    stops = [p.dest for p in chosen]
    s = time.perf_counter()
    route, length, legs = nearest_neighbor_tsp(graph, stops, depot)
    t["route"] = time.perf_counter() - s
    return dict(ordered=ordered, best=best, chosen=chosen, dp=dp, route=route,
                length=length, legs=legs, times=t)


def plan_all_trips(parcels, graph, capacity, depot=0):
    """Repeat planning until every parcel is assigned to a trip."""
    left, trips = list(parcels), []
    while left:
        r = plan_trip(left, graph, capacity, depot)
        if not r["chosen"]:            # parcel heavier than van -> cannot ship
            break
        trips.append(r)
        ids = {p.pid for p in r["chosen"]}
        left = [p for p in left if p.pid not in ids]
    return trips, left
