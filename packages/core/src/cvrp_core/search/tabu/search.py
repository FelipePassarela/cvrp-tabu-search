from collections.abc import Callable
from random import Random
from time import monotonic

from pydantic.dataclasses import dataclass as validated_dataclass

from ...domain import Depot
from ..first_fit_solution_generator import FirstFitSolutionGenerator
from ..instance import Instance
from ..moves.tabu_keys import TabuKey
from ..search_observer import SearchObserver
from ..search_progress import SearchProgress
from ..solution_evaluator import SolutionEvaluator
from ._candidate import Candidate, select_candidate
from ._search_state import SearchState
from .config import TabuSearchConfig
from .memory import TabuMemory
from .search_result import SearchResult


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
    ) -> SearchState | None:
        solution = FirstFitSolutionGenerator.generate(instance)
        if solution is None:
            return None

        cost = SolutionEvaluator.evaluate(solution, instance.depot)
        return SearchState(solution, cost, elapsed_seconds=self.clock() - started_at)

    def _should_stop(self, progress: SearchProgress) -> bool:
        return any(
            criterion.should_stop(progress) for criterion in self.config.stop_criteria
        )

    def _select_and_register_candidate(
        self,
        state: SearchState,
        depot: Depot,
        tabu_memory: TabuMemory[TabuKey],
        tenure_random: Random,
    ) -> Candidate | None:
        iteration = state.progress.completed_iterations + 1
        tabu_memory.discard_expired(iteration=iteration)
        candidate = select_candidate(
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
