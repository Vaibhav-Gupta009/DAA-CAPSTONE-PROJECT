"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
import os
import sys
from courier.datasets import (generate_graph, generate_parcels, save_parcels_csv,
                              save_graph_json, load_parcels_csv, load_graph_json)
from courier.planner import plan_trip, plan_all_trips
from courier.benchmark import run_benchmarks

BASE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = os.path.join(BASE, "data"), os.path.join(BASE, "outputs")
CAPACITY = 40   # van capacity in kg for the demo trip


def banner(t):
    print("\n" + "=" * 70 + f"\n{t}\n" + "=" * 70)


def make_sample_data():
    g = generate_graph(12, seed=11); P = generate_parcels(15, 12, seed=11)
    save_graph_json(g, f"{DATA}/small_graph.json"); save_parcels_csv(P, f"{DATA}/small_parcels.csv")
    g = generate_graph(300, seed=21); P = generate_parcels(200, 300, seed=21)
    save_graph_json(g, f"{DATA}/large_graph.json"); save_parcels_csv(P, f"{DATA}/large_parcels.csv")


def show_trip(r, title, show_dp=False):
    banner(title)
    print(f"{'Rank':<5}{'PID':<5}{'Dest':<6}{'Wt':<4}{'Prio':<5}{'Deadline':<9}{'Value':<6}")
    for i, p in enumerate(r["ordered"][:10], 1):
        print(f"{i:<5}{p.pid:<5}{p.dest:<6}{p.weight:<4}{p.priority:<5}{p.deadline:<9}{p.value:<6}")
    if len(r["ordered"]) > 10:
        print(f"... ({len(r['ordered']) - 10} more parcels)")
    print(f"\nKnapsack (capacity {CAPACITY} kg) -> best total value = {r['best']}")
    print("Selected parcels:", [p.pid for p in r["chosen"]],
          "| total weight =", sum(p.weight for p in r["chosen"]), "kg")
    if show_dp:
        print("\nDP table excerpt (rows = first 6 sorted parcels, cols = capacity 0..40 step 5):")
        print("      " + "".join(f"{c:>5}" for c in range(0, CAPACITY + 1, 5)))
        for i in range(min(7, len(r["dp"]))):
            print(f"i={i:<3} " + "".join(f"{r['dp'][i][c]:>5}" for c in range(0, CAPACITY + 1, 5)))
    print("\nDijkstra shortest paths for each leg of the route:")
    for u, v, d, path in r["legs"]:
        print(f"  {u:>3} -> {v:<3} dist={d:<4} path={'->'.join(map(str, path))}")
    print("\nFinal route (nearest-neighbour TSP):", " -> ".join(map(str, r["route"])))
    print("Total route length:", r["length"])
    print("Step runtimes (ms): " + ", ".join(f"{k}={v * 1000:.3f}" for k, v in r["times"].items()))


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    print("Mini-Courier Planner | Vaibhav Gupta | Roll No. 2501420009")
    make_sample_data()
    # --- Small dataset (readable output)
    g, P = load_graph_json(f"{DATA}/small_graph.json"), load_parcels_csv(f"{DATA}/small_parcels.csv")
    r = plan_trip(P, g, CAPACITY)
    show_trip(r, "TEST 1: SMALL DATASET (15 parcels, 12 delivery points)", show_dp=True)
    trips, left = plan_all_trips(P, g, CAPACITY)
    print(f"\nAll parcels need {len(trips)} trip(s):")
    for i, t in enumerate(trips, 1):
        print(f"  Trip {i}: parcels {[p.pid for p in t['chosen']]}  route={t['route']}  length={t['length']}")
    if left:
        print("  Undeliverable (heavier than van):", [p.pid for p in left])
    # --- Larger dataset
    g, P = load_graph_json(f"{DATA}/large_graph.json"), load_parcels_csv(f"{DATA}/large_parcels.csv")
    r = plan_trip(P, g, CAPACITY * 5)
    banner("TEST 2: LARGE DATASET (200 parcels, 300 delivery points, capacity 200 kg)")
    print("Selected parcels:", len(r["chosen"]), "| best value =", r["best"],
          "| weight =", sum(p.weight for p in r["chosen"]))
    print("Route length:", r["length"], "| stops visited:", len(r["route"]) - 2)
    print("Step runtimes (ms): " + ", ".join(f"{k}={v * 1000:.3f}" for k, v in r["times"].items()))
    # --- Benchmarks
    banner("PERFORMANCE BENCHMARKS (charts saved in outputs/)")
    res = run_benchmarks(OUT)
    print(f"{'Algorithm':<16}" + "".join(f"{n:>10}" for n in res["sort_sizes"]) + "   (ms)")
    for k, v in res["sort"].items():
        print(f"{k:<16}" + "".join(f"{x * 1000:>10.2f}" for x in v))
    print("\nPipeline steps (ms):")
    print(f"{'Case':<9}{'Parcels':<9}{'Nodes':<7}{'Sort':>9}{'Knapsack':>11}{'Route':>9}{'Picked':>8}{'Value':>7}{'RouteLen':>10}")
    for name, m, nodes, t, k, val, ln in res["pipeline"]:
        print(f"{name:<9}{m:<9}{nodes:<7}{t['sort'] * 1000:>9.2f}{t['knapsack'] * 1000:>11.2f}{t['route'] * 1000:>9.2f}{k:>8}{val:>7}{ln:>10}")
    dpv = [a for a, b in res["dp_vs_greedy"]]; gv = [b for a, b in res["dp_vs_greedy"]]
    print(f"\nKnapsack DP vs greedy (10 random cases): DP total={sum(dpv)}, greedy total={sum(gv)}"
          f", DP never worse: {all(a >= b for a, b in res['dp_vs_greedy'])}")
    rt = res["nn_ratios"]
    print(f"NN-TSP vs optimal (8 tiny cases): avg ratio={sum(rt) / len(rt):.3f}, worst={max(rt):.3f}")


if __name__ == "__main__":
    main()
