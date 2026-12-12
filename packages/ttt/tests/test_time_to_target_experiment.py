from unittest.mock import Mock

import pytest

from cvrp_core.domain import Client, Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.experiment_config import ExperimentConfig
from cvrp_ttt.run_result import RunResult, RunStatus
from cvrp_ttt.time_to_target_experiment import TimeToTargetExperiment


def _instance(
    positions: tuple[int, ...] = (1, 2, 9, 10),
    *,
    optimal_cost: int | None = 24,
    vehicle_count: int = 2,
) -> Instance:
    instance = Instance(
        depot=Depot(id=1, coord_x=0, coord_y=0),
        capacity=3,
        vehicle_count=vehicle_count,
        optimal_cost=optimal_cost,
    )
    for client_id, x in enumerate(positions, start=2):
        instance.add_client(Client(id=client_id, coord_x=x, coord_y=0, demand=1))
    return instance


def test_seed_order_and_per_run_budget_survive_timeout(search_clock: Mock) -> None:
    config = ExperimentConfig(
        tenure=TabuTenure(1, 2), n_runs=3, base_seed=-7, time_limit_seconds=5
    )
    search_clock.side_effect = [10, 11, 12, 20, 21, 26, 30, 31, 35]
    instance = _instance()

    result = TimeToTargetExperiment(config).run(instance)

    assert result.instance == instance
    assert result.config == config
    assert result.workers == 1
    assert result.runs == (
        RunResult(-7, 2, 24, RunStatus.TARGET_REACHED),
        RunResult(-8, 5, 38, RunStatus.TIMEOUT),
        RunResult(-9, 5, 24, RunStatus.TARGET_REACHED),
    )


def test_notifies_each_completion_before_starting_the_next_run(
    search_clock: Mock,
) -> None:
    config = ExperimentConfig(
        tenure=TabuTenure(1, 1), n_runs=2, base_seed=42, time_limit_seconds=5
    )
    search_clock.side_effect = [10, 11, 12, 20, 26]
    observations: list[tuple[RunResult, int]] = []

    def record(run: RunResult) -> None:
        observations.append((run, search_clock.call_count))

    result = TimeToTargetExperiment(config).run(_instance(), on_run_completed=record)

    assert observations == [(result.runs[0], 3), (result.runs[1], 5)]


def test_reusing_experiment_starts_with_the_same_seeds_and_fresh_results(
    search_clock: Mock,
) -> None:
    config = ExperimentConfig(
        tenure=TabuTenure(1, 1), n_runs=1, base_seed=42, time_limit_seconds=5
    )
    search_clock.side_effect = [10, 11, 12, 20, 26]
    experiment = TimeToTargetExperiment(config)

    first = experiment.run(_instance())
    second = experiment.run(_instance())

    assert first.runs == (RunResult(42, 2, 24, RunStatus.TARGET_REACHED),)
    assert second.runs == (RunResult(42, 5, None, RunStatus.TIMEOUT),)


def test_experiment_uses_configured_tenure_and_continues_after_exhaustion(
    search_clock: Mock,
) -> None:
    # With an unreachable target, the first tenure draw decides if inversion can repeat.
    instance = _instance((1, 2), optimal_cost=3, vehicle_count=1)
    config = ExperimentConfig(
        tenure=TabuTenure(0, 1), n_runs=2, base_seed=0, time_limit_seconds=5
    )
    search_clock.side_effect = [10, 11, 12, 20, 21, 22, 25]

    result = TimeToTargetExperiment(config).run(instance)

    assert result.runs == (
        RunResult(0, 2, 4, RunStatus.NO_ADMISSIBLE_MOVE),
        RunResult(1, 5, 4, RunStatus.TIMEOUT),
    )


def test_notifications_follow_completion_but_results_follow_seed_order() -> None:
    config = ExperimentConfig(
        tenure=TabuTenure(1, 2), n_runs=3, base_seed=-7, time_limit_seconds=5
    )
    completions = [
        RunResult(seed, 1, 24, RunStatus.TARGET_REACHED) for seed in (-9, -7, -8)
    ]
    executor = Mock(workers=2)
    executor.execute.return_value = iter(completions)
    received: list[RunResult] = []

    result = TimeToTargetExperiment(config, executor=executor).run(
        _instance(), on_run_completed=received.append
    )

    assert received == completions
    assert [run.seed for run in result.runs] == [-7, -8, -9]
    assert result.workers == 2


def test_experiment_rejects_an_instance_without_a_known_optimum() -> None:
    config = ExperimentConfig(
        tenure=TabuTenure(1, 2), n_runs=2, base_seed=0, time_limit_seconds=5
    )
    instance = _instance(optimal_cost=None)

    with pytest.raises(ValueError, match="optimal_cost"):
        TimeToTargetExperiment(config).run(instance)
