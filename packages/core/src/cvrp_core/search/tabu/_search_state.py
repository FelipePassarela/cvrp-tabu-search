from ..search_progress import SearchProgress
from ..solution import Solution
from ._candidate import Candidate
from .search_result import SearchResult


class SearchState:
    """Keep the current solution, incumbent and progress in sync for one run."""

    def __init__(
        self, initial_solution: Solution, initial_cost: int, *, elapsed_seconds: float
    ) -> None:
        self._current_solution = initial_solution
        self._best_solution = initial_solution
        self._progress = SearchProgress(initial_cost, elapsed_seconds=elapsed_seconds)

    @property
    def current_solution(self) -> Solution:
        return self._current_solution

    @property
    def progress(self) -> SearchProgress:
        return self._progress

    def accept(self, candidate: Candidate, *, elapsed_seconds: float) -> None:
        self._current_solution = candidate.solution
        self._progress = self._progress.after_iteration(
            candidate.cost, elapsed_seconds=elapsed_seconds
        )
        if self._progress.improved_best:
            self._best_solution = candidate.solution

    def result(self) -> SearchResult:
        return SearchResult(
            best_solution=self._best_solution,
            best_cost=self._progress.best_cost,
            completed_iterations=self._progress.completed_iterations,
        )
