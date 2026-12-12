import pytest
from pydantic import ValidationError

from cvrp_core.search.search_progress import SearchProgress
from cvrp_core.search.stop_criteria import StagnationStop


def test_stagnation_counts_ties_and_improvements_that_do_not_beat_the_best() -> None:
    progress = SearchProgress(best_cost=100)
    criterion = StagnationStop(stagnation_limit=3)
    assert not criterion.should_stop(progress)

    progress = progress.after_iteration(solution_cost=110, elapsed_seconds=0.0)
    progress = progress.after_iteration(solution_cost=105, elapsed_seconds=0.0)
    assert not criterion.should_stop(progress)

    progress = progress.after_iteration(solution_cost=100, elapsed_seconds=0.0)
    assert criterion.should_stop(progress)


def test_a_new_best_cost_restarts_the_stagnation_count() -> None:
    progress = SearchProgress(best_cost=100)
    criterion = StagnationStop(stagnation_limit=2)
    progress = progress.after_iteration(solution_cost=110, elapsed_seconds=0.0)

    progress = progress.after_iteration(solution_cost=90, elapsed_seconds=0.0)
    progress = progress.after_iteration(solution_cost=95, elapsed_seconds=0.0)

    assert progress.best_cost == 90
    assert not criterion.should_stop(progress)

    progress = progress.after_iteration(solution_cost=94, elapsed_seconds=0.0)
    assert criterion.should_stop(progress)


def test_stagnation_stop_rejects_a_zero_limit() -> None:
    with pytest.raises(ValidationError, match="stagnation_limit"):
        StagnationStop(stagnation_limit=0)
