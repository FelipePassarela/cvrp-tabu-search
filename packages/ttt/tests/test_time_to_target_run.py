from unittest.mock import Mock

import pytest

from cvrp_core.domain import Client, Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.run_result import RunResult, RunStatus
from cvrp_ttt.time_to_target_run import TimeToTargetRun


def _instance(
    *positions: int,
    optimal_cost: int | None = 24,
    capacity: int = 3,
    vehicle_count: int = 2,
) -> Instance:
    instance = Instance(
        depot=Depot(id=1, coord_x=0, coord_y=0),
        capacity=capacity,
        vehicle_count=vehicle_count,
        optimal_cost=optimal_cost,
    )
    for client_id, x in enumerate(positions, start=2):
        instance.add_client(Client(id=client_id, coord_x=x, coord_y=0, demand=1))
    return instance


def test_initial_hit_includes_construction_time_and_preserves_seed(
    search_clock: Mock,
) -> None:
    search_clock.side_effect = [10.0, 10.5]
    run = TimeToTargetRun(tenure=TabuTenure(1, 2), time_limit_seconds=5)

    result = run.run(_instance(12), seed=-7)

    assert result == RunResult(
        seed=-7, elapsed_seconds=0.5, best_cost=24, status=RunStatus.TARGET_REACHED
    )
    assert result.reached_target


def test_repeated_runs_isolate_hits_and_ignore_improvements_after_timeout(
    search_clock: Mock,
) -> None:
    search_clock.side_effect = [10.0, 11.0, 15.0, 20.0, 21.0, 25.5]
    run = TimeToTargetRun(tenure=TabuTenure(1, 1), time_limit_seconds=5)
    instance = _instance(1, 2, 9, 10)

    hit = run.run(instance, seed=1)
    timeout = run.run(instance, seed=2)

    assert hit == RunResult(
        seed=1, elapsed_seconds=5, best_cost=24, status=RunStatus.TARGET_REACHED
    )
    assert timeout == RunResult(
        seed=2, elapsed_seconds=5, best_cost=38, status=RunStatus.TIMEOUT
    )
    assert not timeout.reached_target


def test_timeout_before_initial_solution_has_no_observed_cost(
    search_clock: Mock,
) -> None:
    search_clock.side_effect = [10.0, 16.0]
    run = TimeToTargetRun(tenure=TabuTenure(1, 1), time_limit_seconds=5)

    result = run.run(_instance(12), seed=7)

    assert result.status == RunStatus.TIMEOUT
    assert result.elapsed_seconds == 5
    assert result.best_cost is None


def test_seed_controls_whether_the_only_move_is_blocked_before_timeout(
    search_clock: Mock,
) -> None:
    # An unreachable reference cost keeps the search running while moves are available.
    instance = _instance(1, 2, optimal_cost=3, vehicle_count=1)
    search_clock.side_effect = [10.0, 11.0, 12.0, 20.0, 21.0, 22.0, 25.0]
    run = TimeToTargetRun(tenure=TabuTenure(0, 1), time_limit_seconds=5)

    blocked = run.run(instance, seed=0)
    unblocked = run.run(instance, seed=1)

    assert blocked.status == RunStatus.NO_ADMISSIBLE_MOVE
    assert blocked.best_cost == 4
    assert blocked.elapsed_seconds == 2
    assert not blocked.reached_target
    assert unblocked.status == RunStatus.TIMEOUT
    assert unblocked.best_cost == 4


def test_ttt_replaces_default_iteration_limit(search_clock: Mock) -> None:
    search_clock.side_effect = range(63)
    run = TimeToTargetRun(tenure=TabuTenure(0, 0), time_limit_seconds=61.5)

    result = run.run(_instance(1, 2, optimal_cost=3, vehicle_count=1), seed=7)

    assert result.status == RunStatus.TIMEOUT
    assert result.elapsed_seconds == 61.5


def test_missing_optimum_is_rejected_before_search() -> None:
    run = TimeToTargetRun(tenure=TabuTenure(1, 1), time_limit_seconds=5)
    with pytest.raises(ValueError, match="optimal_cost"):
        run.run(_instance(12, optimal_cost=None), seed=1)


def test_failed_first_fit_is_not_a_timeout() -> None:
    run = TimeToTargetRun(tenure=TabuTenure(1, 1), time_limit_seconds=5)
    with pytest.raises(ValueError, match="First Fit"):
        run.run(_instance(1, 2, 3, capacity=1), seed=1)
