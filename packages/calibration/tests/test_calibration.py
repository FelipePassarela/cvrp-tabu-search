from collections.abc import Callable
from dataclasses import replace

import pytest

from cvrp_calibration.calibration import Calibration
from cvrp_calibration.calibration_result import CalibrationResult
from cvrp_core.domain import Client, Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.stop_criteria import IterationStop
from cvrp_core.search.tabu import SearchResult, TabuSearch, TabuSearchConfig


class _FixedConfigurations:
    def __init__(self, *configs: TabuSearchConfig) -> None:
        self.configs = configs
        self.runs: list[tuple[int, int]] = []
        self.gaps: list[float] = []

    def minimize(
        self,
        evaluate: Callable[[TabuSearchConfig], float],
        *,
        n_trials: int,
        seed: int,
    ) -> CalibrationResult:
        self.runs.append((n_trials, seed))
        self.gaps = [evaluate(config) for config in self.configs]
        return CalibrationResult(best_config=self.configs[-1], mean_gap=self.gaps[-1])


@pytest.fixture
def rectangle_instance() -> Instance:
    instance = Instance(
        depot=Depot(id=1, coord_x=0, coord_y=0),
        capacity=3,
        vehicle_count=1,
        optimal_cost=14,
    )
    instance.add_client(Client(id=2, demand=1, coord_x=0, coord_y=3))
    instance.add_client(Client(id=3, demand=1, coord_x=4, coord_y=0))
    instance.add_client(Client(id=4, demand=1, coord_x=4, coord_y=3))
    return instance


def test_evaluates_each_configuration_on_the_same_instance_and_seed(
    rectangle_instance: Instance, monkeypatch: pytest.MonkeyPatch
) -> None:
    initial_route_config = TabuSearchConfig(stop_criteria=(IterationStop(0),))
    improvement_config = TabuSearchConfig(stop_criteria=(IterationStop(1),))
    optimizer = _FixedConfigurations(initial_route_config, improvement_config)
    calibration = Calibration(n_trials=2, optimizer=optimizer)
    calls: list[tuple[TabuSearchConfig, Instance, int | None]] = []
    solve = TabuSearch.solve

    def record_search(
        search: TabuSearch, instance: Instance, *, seed: int | None = None
    ) -> SearchResult | None:
        calls.append((search.config, instance, seed))
        return solve(search, instance, seed=seed)

    monkeypatch.setattr(TabuSearch, "solve", record_search)

    result = calibration.run(rectangle_instance, seed=7)

    # The initial route crosses the rectangle. One iteration finds the perimeter.
    initial_gap = (16 - 14) / 14
    assert optimizer.gaps == pytest.approx([initial_gap, 0.0])
    assert optimizer.runs == [(2, 7)]
    assert [(config, seed) for config, _, seed in calls] == [
        (initial_route_config, 7),
        (improvement_config, 7),
    ]
    assert all(instance is rectangle_instance for _, instance, _ in calls)
    assert result == CalibrationResult(best_config=improvement_config, mean_gap=0.0)


@pytest.mark.parametrize("n_trials", [0, -1])
def test_requires_a_positive_trial_budget(n_trials: int) -> None:
    with pytest.raises(ValueError, match="n_trials must be positive"):
        Calibration(n_trials=n_trials, optimizer=_FixedConfigurations())


def test_rejects_an_instance_without_a_reference_cost_before_optimization(
    rectangle_instance: Instance,
) -> None:
    instance = replace(rectangle_instance, optimal_cost=None)
    optimizer = _FixedConfigurations()
    calibration = Calibration(n_trials=1, optimizer=optimizer)

    with pytest.raises(ValueError, match="positive reference cost"):
        calibration.run(instance, seed=7)

    assert optimizer.runs == []


def test_reports_that_first_fit_cannot_construct_a_solution(
    rectangle_instance: Instance,
) -> None:
    instance = replace(rectangle_instance, capacity=1)
    config = TabuSearchConfig(stop_criteria=(IterationStop(1),))
    calibration = Calibration(n_trials=1, optimizer=_FixedConfigurations(config))

    with pytest.raises(
        ValueError, match="First Fit cannot construct an initial solution"
    ):
        calibration.run(instance, seed=7)
