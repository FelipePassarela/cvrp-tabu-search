import pytest
from pydantic import ValidationError

from cvrp_core.domain import Client, Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.execution import ParallelRunExecutor, RunExecutor, SequentialRunExecutor
from cvrp_ttt.run_result import RunStatus
from cvrp_ttt.time_to_target_run import TimeToTargetRun


def _instance(optimum: int | None = 4) -> Instance:
    instance = Instance(
        depot=Depot(id=1, coord_x=0, coord_y=0),
        vehicle_count=1,
        capacity=2,
        optimal_cost=optimum,
    )
    instance.add_client(Client(id=2, coord_x=2, coord_y=0, demand=1))
    return instance


@pytest.mark.parametrize("executor", [SequentialRunExecutor(), ParallelRunExecutor(2)])
def test_each_seed_gets_an_independent_search(executor: RunExecutor) -> None:
    runner = TimeToTargetRun(tenure=TabuTenure(1, 2), time_limit_seconds=5)
    seeds = range(42, 49)

    runs = list(executor.execute(runner, _instance(), seeds))

    assert sorted(run.seed for run in runs) == list(seeds)
    assert all(run.status == RunStatus.TARGET_REACHED for run in runs)
    assert all(run.best_cost == 4 for run in runs)


def test_parallel_execution_propagates_search_errors() -> None:
    runner = TimeToTargetRun(tenure=TabuTenure(1, 2), time_limit_seconds=5)
    executor = ParallelRunExecutor(2)

    with pytest.raises(ValueError, match="optimal_cost"):
        list(executor.execute(runner, _instance(None), range(4)))


@pytest.mark.parametrize("workers", [0, -1, True])
def test_parallel_execution_requires_positive_workers(workers: int) -> None:
    with pytest.raises(ValidationError, match="workers"):
        ParallelRunExecutor(workers=workers)
