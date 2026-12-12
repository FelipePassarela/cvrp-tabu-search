from collections.abc import Callable

from cvrp_core.search.instance import Instance

from .execution import DEFAULT_RUN_EXECUTOR, RunExecutor
from .experiment_config import ExperimentConfig
from .experiment_result import ExperimentResult
from .run_result import RunResult
from .time_to_target_run import TimeToTargetRun


class TimeToTargetExperiment:
    """Report completions as they arrive and return runs in configured seed order."""

    def __init__(
        self,
        config: ExperimentConfig,
        *,
        executor: RunExecutor = DEFAULT_RUN_EXECUTOR,
    ) -> None:
        self.config = config
        self._executor = executor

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
        return ExperimentResult(
            instance=instance,
            config=self.config,
            runs=runs,
            workers=self._executor.workers,
        )

    def _run_seeds(
        self,
        runner: TimeToTargetRun,
        instance: Instance,
        on_run_completed: Callable[[RunResult], None] | None,
    ) -> tuple[RunResult, ...]:
        seeds = self.config.seeds
        runs = []
        for result in self._executor.execute(runner, instance, seeds):
            runs.append(result)
            if on_run_completed is not None:
                on_run_completed(result)

        runs.sort(key=lambda run: seeds.index(run.seed))
        return tuple(runs)
