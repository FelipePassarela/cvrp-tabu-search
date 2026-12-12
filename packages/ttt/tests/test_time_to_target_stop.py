import pytest

from cvrp_core.search.search_progress import SearchProgress
from cvrp_ttt.time_to_target_stop import TimeToTargetStop


@pytest.mark.parametrize(
    ("elapsed", "cost", "should_stop"),
    [
        (1.0, 25, False),
        (1.0, 24, True),
        (1.0, 23, True),
        (5.0, 25, True),
        (5.1, 25, True),
    ],
)
def test_stops_at_the_target_or_deadline(
    elapsed: float, cost: int, should_stop: bool
) -> None:
    stop = TimeToTargetStop(target_cost=24, time_limit_seconds=5)
    progress = SearchProgress(best_cost=cost, elapsed_seconds=elapsed)

    assert stop.should_stop(progress) is should_stop


@pytest.mark.parametrize("limit", [0, -1, True, float("inf"), float("nan")])
def test_requires_a_finite_positive_deadline(limit: float) -> None:
    with pytest.raises(ValueError, match="time_limit_seconds"):
        TimeToTargetStop(target_cost=24, time_limit_seconds=limit)


@pytest.mark.parametrize("target_cost", [0, -1, True])
def test_requires_a_positive_target_cost(target_cost: int) -> None:
    with pytest.raises(ValueError, match="target_cost"):
        TimeToTargetStop(target_cost=target_cost, time_limit_seconds=5)
