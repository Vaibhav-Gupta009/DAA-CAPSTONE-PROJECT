"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
# 0/1 Knapsack by Dynamic Programming: choose the parcels for ONE trip so that
# total value is maximum without exceeding the van capacity.


def knapsack(parcels, capacity):
    """Returns (best_value, chosen_parcels, dp_table).
    Time O(n*W), Space O(n*W) (table kept so the choice can be traced back)."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = parcels[i - 1].weight, parcels[i - 1].value
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]                       # skip parcel i
            if w <= c and dp[i - 1][c - w] + v > dp[i][c]:
                dp[i][c] = dp[i - 1][c - w] + v           # take parcel i
    # trace back
    chosen, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(parcels[i - 1]); c -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_greedy(parcels, capacity):
    """Greedy by value/weight ratio - used only to show DP is better."""
    total, load, chosen = 0, 0, []
    for p in sorted(parcels, key=lambda p: p.value / p.weight, reverse=True):
        if load + p.weight <= capacity:
            chosen.append(p); load += p.weight; total += p.value
    return total, chosen
