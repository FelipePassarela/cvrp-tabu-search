from pathlib import Path

import pytest

from cvrp_core.domain import Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.cli.output import OutputPaths
from cvrp_ttt.cli.presenter import print_experiment_result
from cvrp_ttt.experiment_config import ExperimentConfig
from cvrp_ttt.experiment_result import ExperimentResult
from cvrp_ttt.run_result import RunResult, RunStatus


@pytest.fixture
def summary_lines(capsys: pytest.CaptureFixture[str]) -> list[str]:
    instance = Instance(
        name="line-k1",
        depot=Depot(id=1, coord_x=0, coord_y=0),
        vehicle_count=1,
        capacity=2,
        optimal_cost=4,
    )
    config = ExperimentConfig(
        tenure=TabuTenure(2, 5), n_runs=3, base_seed=1, time_limit_seconds=2.5
    )
    runs = (
        RunResult(1, 1, 4, RunStatus.TARGET_REACHED),
        RunResult(2, 2.5, None, RunStatus.TIMEOUT),
        RunResult(3, 2, 6, RunStatus.NO_ADMISSIBLE_MOVE),
    )
    result = ExperimentResult(instance=instance, config=config, runs=runs)
    paths = OutputPaths(json=Path("sample.json"), plot=Path("sample.pdf"))

    print_experiment_result(result, paths)

    return capsys.readouterr().out.splitlines()


def test_summary_shows_instance_and_configuration(summary_lines: list[str]) -> None:
    assert "Instance: line-k1" in summary_lines
    assert "Target cost: 4" in summary_lines
    assert "Runs: 3" in summary_lines
    assert "Base seed: 1" in summary_lines
    assert "Time limit: 2.5 s" in summary_lines
    assert "Tabu tenure: 2-5" in summary_lines


def test_summary_counts_every_outcome(summary_lines: list[str]) -> None:
    assert "Target reached: 1/3 (33.33%)" in summary_lines
    assert "Timeouts: 1" in summary_lines
    assert "No admissible move: 1" in summary_lines


def test_summary_lists_both_artifacts(summary_lines: list[str]) -> None:
    assert "Results: sample.json" in summary_lines
    assert "Plot: sample.pdf" in summary_lines
