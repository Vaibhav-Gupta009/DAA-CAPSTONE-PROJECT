"""
Mini-Courier Planner - Capstone Assignment (ETCCDA302, DAA)
Student : Vaibhav Gupta
Roll No : 2501420009
"""
from dataclasses import dataclass


@dataclass
class Parcel:
    """A single parcel to be delivered."""
    pid: int          # unique parcel id
    dest: int         # delivery point (graph node id)
    weight: int       # weight in kg (knapsack weight)
    priority: int     # 1 (low) .. 10 (high)
    deadline: int     # hours from now (smaller = more urgent)

    @property
    def value(self) -> int:
        """Knapsack value: urgent + high priority parcels are worth more.
        value = priority * 10 + max(0, 48 - deadline)"""
        return self.priority * 10 + max(0, 48 - self.deadline)
