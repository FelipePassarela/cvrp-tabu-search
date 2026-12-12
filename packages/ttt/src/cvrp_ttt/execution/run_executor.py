from collections.abc import Iterator
from typing import Protocol

from cvrp_core.search.instance import Instance

from ..run_result import RunResult
from ..time_to_target_run import TimeToTargetRun


class RunExecutor(Protocol):
    @property
    def workers(self) -> int:
        """Configured concurrency limit."""
        ...

    def execute(
        self, runner: TimeToTargetRun, instance: Instance, seeds: range
    ) -> Iterator[RunResult]:
        """Yield one observation per seed as searches finish."""
        ...
