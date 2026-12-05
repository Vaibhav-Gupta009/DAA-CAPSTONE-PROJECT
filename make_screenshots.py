"""Renders terminal output as PNG 'screenshots' + route graph picture.
Student: Vaibhav Gupta | Roll No: 2501420009"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from courier.datasets import load_graph_json, load_parcels_csv
from courier.planner import plan_trip

def shot(lines, path, title):
    h = 0.2 * len(lines) + 0.9
    fig = plt.figure(figsize=(10, h), facecolor="#1e1e1e")
    fig.text(0.02, 1 - 0.35 / h, title, color="#9cdcfe", family="monospace", fontsize=9, va="top")
    for i, l in enumerate(lines):
        fig.text(0.02, 1 - (0.7 + 0.2 * i) / h, l, color="#d4d4d4", family="monospace", fontsize=8, va="top")
    fig.savefig(path, dpi=130, facecolor=fig.get_facecolor()); plt.close(fig)

L = open("outputs/run_output.txt").read().split("\n")
def idx(s): return next(i for i, l in enumerate(L) if l.startswith(s))
a, b, c = idx("TEST 1") - 1, idx("TEST 2") - 1, idx("PERFORMANCE") - 1
sp = idx("Dijkstra shortest")
shot(L[a:sp], "outputs/screenshot_1_sorting_knapsack.png", "$ python main.py   (part 1: sorting + knapsack)")
shot(L[sp:b], "outputs/screenshot_2_routing.png", "$ python main.py   (part 2: Dijkstra + NN-TSP route)")
shot(L[b:], "outputs/screenshot_3_large_and_benchmarks.png", "$ python main.py   (part 3: large dataset + benchmarks)")
shot(open("outputs/test_output.txt").read().strip().split("\n"), "outputs/screenshot_4_unit_tests.png", "$ python tests.py")

# route picture for the small dataset
g = load_graph_json("data/small_graph.json"); P = load_parcels_csv("data/small_parcels.csv")
r = plan_trip(P, g, 40)
G = nx.Graph()
for u in g.adj:
    for v, w in g.adj[u]: G.add_edge(u, v, weight=w)
pos = nx.spring_layout(G, seed=4, weight=None)
plt.figure(figsize=(7.5, 5.5))
nx.draw_networkx_edges(G, pos, edge_color="#bbbbbb")
route_edges = []
for u, v, d, path in r["legs"]:
    route_edges += list(zip(path, path[1:]))
nx.draw_networkx_edges(G, pos, edgelist=route_edges, edge_color="tab:red", width=2.5)
cols = ["gold" if n == 0 else ("lightgreen" if n in r["route"] else "lightblue") for n in G.nodes]
nx.draw_networkx_nodes(G, pos, node_color=cols, node_size=420, edgecolors="k")
nx.draw_networkx_labels(G, pos, font_size=9)
nx.draw_networkx_edge_labels(G, pos, edge_labels=nx.get_edge_attributes(G, "weight"), font_size=6)
plt.title("Trip 1 route (red) on small graph: depot=gold, stops=green"); plt.axis("off")
plt.tight_layout(); plt.savefig("outputs/route_map.png", dpi=150); plt.close()
