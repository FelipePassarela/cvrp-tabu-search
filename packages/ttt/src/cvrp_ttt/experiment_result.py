from pydantic import ConfigDict, PositiveInt
from pydantic.dataclasses import dataclass as validated_dataclass

from cvrp_core.search.instance import Instance

from .experiment_config import ExperimentConfig
from .run_result import RunResult, RunStatus


@validated_dataclass(frozen=True, kw_only=True, config=ConfigDict(strict=True))
class ExperimentResult:
    """Complete observations for one instance under a fixed experiment configuration."""

    instance: Instance
    config: ExperimentConfig
    runs: tuple[RunResult, ...]
    workers: PositiveInt = 1

    def __post_init__(self) -> None:
        target = self.instance.optimal_cost
        if target is None:
            raise ValueError("Time-to-target requires an instance with optimal_cost.")

        self._validate_seeds()
        for run in self.runs:
            self._validate_observation(run, target)

    def _validate_seeds(self) -> None:
        seeds = {run.seed for run in self.runs}
        if len(self.runs) != self.config.n_runs or seeds != set(self.config.seeds):
            raise ValueError("Expected exactly one run per configured seed.")

    def _validate_observation(self, run: RunResult, target: int) -> None:
        limit = self.config.time_limit_seconds
        if run.elapsed_seconds > limit:
            raise ValueError(f"Run with seed {run.seed} exceeds the time limit.")

        hit = run.best_cost is not None and run.best_cost <= target
        if hit != run.reached_target:
            raise ValueError(f"Run with seed {run.seed} contradicts the target cost.")

        if run.status is RunStatus.TIMEOUT and run.elapsed_seconds != limit:
            raise ValueError(
                f"Timeout with seed {run.seed} must end at the time limit."
            )
        stopped_early = run.status is RunStatus.NO_ADMISSIBLE_MOVE
        if stopped_early and (run.best_cost is None or run.elapsed_seconds >= limit):
            raise ValueError(
                f"Run with seed {run.seed} requires a cost before the deadline."
            )
