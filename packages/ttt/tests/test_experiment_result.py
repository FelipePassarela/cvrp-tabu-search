import pytest
from pydantic import ValidationError

from cvrp_core.domain import Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.experiment_config import ExperimentConfig
from cvrp_ttt.experiment_result import ExperimentResult
from cvrp_ttt.run_result import RunResult, RunStatus


def _instance(optimal_cost: int | None = 24) -> Instance:
    return Instance(
        depot=Depot(id=1, coord_x=0, coord_y=0),
        capacity=3,
        vehicle_count=2,
        optimal_cost=optimal_cost,
    )


def _config(n_runs: int = 1) -> ExperimentConfig:
    return ExperimentConfig(
        tenure=TabuTenure(1, 5), n_runs=n_runs, base_seed=42, time_limit_seconds=5
    )


def test_result_preserves_the_instance_settings_and_all_observations() -> None:
    instance = _instance()
    config = _config(n_runs=3)
    runs = (
        RunResult(42, 5, 24, RunStatus.TARGET_REACHED),
        RunResult(43, 5, None, RunStatus.TIMEOUT),
        RunResult(44, 2, 30, RunStatus.NO_ADMISSIBLE_MOVE),
    )

    result = ExperimentResult(instance=instance, config=config, runs=runs)

    assert result.instance == instance
    assert result.config == config
    assert result.runs == runs


@pytest.mark.parametrize("seeds", [(), (42,), (42, 42), (42, 44), (42, 43, 44)])
def test_requires_one_run_per_configured_seed(seeds: tuple[int, ...]) -> None:
    runs = tuple(RunResult(seed, 1, 24, RunStatus.TARGET_REACHED) for seed in seeds)

    with pytest.raises(ValidationError, match="seed"):
        ExperimentResult(instance=_instance(), config=_config(n_runs=2), runs=runs)


def test_requires_a_positive_worker_count() -> None:
    run = RunResult(42, 1, 24, RunStatus.TARGET_REACHED)
    with pytest.raises(ValidationError, match="workers"):
        ExperimentResult(instance=_instance(), config=_config(), runs=(run,), workers=0)


def test_requires_a_known_target() -> None:
    run = RunResult(42, 5, 30, RunStatus.TIMEOUT)
    with pytest.raises(ValidationError, match="optimal_cost"):
        ExperimentResult(instance=_instance(None), config=_config(), runs=(run,))


@pytest.mark.parametrize(
    "run",
    [
        RunResult(42, 6, 24, RunStatus.TARGET_REACHED),
        RunResult(42, 4, 30, RunStatus.TIMEOUT),
        RunResult(42, 5, 30, RunStatus.NO_ADMISSIBLE_MOVE),
        RunResult(42, 1, 30, RunStatus.TARGET_REACHED),
        RunResult(42, 1, None, RunStatus.TARGET_REACHED),
        RunResult(42, 5, 24, RunStatus.TIMEOUT),
        RunResult(42, 1, None, RunStatus.NO_ADMISSIBLE_MOVE),
    ],
)
def test_rejects_observations_inconsistent_with_the_target_or_deadline(
    run: RunResult,
) -> None:
    with pytest.raises(ValidationError, match="42"):
        ExperimentResult(instance=_instance(), config=_config(), runs=(run,))
