from dataclasses import replace

import pytest
from pydantic import ValidationError

from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.experiment_config import ExperimentConfig


@pytest.mark.parametrize(
    ("base_seed", "expected"),
    [(42, (42, 43, 44)), (0, (0, 1, 2)), (-1, (-1, -2, -3))],
)
def test_seeds_are_repeatable_and_have_distinct_magnitudes(
    base_seed: int, expected: tuple[int, ...]
) -> None:
    config = ExperimentConfig(
        tenure=TabuTenure(1, 5), n_runs=3, base_seed=base_seed, time_limit_seconds=5
    )

    assert tuple(config.seeds) == expected
    extended = replace(config, n_runs=4)
    assert tuple(extended.seeds[:3]) == expected


@pytest.mark.parametrize("n_runs", [0, -1, True])
def test_requires_positive_run_count(n_runs: int) -> None:
    with pytest.raises(ValidationError, match="n_runs"):
        ExperimentConfig(
            tenure=TabuTenure(1, 5), n_runs=n_runs, base_seed=0, time_limit_seconds=5
        )


@pytest.mark.parametrize("limit", [0, -1, True, float("inf"), float("nan")])
def test_requires_finite_positive_time_limit(limit: float) -> None:
    config = ExperimentConfig(
        tenure=TabuTenure(1, 5), n_runs=1, base_seed=0, time_limit_seconds=5
    )
    with pytest.raises(ValidationError, match="time_limit_seconds"):
        replace(config, time_limit_seconds=limit)
