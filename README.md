# Mini-Courier Planner (Capstone Assignment)

**Course:** Design & Analysis of Algorithms (ETCCDA302) - K.R. Mangalam University
**Student:** Vaibhav Gupta  |  **Roll No:** 2501420009  |  **Faculty:** Dr. Shweta Agarwal

Given parcels and delivery points, the program (1) prioritises parcels (Merge Sort),
(2) picks the best set for one trip (0/1 Knapsack DP), (3) finds shortest paths (Dijkstra) and
(4) builds the delivery route (Nearest-Neighbour TSP approximation), then benchmarks every step.

## Run
```
pip install matplotlib networkx      # networkx only needed for make_screenshots.py
python main.py                       # full demo + benchmarks + charts  (-> outputs/)
python tests.py                      # unit tests
python make_screenshots.py           # regenerate screenshot images and route map
```
Python 3.9+ required.

## Structure
| Path | Purpose |
|---|---|
| `courier/models.py` | `Parcel` data class (id, dest, weight, priority, deadline, value) |
| `courier/sorting.py` | Merge sort (used), quick sort + insertion sort (comparison) |
| `courier/knapsack.py` | 0/1 knapsack DP with trace-back; greedy for comparison |
| `courier/graph.py` | Adjacency-list graph, Dijkstra, NN-TSP, brute-force TSP (checker) |
| `courier/planner.py` | Integrated pipeline, multi-trip planning |
| `courier/benchmark.py` | Runtime experiments and charts |
| `data/` | Sample datasets (small and large parcels CSV, graph JSON) |
| `outputs/` | Run log, charts, screenshots, route map |
| `docs/` | Report PDF |

## Data formats
* Parcels CSV: `pid,dest,weight,priority,deadline` (priority 1-10, deadline in hours)
* Graph JSON: `{"nodes": N, "edges": [[u, v, weight], ...]}`; node 0 is the depot.
