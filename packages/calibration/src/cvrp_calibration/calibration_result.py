from dataclasses import dataclass

from cvrp_core.search.tabu import TabuSearchConfig


@dataclass(frozen=True)
class CalibrationResult:
    """The winning configuration and its relative gap on the calibration run."""

    best_config: TabuSearchConfig
    mean_gap: float
