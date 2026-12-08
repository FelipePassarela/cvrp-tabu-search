from collections.abc import Callable
from typing import Protocol

from cvrp_core.search.tabu import TabuSearchConfig

from .calibration_result import CalibrationResult


class CalibrationOptimizer(Protocol):
    """Select the configuration with the lowest gap over a trial budget."""

    def minimize(
        self,
        evaluate: Callable[[TabuSearchConfig], float],
        *,
        n_trials: int,
        seed: int,
    ) -> CalibrationResult: ...
