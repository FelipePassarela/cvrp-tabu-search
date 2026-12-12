from collections.abc import Iterator

from cvrp_core.search.instance import Instance

from ..run_result import RunResult
from ..time_to_target_run import TimeToTargetRun


class SequentialRunExecutor:
    __slots__ = ()

    workers = 1

    def execute(
        self, runner: TimeToTargetRun, instance: Instance, seeds: range
    ) -> Iterator[RunResult]:
        for seed in seeds:
            yield runner.run(instance, seed=seed)
