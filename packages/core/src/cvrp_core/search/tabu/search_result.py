from dataclasses import dataclass

from ..solution import Solution


@dataclass(frozen=True)
class SearchResult:
    best_solution: Solution
    best_cost: int
    completed_iterations: int
