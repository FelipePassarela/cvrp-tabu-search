from collections import Counter

from ..experiment_result import ExperimentResult
from ..run_result import RunStatus
from .output import OutputPaths


def print_experiment_result(result: ExperimentResult, paths: OutputPaths) -> None:
    config = result.config
    counts = Counter(run.status for run in result.runs)
    hits = counts[RunStatus.TARGET_REACHED]

    print(f"Instance: {result.instance.name}")
    print(f"Target cost: {result.instance.optimal_cost}")
    print(f"Runs: {config.n_runs}")
    print(f"Workers: {result.workers}")
    print(f"Base seed: {config.base_seed}")
    print(f"Time limit: {config.time_limit_seconds:g} s")
    print(f"Tabu tenure: {config.tenure.minimum}-{config.tenure.maximum}")
    print()
    print(f"Target reached: {hits}/{config.n_runs} ({hits / config.n_runs:.2%})")
    print(f"Timeouts: {counts[RunStatus.TIMEOUT]}")
    print(f"No admissible move: {counts[RunStatus.NO_ADMISSIBLE_MOVE]}")
    print()
    print(f"Results: {paths.json}")
    print(f"Plot: {paths.plot}")
