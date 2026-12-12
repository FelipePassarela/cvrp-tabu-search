import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest


def _instance(directory: Path, *, optimum: int | None = 4, capacity: int = 2) -> Path:
    path = directory / "sample.vrp"
    comment = f"COMMENT : Optimal value: {optimum}" if optimum else ""
    path.write_text(
        f"""NAME : line-k1
{comment}
CAPACITY : {capacity}
NODE_COORD_SECTION
1 0 0
2 1 0
3 2 0
DEMAND_SECTION
1 0
2 1
3 1
DEPOT_SECTION
1
-1
EOF
""",
        encoding="utf-8",
    )
    return path


def _cli(directory: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "cvrp_ttt", *args],
        cwd=directory,
        capture_output=True,
        text=True,
        check=False,
    )


def _run(path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return _cli(path.parent, path.name, "--runs", "2", "--time-limit", "5", *args)


@dataclass(frozen=True)
class ExperimentOutput:
    stdout: str
    directory: Path


@pytest.fixture(scope="module")
def default_output(tmp_path_factory: pytest.TempPathFactory) -> ExperimentOutput:
    directory = tmp_path_factory.mktemp("defaults")
    result = _run(_instance(directory))

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    return ExperimentOutput(result.stdout, directory / "results" / "ttt")


def test_module_reports_target_hits(default_output: ExperimentOutput) -> None:
    assert "Instance: line-k1" in default_output.stdout
    assert "Target reached: 2/2 (100.00%)" in default_output.stdout


def test_json_records_default_seeds(default_output: ExperimentOutput) -> None:
    report = default_output.directory / "sample.json"
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["config"]["base_seed"] == 42
    assert data["workers"] == 1
    assert [run["seed"] for run in data["runs"]] == [42, 43]


def test_default_plot_is_png(default_output: ExperimentOutput) -> None:
    plot = default_output.directory / "sample.png"
    assert plot.read_bytes().startswith(b"\x89PNG")


def test_existing_plot_blocks_export_without_overwrite(tmp_path: Path) -> None:
    path = _instance(tmp_path)
    plot = tmp_path / "sample.svg"
    plot.write_text("previous", encoding="utf-8")

    conflict = _run(path, "--output-dir", ".", "--plot-format", "svg")

    assert conflict.returncode == 1
    assert "--overwrite" in conflict.stderr
    assert plot.read_text(encoding="utf-8") == "previous"
    assert not (tmp_path / "sample.json").exists()


def test_overwrite_replaces_existing_plot(tmp_path: Path) -> None:
    path = _instance(tmp_path)
    plot = tmp_path / "sample.svg"
    plot.write_text("previous", encoding="utf-8")

    result = _run(path, "--output-dir", ".", "--plot-format", "svg", "--overwrite")

    assert result.returncode == 0, result.stderr
    assert "<svg" in plot.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def custom_output(tmp_path_factory: pytest.TempPathFactory) -> ExperimentOutput:
    directory = tmp_path_factory.mktemp("custom")
    path = _instance(directory, optimum=3)
    result = _run(
        path,
        "--base-seed",
        "-7",
        "--tabu-tenure-min",
        "2",
        "--tabu-tenure-max",
        "2",
        "--output-dir",
        ".",
    )

    assert result.returncode == 0, result.stderr
    return ExperimentOutput(result.stdout, directory)


def test_module_reports_no_admissible_moves(custom_output: ExperimentOutput) -> None:
    assert "No admissible move: 2" in custom_output.stdout


def test_json_records_explicit_options(custom_output: ExperimentOutput) -> None:
    report = custom_output.directory / "sample.json"
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["config"]["tenure"] == {"minimum": 2, "maximum": 2}
    assert [run["seed"] for run in data["runs"]] == [-7, -8]


def test_parallel_workers_report_seeds_in_configured_order(tmp_path: Path) -> None:
    result = _run(_instance(tmp_path), "--workers", "2", "--base-seed", "-7")

    assert result.returncode == 0, result.stderr
    assert "Workers: 2" in result.stdout
    assert "Target reached: 2/2" in result.stdout
    report = tmp_path / "results" / "ttt" / "sample.json"
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["workers"] == 2
    assert [run["seed"] for run in data["runs"]] == [-7, -8]


def test_cli_rejects_zero_workers(tmp_path: Path) -> None:
    result = _run(_instance(tmp_path), "--workers", "0")
    assert result.returncode == 2
    assert "--workers" in result.stderr
    assert not (tmp_path / "results").exists()


def test_cli_rejects_zero_runs(tmp_path: Path) -> None:
    path = _instance(tmp_path)
    result = _cli(tmp_path, path.name, "--runs", "0", "--time-limit", "1")
    assert result.returncode == 2
    assert "--runs" in result.stderr


def test_no_progress_keeps_the_final_summary(tmp_path: Path) -> None:
    result = _run(_instance(tmp_path), "--no-progress")

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert "Target reached: 2/2" in result.stdout


def test_help_lists_experiment_options(tmp_path: Path) -> None:
    result = _cli(tmp_path, "--help")
    assert result.returncode == 0, result.stderr
    for option in (
        "--base-seed",
        "--runs",
        "--workers",
        "--time-limit",
        "--plot-format",
        "--overwrite",
    ):
        assert option in result.stdout


@pytest.mark.parametrize(
    ("optimum", "capacity", "message"),
    [(None, 2, "optimal_cost"), (4, 1, "First Fit")],
)
def test_experiment_errors_are_reported_without_tracebacks(
    tmp_path: Path, optimum: int | None, capacity: int, message: str
) -> None:
    result = _run(_instance(tmp_path, optimum=optimum, capacity=capacity))
    assert result.returncode == 1
    assert message in result.stderr
    assert "Traceback" not in result.stderr
    assert result.stdout == ""


@pytest.mark.parametrize("filename", ["missing.vrp", "invalid.vrp"])
def test_bad_input_is_an_argument_error(tmp_path: Path, filename: str) -> None:
    (tmp_path / "invalid.vrp").write_text("invalid", encoding="utf-8")
    result = _run(tmp_path / filename)
    assert result.returncode == 2
    assert "Traceback" not in result.stderr
    assert not (tmp_path / "results").exists()
