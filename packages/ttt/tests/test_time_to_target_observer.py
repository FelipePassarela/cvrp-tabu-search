from unittest.mock import Mock

import pytest

from cvrp_core.domain import Client, Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.search_progress import SearchProgress
from cvrp_core.search.stop_criteria import IterationStop
from cvrp_core.search.tabu import TabuSearch, TabuSearchConfig
from cvrp_ttt.time_to_target_observer import TimeToTargetObserver
from cvrp_ttt.time_to_target_stop import TimeToTargetStop


def _instance(positions: tuple[int, ...] = (1, 2, 9, 10)) -> Instance:
    depot = Depot(id=1, coord_x=0, coord_y=0)
    instance = Instance(depot=depot, capacity=3, vehicle_count=2)
    for client_id, x in enumerate(positions, start=2):
        instance.add_client(Client(id=client_id, coord_x=x, coord_y=0, demand=1))
    return instance


def test_cannot_report_a_run_before_observing_the_initial_solution() -> None:
    observer = TimeToTargetObserver(
        TimeToTargetStop(target_cost=24, time_limit_seconds=5)
    )

    with pytest.raises(RuntimeError, match="progress"):
        observer.result(seed=1)


def test_observer_keeps_the_first_hit_even_if_the_search_continues() -> None:
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5)
    observer = TimeToTargetObserver(stop)
    observer.on_progress(SearchProgress(best_cost=30, elapsed_seconds=1.0))
    assert observer.target_elapsed_seconds is None

    observer.on_progress(SearchProgress(best_cost=23, elapsed_seconds=2.5))
    observer.on_progress(SearchProgress(best_cost=22, elapsed_seconds=3.0))

    assert observer.target_elapsed_seconds == 2.5


@pytest.mark.parametrize(("elapsed", "expected_hit"), [(5.0, 5.0), (5.1, None)])
def test_only_hits_by_the_deadline_count(
    elapsed: float, expected_hit: float | None
) -> None:
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5)
    observer = TimeToTargetObserver(stop)

    observer.on_progress(SearchProgress(best_cost=24, elapsed_seconds=elapsed))

    assert observer.target_elapsed_seconds == expected_hit


@pytest.mark.parametrize(
    ("positions", "iterations", "expected_elapsed"),
    [((12,), 0, 0.5), ((1, 2, 9, 10), 1, 1.5)],
)
def test_observer_records_hits_even_when_iteration_limit_stops_search_first(
    positions: tuple[int, ...],
    iterations: int,
    expected_elapsed: float,
    search_clock: Mock,
) -> None:
    instance = _instance(positions=positions)
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5)
    observer = TimeToTargetObserver(stop)
    config = TabuSearchConfig(stop_criteria=(IterationStop(iterations), stop))
    search_clock.side_effect = [10.0, 10.5, 11.5]

    result = TabuSearch(config).solve(instance, observer=observer)

    assert result is not None
    assert result.best_cost == 24
    assert result.completed_iterations == iterations
    assert observer.target_elapsed_seconds == expected_elapsed


def test_timeout_stops_search_before_the_next_iteration(search_clock: Mock) -> None:
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5)
    observer = TimeToTargetObserver(stop)
    config = TabuSearchConfig(stop_criteria=(stop,))
    search_clock.side_effect = [10.0, 15.0]

    result = TabuSearch(config).solve(_instance(), observer=observer)

    assert result is not None
    assert result.completed_iterations == 0
    assert observer.target_elapsed_seconds is None


def test_reusing_a_search_does_not_reuse_a_prior_hit(search_clock: Mock) -> None:
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5)
    config = TabuSearchConfig(stop_criteria=(stop,))
    search_clock.side_effect = [10.0, 10.5, 11.5, 20.0, 26.0]
    search = TabuSearch(config)
    first = TimeToTargetObserver(stop)
    second = TimeToTargetObserver(stop)

    search.solve(_instance(), observer=first)
    search.solve(_instance(), observer=second)

    assert first.target_elapsed_seconds == 1.5
    assert second.target_elapsed_seconds is None
