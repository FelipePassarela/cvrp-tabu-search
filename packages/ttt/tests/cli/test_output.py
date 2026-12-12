from pathlib import Path

import pytest

from cvrp_core.domain import Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.cli.output import PlotFormat, export_result, prepare_output
from cvrp_ttt.experiment_config import ExperimentConfig
from cvrp_ttt.experiment_result import ExperimentResult
from cvrp_ttt.run_result import RunResult, RunStatus


@pytest.mark.parametrize("plot_format", list(PlotFormat))
def test_output_paths_use_the_input_stem_and_selected_format(
    tmp_path: Path, plot_format: PlotFormat
) -> None:
    directory = tmp_path / "results" / "ttt"
    paths = prepare_output(Path("data/example.v2.vrp"), directory, plot_format)

    assert directory.is_dir()
    assert paths.json == directory / "example.v2.json"
    assert paths.plot == directory / f"example.v2.{plot_format.value}"


@pytest.mark.parametrize("filename", ["example.json", "example.png"])
def test_output_conflicts_require_explicit_overwrite(
    tmp_path: Path, filename: str
) -> None:
    existing = tmp_path / filename
    existing.write_text("previous", encoding="utf-8")

    with pytest.raises(FileExistsError, match="--overwrite"):
        prepare_output(Path("example.vrp"), tmp_path, PlotFormat.PNG)

    prepare_output(Path("example.vrp"), tmp_path, PlotFormat.PNG, overwrite=True)
    assert existing.read_text(encoding="utf-8") == "previous"


def _experiment() -> ExperimentResult:
    instance = Instance(
        depot=Depot(id=1, coord_x=0, coord_y=0),
        capacity=2,
        vehicle_count=1,
        optimal_cost=4,
    )
    config = ExperimentConfig(
        tenure=TabuTenure(1, 2), n_runs=1, base_seed=42, time_limit_seconds=5
    )
    return ExperimentResult(
        instance=instance,
        config=config,
        runs=(RunResult(42, 1, 4, RunStatus.TARGET_REACHED),),
    )


def test_plot_failure_preserves_the_exported_json(tmp_path: Path) -> None:
    paths = prepare_output(Path("example.vrp"), tmp_path, PlotFormat.PNG)
    result = _experiment()
    paths.plot.mkdir()

    with pytest.raises(OSError):
        export_result(result, paths)

    assert paths.json.is_file()


def test_preserves_results_created_while_the_experiment_was_running(
    tmp_path: Path,
) -> None:
    paths = prepare_output(Path("example.vrp"), tmp_path, PlotFormat.PNG)
    paths.json.write_text("other experiment", encoding="utf-8")

    with pytest.raises(FileExistsError):
        export_result(_experiment(), paths)

    assert paths.json.read_text(encoding="utf-8") == "other experiment"
    assert not paths.plot.exists()
