from unittest.mock import Mock

import pytest

from cvrp_core.domain import Client, Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.search_progress import SearchProgress
from cvrp_core.search.stop_criteria import IterationStop
from cvrp_core.search.tabu import TabuSearch, TabuSearchConfig
from cvrp_ttt.time_to_target_stop import TimeToTargetStop


def _instance(positions: tuple[int, ...] = (1, 2, 9, 10)) -> Instance:
    depot = Depot(id=1, coord_x=0, coord_y=0)
    instance = Instance(depot=depot, capacity=3, vehicle_count=2)
    for client_id, x in enumerate(positions, start=2):
        instance.add_client(Client(id=client_id, coord_x=x, coord_y=0, demand=1))
    return instance


def test_records_only_the_first_time_the_best_cost_beats_the_target() -> None:
    clock = Mock(return_value=10.0)
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5, clock=clock)
    progress = SearchProgress(initial_cost=30)
    assert not stop.should_stop(progress)
    assert stop.target_elapsed_seconds is None

    clock.return_value = 12.5
    progress.record_iteration(23)
    assert stop.should_stop(progress)
    assert stop.target_elapsed_seconds == 2.5

    clock.return_value = 16.0
    assert stop.should_stop(progress)
    assert stop.target_elapsed_seconds == 2.5


@pytest.mark.parametrize(
    ("elapsed", "cost", "expected_hit"),
    [(5.0, 25, None), (5.0, 24, 5.0), (5.1, 24, None)],
)
def test_only_hits_by_the_deadline_count(
    elapsed: float, cost: int, expected_hit: float | None
) -> None:
    clock = Mock(return_value=0.0)
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5, clock=clock)
    progress = SearchProgress(initial_cost=30)
    clock.return_value = elapsed
    progress.record_iteration(cost)

    assert stop.should_stop(progress)
    assert stop.target_elapsed_seconds == expected_hit


@pytest.mark.parametrize("limit", [0, -1, True, float("inf"), float("nan")])
def test_requires_a_finite_positive_deadline(limit: float) -> None:
    with pytest.raises(ValueError, match="time_limit_seconds"):
        TimeToTargetStop(target_cost=24, time_limit_seconds=limit)


@pytest.mark.parametrize("target_cost", [0, -1, True])
def test_requires_a_positive_target_cost(target_cost: int) -> None:
    with pytest.raises(ValueError, match="target_cost"):
        TimeToTargetStop(target_cost=target_cost, time_limit_seconds=5)


@pytest.mark.parametrize(("positions", "iterations"), [((12,), 0), ((1, 2, 9, 10), 1)])
def test_search_checks_target_even_at_the_iteration_limit(
    positions: tuple[int, ...], iterations: int
) -> None:
    instance = _instance(positions=positions)
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5, clock=lambda: 1.0)
    config = TabuSearchConfig(
        iteration_stop=IterationStop(iterations),
        stop_criteria=(stop,),
    )

    result = TabuSearch(config).solve(instance)

    assert result is not None
    assert result.best_cost == 24
    assert result.completed_iterations == iterations
    assert stop.target_elapsed_seconds == 0.0


def test_timeout_stops_search_before_the_next_iteration() -> None:
    instance = _instance()
    clock = Mock(return_value=10.0)
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5, clock=clock)
    config = TabuSearchConfig(iteration_stop=IterationStop(10), stop_criteria=(stop,))
    clock.return_value = 15.0

    result = TabuSearch(config).solve(instance)

    assert result is not None
    assert result.completed_iterations == 0
    assert stop.target_elapsed_seconds is None


def test_another_stop_criterion_cannot_hide_a_target_hit() -> None:
    instance = _instance()
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5, clock=lambda: 1.0)
    config = TabuSearchConfig(
        iteration_stop=IterationStop(10),
        stop_criteria=(IterationStop(1), stop),
    )

    TabuSearch(config).solve(instance)

    assert stop.target_elapsed_seconds == 0.0
