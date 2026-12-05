"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
# Parcel prioritisation. Key = (deadline ascending, priority descending, pid).
# Merge sort is chosen: O(n log n) in ALL cases, stable, predictable.
# Insertion sort (O(n^2)) is included only for the performance comparison.


def key(p):
    return (p.deadline, -p.priority, p.pid)


def merge_sort(arr):
    """Top-down merge sort. Time O(n log n), space O(n)."""
    if len(arr) <= 1:
        return list(arr)
    mid = len(arr) // 2
    left, right = merge_sort(arr[:mid]), merge_sort(arr[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out


def insertion_sort(arr):
    """Insertion sort. Time O(n^2) worst/avg, O(n) best. Space O(1)."""
    a = list(arr)
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and key(a[j]) > key(cur):
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = cur
    return a


def quick_sort(arr):
    """Randomised-pivot-free quick sort (median of three). Avg O(n log n)."""
    a = list(arr)
    def qs(lo, hi):
        while lo < hi:
            mid = (lo + hi) // 2
            trio = sorted([(key(a[lo]), lo), (key(a[mid]), mid), (key(a[hi]), hi)])
            pidx = trio[1][1]
            a[pidx], a[hi] = a[hi], a[pidx]
            pivot, i = key(a[hi]), lo
            for j in range(lo, hi):
                if key(a[j]) < pivot:
                    a[i], a[j] = a[j], a[i]; i += 1
            a[i], a[hi] = a[hi], a[i]
            if i - lo < hi - i:
                qs(lo, i - 1); lo = i + 1
            else:
                qs(i + 1, hi); hi = i - 1
    qs(0, len(a) - 1)
    return a
