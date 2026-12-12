from collections.abc import Callable
from dataclasses import dataclass
from random import Random
from time import monotonic

from pydantic.dataclasses import dataclass as validated_dataclass

from ...domain import Depot
from ..first_fit_solution_generator import FirstFitSolutionGenerator
from ..instance import Instance
from ..moves import Move, Neighbourhood
from ..moves.tabu_keys import TabuKey
from ..search_observer import SearchObserver
from ..search_progress import SearchProgress
from ..solution import Solution
from ..solution_evaluator import SolutionEvaluator
from .config import TabuSearchConfig
from .memory import TabuMemory


@dataclass(frozen=True)
class SearchResult:
    best_solution: Solution
    best_cost: int
    completed_iterations: int


@dataclass(frozen=True)
class _Candidate:
    solution: Solution
    cost: int
    keys_to_register: tuple[TabuKey, ...]


class _SearchState:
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

    def accept(self, candidate: _Candidate, *, elapsed_seconds: float) -> None:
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


@validated_dataclass(frozen=True)
class TabuSearch:
    """Minimize CVRP cost with a fixed tenure or an inclusive sampling range."""

    config: TabuSearchConfig
    clock: Callable[[], float] = monotonic

    def solve(
        self,
        instance: Instance,
        *,
        seed: int | None = None,
        observer: SearchObserver | None = None,
    ) -> SearchResult | None:
        """Return the best solution, or None if First Fit cannot construct one.

        Pass a seed to reproduce the tenure draws for this run.
        """
        started_at = self.clock()
        state = self._initial_state(instance, started_at=started_at)
        if state is None:
            return None

        tabu_memory = TabuMemory[TabuKey]()
        tenure_random = Random(seed)

        while True:
            if observer is not None:
                observer.on_progress(state.progress)
            if self._should_stop(state.progress):
                break

            candidate = self._select_and_register_candidate(
                state, instance.depot, tabu_memory, tenure_random
            )
            if candidate is None:
                break

            state.accept(candidate, elapsed_seconds=self.clock() - started_at)

        return state.result()

    def _initial_state(
        self, instance: Instance, *, started_at: float
    ) -> _SearchState | None:
        solution = FirstFitSolutionGenerator.generate(instance)
        if solution is None:
            return None

        cost = SolutionEvaluator.evaluate(solution, instance.depot)
        return _SearchState(solution, cost, elapsed_seconds=self.clock() - started_at)

    def _should_stop(self, progress: SearchProgress) -> bool:
        return any(
            criterion.should_stop(progress) for criterion in self.config.stop_criteria
        )

    def _select_and_register_candidate(
        self,
        state: _SearchState,
        depot: Depot,
        tabu_memory: TabuMemory[TabuKey],
        tenure_random: Random,
    ) -> _Candidate | None:
        iteration = state.progress.completed_iterations + 1
        tabu_memory.discard_expired(iteration=iteration)
        candidate = self._select_candidate(
            state.current_solution,
            depot,
            tabu_memory,
            iteration=iteration,
            best_cost=state.progress.best_cost,
        )

        if candidate is not None:
            tenure = self.config.tenure.draw(tenure_random)
            tabu_memory.register(
                candidate.keys_to_register, iteration=iteration, tenure=tenure
            )

        return candidate

    @staticmethod
    def _select_candidate(
        solution: Solution,
        depot: Depot,
        tabu_memory: TabuMemory[TabuKey],
        *,
        iteration: int,
        best_cost: int,
    ) -> _Candidate | None:
        best_candidate = None
        for move in Neighbourhood.generate_moves(solution):
            neighbor, cost = TabuSearch._evaluate_neighbor(solution, depot, move)
            if best_candidate is not None and cost >= best_candidate.cost:
                continue

            keys = move.tabu_keys(solution)
            improves_global_best = cost < best_cost
            if not improves_global_best and tabu_memory.is_tabu(
                keys.to_check, iteration=iteration
            ):
                continue

            best_candidate = _Candidate(neighbor, cost, keys.to_register)
        return best_candidate

    @staticmethod
    def _evaluate_neighbor(
        solution: Solution, depot: Depot, move: Move
    ) -> tuple[Solution, int]:
        neighbor = solution.copy()
        move.apply(neighbor)
        cost = SolutionEvaluator.evaluate(neighbor, depot)
        return neighbor, cost
