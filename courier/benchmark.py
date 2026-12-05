"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .datasets import generate_graph, generate_parcels
from .sorting import merge_sort, insertion_sort, quick_sort
from .knapsack import knapsack, knapsack_greedy
from .graph import dijkstra, nearest_neighbor_tsp, brute_force_tsp
from .planner import plan_trip


def timeit(fn, *a, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        s = time.perf_counter(); fn(*a); best = min(best, time.perf_counter() - s)
    return best


def run_benchmarks(outdir):
    res = {}
    # 1) sorting comparison
    sizes = [100, 500, 1000, 2000, 4000]
    res["sort_sizes"] = sizes
    res["sort"] = {"Merge sort": [], "Quick sort": [], "Insertion sort": []}
    for n in sizes:
        P = generate_parcels(n, 50, seed=n)
        res["sort"]["Merge sort"].append(timeit(merge_sort, P))
        res["sort"]["Quick sort"].append(timeit(quick_sort, P))
        res["sort"]["Insertion sort"].append(timeit(insertion_sort, P))
    # 2) knapsack scaling with n (capacity fixed) and capacity
    ns = [20, 50, 100, 200, 400]
    res["kn_n"] = ns
    res["kn_n_time"] = [timeit(knapsack, generate_parcels(n, 50, seed=n), 100) for n in ns]
    caps = [50, 100, 200, 400, 800]
    P = generate_parcels(100, 50, seed=7)
    res["kn_c"] = caps
    res["kn_c_time"] = [timeit(knapsack, P, c) for c in caps]
    # DP vs greedy quality
    q = []
    for seed in range(1, 11):
        P = generate_parcels(30, 50, seed=seed)
        q.append((knapsack(P, 60)[0], knapsack_greedy(P, 60)[0]))
    res["dp_vs_greedy"] = q
    # 3) Dijkstra scaling
    vs = [50, 200, 500, 1000, 2000]
    res["dj_v"] = vs
    res["dj_time"] = [timeit(dijkstra, generate_graph(v, seed=v), 0) for v in vs]
    # 4) NN-TSP scaling with number of stops (graph of 300 nodes)
    g = generate_graph(300, seed=3)
    ks = [5, 10, 20, 40, 80]
    res["tsp_k"] = ks
    res["tsp_time"] = [timeit(nearest_neighbor_tsp, g, list(range(1, k + 1)), 0, repeat=2) for k in ks]
    # 5) approximation quality (NN vs exact) on tiny instances
    ratios = []
    for seed in range(1, 9):
        g2 = generate_graph(20, seed=seed)
        stops = list(range(1, 8))
        ratios.append(nearest_neighbor_tsp(g2, stops, 0)[1] / brute_force_tsp(g2, stops, 0))
    res["nn_ratios"] = ratios
    # 6) end-to-end pipeline steps for small / medium / large
    cases = [("Small", 10, 20), ("Medium", 100, 150), ("Large", 1000, 400), ("X-Large", 3000, 800)]
    res["pipeline"] = []
    for name, m, nodes in cases:
        g = generate_graph(nodes, seed=m); P = generate_parcels(m, nodes, seed=m)
        r = plan_trip(P, g, 100)
        res["pipeline"].append((name, m, nodes, r["times"], len(r["chosen"]), r["best"], r["length"]))
    make_charts(res, outdir)
    return res


def make_charts(res, out):
    plt.figure(figsize=(7, 4.2))
    for k, v in res["sort"].items():
        plt.plot(res["sort_sizes"], [x * 1000 for x in v], marker="o", label=k)
    plt.xlabel("Number of parcels"); plt.ylabel("Time (ms)")
    plt.title("Sorting algorithms: runtime vs input size"); plt.grid(alpha=.3); plt.legend()
    plt.tight_layout(); plt.savefig(f"{out}/chart_sorting.png", dpi=150); plt.close()

    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].plot(res["kn_n"], [x * 1000 for x in res["kn_n_time"]], marker="o", color="tab:green")
    ax[0].set_xlabel("Parcels n (W=100)"); ax[0].set_ylabel("Time (ms)"); ax[0].set_title("Knapsack DP vs n")
    ax[1].plot(res["kn_c"], [x * 1000 for x in res["kn_c_time"]], marker="o", color="tab:red")
    ax[1].set_xlabel("Capacity W (n=100)"); ax[1].set_title("Knapsack DP vs capacity")
    for a in ax: a.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(f"{out}/chart_knapsack.png", dpi=150); plt.close()

    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].plot(res["dj_v"], [x * 1000 for x in res["dj_time"]], marker="o", color="tab:purple")
    ax[0].set_xlabel("Graph nodes V"); ax[0].set_ylabel("Time (ms)"); ax[0].set_title("Dijkstra (single source)")
    ax[1].plot(res["tsp_k"], [x * 1000 for x in res["tsp_time"]], marker="o", color="tab:orange")
    ax[1].set_xlabel("Delivery stops k (V=300)"); ax[1].set_title("Nearest-neighbour TSP route")
    for a in ax: a.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(f"{out}/chart_graph.png", dpi=150); plt.close()

    names = [p[0] for p in res["pipeline"]]
    import numpy as np
    x = np.arange(len(names)); w = 0.25
    plt.figure(figsize=(7.5, 4.4))
    for i, step in enumerate(["sort", "knapsack", "route"]):
        plt.bar(x + (i - 1) * w, [p[3][step] * 1000 for p in res["pipeline"]], w, label=step)
    plt.xticks(x, [f"{p[0]}\n{p[1]} parcels" for p in res["pipeline"]])
    plt.yscale("log"); plt.ylabel("Time (ms, log scale)")
    plt.title("Runtime of major pipeline steps"); plt.legend(); plt.grid(alpha=.3, axis="y")
    plt.tight_layout(); plt.savefig(f"{out}/chart_pipeline.png", dpi=150); plt.close()
