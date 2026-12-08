"""Present calibration results on the command line."""

from pathlib import Path

from cvrp_core.search.stop_criteria import StagnationStop
from cvrp_core.search.tabu import TabuSearchConfig

from ..calibration_result import CalibrationResult


def print_calibration_result(
    result: CalibrationResult, path: Path, *, seed: int, trials: int
) -> None:
    print(f"Instance: {path}")
    print(f"Seed: {seed}")
    print(f"Trials: {trials}")
    print(f"Gap: {result.mean_gap:.2%}")
    print(f"Best configuration: {_search_options(result.best_config)}")


def _search_options(config: TabuSearchConfig) -> str:
    stagnation_limit = next(
        criterion.stagnation_limit
        for criterion in config.stop_criteria
        if isinstance(criterion, StagnationStop)
    )
    return (
        f"--max-iterations {config.iteration_stop.max_iterations} "
        f"--stagnation-limit {stagnation_limit} "
        f"--tabu-tenure-min {config.tenure.minimum} "
        f"--tabu-tenure-max {config.tenure.maximum}"
    )
