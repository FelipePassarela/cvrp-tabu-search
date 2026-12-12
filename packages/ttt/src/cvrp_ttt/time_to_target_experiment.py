from collections.abc import Callable
from time import monotonic

from pydantic.dataclasses import dataclass as validated_dataclass

from cvrp_core.search.instance import Instance

from .experiment_config import ExperimentConfig
from .experiment_result import ExperimentResult
from .time_to_target_run import TimeToTargetRun


@validated_dataclass(frozen=True)
class TimeToTargetExperiment:
    """Repeat a time-to-target search on one instance in configured seed order."""

    config: ExperimentConfig
    clock: Callable[[], float] = monotonic

    def run(self, instance: Instance) -> ExperimentResult:
        runner = TimeToTargetRun(
            tenure=self.config.tenure,
            time_limit_seconds=self.config.time_limit_seconds,
            clock=self.clock,
        )
        runs = tuple(runner.run(instance, seed=seed) for seed in self.config.seeds)
        return ExperimentResult(instance=instance, config=self.config, runs=runs)
