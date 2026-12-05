"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
import random
import unittest
from courier.sorting import merge_sort, insertion_sort, quick_sort, key
from courier.knapsack import knapsack
from courier.graph import Graph, dijkstra, nearest_neighbor_tsp, brute_force_tsp
from courier.datasets import generate_parcels, generate_graph
from itertools import combinations


class T(unittest.TestCase):
    def test_sorts_agree(self):
        P = generate_parcels(300, 20, seed=5)
        exp = sorted(P, key=key)
        self.assertEqual(merge_sort(P), exp)
        self.assertEqual(insertion_sort(P), exp)
        self.assertEqual(quick_sort(P), exp)

    def test_sort_edge_cases(self):
        self.assertEqual(merge_sort([]), [])
        P = generate_parcels(1, 5)
        self.assertEqual(merge_sort(P), P)

    def test_knapsack_bruteforce(self):
        for seed in range(10):
            P = generate_parcels(10, 10, seed=seed); W = 30
            best = 0
            for r in range(len(P) + 1):
                for c in combinations(P, r):
                    if sum(p.weight for p in c) <= W:
                        best = max(best, sum(p.value for p in c))
            v, chosen, _ = knapsack(P, W)
            self.assertEqual(v, best)
            self.assertLessEqual(sum(p.weight for p in chosen), W)
            self.assertEqual(sum(p.value for p in chosen), v)

    def test_dijkstra_known(self):
        g = Graph(5)
        for u, v, w in [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5), (3, 4, 3)]:
            g.add_edge(u, v, w)
        d, _ = dijkstra(g, 0)
        self.assertEqual([d[i] for i in range(5)], [0, 3, 1, 4, 7])

    def test_tsp_valid_and_bounded(self):
        g = generate_graph(15, seed=2)
        route, ln, _ = nearest_neighbor_tsp(g, [3, 5, 7, 9], 0)
        self.assertEqual(route[0], 0); self.assertEqual(route[-1], 0)
        self.assertEqual(set(route), {0, 3, 5, 7, 9})
        self.assertGreaterEqual(ln, brute_force_tsp(g, [3, 5, 7, 9], 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
