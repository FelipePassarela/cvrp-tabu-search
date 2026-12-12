from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True, slots=True)
class SearchProgress:
    """Immutable progress at the initial solution or a completed iteration."""

    best_cost: int
    elapsed_seconds: float = 0.0
    completed_iterations: int = 0
    iterations_without_improvement: int = 0

    @property
    def improved_best(self) -> bool:
        return (
            self.completed_iterations > 0 and self.iterations_without_improvement == 0
        )

    def after_iteration(self, solution_cost: int, *, elapsed_seconds: float) -> Self:
        improved = solution_cost < self.best_cost
        stagnation = 0 if improved else self.iterations_without_improvement + 1
        return type(self)(
            best_cost=solution_cost if improved else self.best_cost,
            elapsed_seconds=elapsed_seconds,
            completed_iterations=self.completed_iterations + 1,
            iterations_without_improvement=stagnation,
        )
