from pathlib import Path
from xml.etree import ElementTree

from matplotlib import rc_context

from cvrp_core.domain import Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.experiment_config import ExperimentConfig
from cvrp_ttt.experiment_result import ExperimentResult
from cvrp_ttt.report.empirical_plot import empirical_points, export_plot
from cvrp_ttt.run_result import RunResult, RunStatus


def _experiment(*runs: RunResult, name: str | None = "A-n32-k5") -> ExperimentResult:
    instance = Instance(
        name=name,
        depot=Depot(id=1, coord_x=0, coord_y=0),
        capacity=100,
        vehicle_count=5,
        optimal_cost=784,
    )
    config = ExperimentConfig(
        tenure=TabuTenure(1, 5), n_runs=len(runs), base_seed=1, time_limit_seconds=10
    )
    return ExperimentResult(instance=instance, config=config, runs=runs)


def test_points_use_sorted_hit_times_and_all_attempts_in_the_denominator() -> None:
    result = _experiment(
        RunResult(1, 10, 784, RunStatus.TARGET_REACHED),
        RunResult(2, 10, None, RunStatus.TIMEOUT),
        RunResult(3, 2, 784, RunStatus.TARGET_REACHED),
        RunResult(4, 1, 800, RunStatus.NO_ADMISSIBLE_MOVE),
    )

    assert empirical_points(result) == [(2, 0.125), (10, 0.375)]


def test_tied_initial_hits_each_keep_their_rank() -> None:
    result = _experiment(
        RunResult(1, 0, 784, RunStatus.TARGET_REACHED),
        RunResult(2, 0, 784, RunStatus.TARGET_REACHED),
    )

    assert empirical_points(result) == [(0, 0.25), (0, 0.75)]


def test_export_connects_all_hits_without_averaging_tied_times(tmp_path: Path) -> None:
    result = _experiment(
        RunResult(1, 4, 784, RunStatus.TARGET_REACHED),
        RunResult(2, 1, 784, RunStatus.TARGET_REACHED),
        RunResult(3, 1, 784, RunStatus.TARGET_REACHED),
    )
    destination = tmp_path / "curve.svg"

    export_plot(result, destination)

    svg = ElementTree.parse(destination)
    curve = svg.find(".//{*}g[@id='ttt-curve']")
    assert curve is not None
    line = curve.find("{*}path")
    assert line is not None and "stroke:" in line.attrib["style"]
    markers = curve.findall(".//{*}use")
    assert len(markers) == 3
    assert markers[0].get("x") == markers[1].get("x")
    assert markers[0].get("y") != markers[1].get("y")


def test_plot_shades_the_curve_and_marks_when_half_the_runs_succeed(
    tmp_path: Path,
) -> None:
    result = _experiment(
        RunResult(1, 2.25, 784, RunStatus.TARGET_REACHED),
        RunResult(2, 1, 784, RunStatus.TARGET_REACHED),
        RunResult(3, 10, None, RunStatus.TIMEOUT),
        RunResult(4, 10, 810, RunStatus.TIMEOUT),
    )
    destination = tmp_path / "editorial.svg"

    with rc_context({"svg.fonttype": "none"}):
        export_plot(result, destination)

    svg = ElementTree.parse(destination)
    assert svg.find(".//{*}g[@id='ttt-area']") is not None
    assert "2º acerto em 2,25 s" in " ".join(svg.getroot().itertext())


def test_export_identifies_the_benchmark_target_and_run_counts(tmp_path: Path) -> None:
    result = _experiment(
        RunResult(1, 1, 784, RunStatus.TARGET_REACHED),
        RunResult(2, 10, 810, RunStatus.TIMEOUT),
        RunResult(3, 2, 800, RunStatus.NO_ADMISSIBLE_MOVE),
    )
    destination = tmp_path / "experiment.svg"

    with rc_context({"svg.fonttype": "none"}):
        export_plot(result, destination)

    labels = " ".join(ElementTree.parse(destination).getroot().itertext())
    for label in ("A-n32-k5", "784", "1/3", "Tempo (s)", "Probabilidade acumulada"):
        assert label in labels
    assert "1 timeout" in labels
    assert "1 sem movimento" in labels
    assert "º acerto" not in labels


def test_no_hits_still_produce_a_readable_plot(tmp_path: Path) -> None:
    result = _experiment(RunResult(1, 10, None, RunStatus.TIMEOUT), name=None)
    destination = tmp_path / "no-hits.png"

    assert empirical_points(result) == []
    export_plot(result, destination)

    assert destination.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
