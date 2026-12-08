from dataclasses import dataclass
from functools import partial

from cvrp_core.search.instance import Instance
from cvrp_core.search.solution_evaluator import SolutionEvaluator
from cvrp_core.search.tabu import TabuSearch, TabuSearchConfig

from .calibration_optimizer import CalibrationOptimizer
from .calibration_result import CalibrationResult


@dataclass(frozen=True)
class Calibration:
    """Evaluate tabu search configurations on one instance with one fixed seed."""

    n_trials: int
    optimizer: CalibrationOptimizer

    def __post_init__(self) -> None:
        if self.n_trials < 1:
            raise ValueError("n_trials must be positive.")

    def run(self, instance: Instance, *, seed: int) -> CalibrationResult:
        reference_cost = instance.optimal_cost
        if reference_cost is None:
            raise ValueError("Calibration requires a positive reference cost.")

        evaluate = partial(
            self._evaluate_config,
            instance=instance,
            seed=seed,
            reference_cost=reference_cost,
        )
        return self.optimizer.minimize(evaluate, n_trials=self.n_trials, seed=seed)

    @staticmethod
    def _evaluate_config(
        config: TabuSearchConfig,
        *,
        instance: Instance,
        seed: int,
        reference_cost: int,
    ) -> float:
        result = TabuSearch(config).solve(instance, seed=seed)
        if result is None:
            raise ValueError("First Fit cannot construct an initial solution.")
        return SolutionEvaluator.calculate_relative_gap(
            result.best_cost, reference_cost
        )
