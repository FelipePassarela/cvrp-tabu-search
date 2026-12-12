from collections.abc import Iterator
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from itertools import islice
from multiprocessing import get_context

from pydantic import ConfigDict, PositiveInt
from pydantic.dataclasses import dataclass as validated_dataclass

from cvrp_core.search.instance import Instance

from ..run_result import RunResult
from ..time_to_target_run import TimeToTargetRun


@validated_dataclass(frozen=True, config=ConfigDict(strict=True))
class ParallelRunExecutor:
    workers: PositiveInt

    def execute(
        self, runner: TimeToTargetRun, instance: Instance, seeds: range
    ) -> Iterator[RunResult]:
        if not seeds:
            return

        # Avoid forking a parent that may already have a progress display thread.
        capacity = min(self.workers, len(seeds))
        with ProcessPoolExecutor(
            max_workers=capacity, mp_context=get_context("spawn")
        ) as pool:
            submissions = (
                pool.submit(runner.run, instance, seed=seed) for seed in seeds
            )
            yield from _collect_results(submissions, capacity)


def _collect_results(
    submissions: Iterator[Future[RunResult]], capacity: int
) -> Iterator[RunResult]:
    """Submit new searches only when a worker becomes available."""
    pending = set(islice(submissions, capacity))
    while pending:
        completed, pending = wait(pending, return_when=FIRST_COMPLETED)
        for future in completed:
            yield future.result()

        available_slots = len(completed)
        pending.update(islice(submissions, available_slots))
