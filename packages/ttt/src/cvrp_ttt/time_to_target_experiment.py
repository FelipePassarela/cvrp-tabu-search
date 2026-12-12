from collections.abc import Callable

from pydantic.dataclasses import dataclass as validated_dataclass

from cvrp_core.search.instance import Instance

from .experiment_config import ExperimentConfig
from .experiment_result import ExperimentResult
from .run_result import RunResult
from .time_to_target_run import TimeToTargetRun


@validated_dataclass(frozen=True)
class TimeToTargetExperiment:
    """Repeat a time-to-target search on one instance in configured seed order."""

    config: ExperimentConfig

    def run(
        self,
        instance: Instance,
        *,
        on_run_completed: Callable[[RunResult], None] | None = None,
    ) -> ExperimentResult:
        runner = TimeToTargetRun(
            tenure=self.config.tenure,
            time_limit_seconds=self.config.time_limit_seconds,
        )
        runs = self._run_seeds(runner, instance, on_run_completed)
        return ExperimentResult(instance=instance, config=self.config, runs=runs)

    def _run_seeds(
        self,
        runner: TimeToTargetRun,
        instance: Instance,
        on_run_completed: Callable[[RunResult], None] | None,
    ) -> tuple[RunResult, ...]:
        runs = []
        for seed in self.config.seeds:
            result = runner.run(instance, seed=seed)
            runs.append(result)
            if on_run_completed is not None:
                on_run_completed(result)

        return tuple(runs)
