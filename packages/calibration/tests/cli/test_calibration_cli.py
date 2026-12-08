import subprocess
import sys
from pathlib import Path

import pytest


def test_cli_reports_and_reproduces_the_winning_configuration(
    tmp_path: Path,
) -> None:
    path = _write_instance(tmp_path)

    first = _calibrate(path)
    repeated = _calibrate(path)

    assert first.returncode == repeated.returncode == 0, (first.stderr, repeated.stderr)
    assert first.stderr == repeated.stderr == ""
    assert first.stdout == repeated.stdout
    # One iteration can improve the initial crossing route to the perimeter.
    assert "Gap: 0.00%" in first.stdout
    assert "Best configuration: --max-iterations 1 " in first.stdout


def test_cli_help_describes_the_range_options(tmp_path: Path) -> None:
    result = _run_cli(tmp_path, "--help")

    assert result.returncode == 0, result.stderr
    assert "--max-iterations" in result.stdout
    assert "LOW HIGH" in result.stdout


def test_cli_reports_a_missing_file(tmp_path: Path) -> None:
    result = _calibrate(tmp_path / "missing.vrp")

    assert result.returncode == 2
    assert "missing.vrp" in result.stderr


@pytest.mark.parametrize("reference_cost", [None, "0"])
def test_cli_reports_a_missing_or_invalid_reference_cost(
    tmp_path: Path, reference_cost: str | None
) -> None:
    result = _calibrate(_write_instance(tmp_path, reference_cost=reference_cost))

    assert result.returncode == 1
    assert "positive reference cost" in result.stderr
    assert result.stdout == ""


def test_cli_reports_that_first_fit_cannot_construct_a_solution(tmp_path: Path) -> None:
    result = _calibrate(_write_instance(tmp_path, capacity=2))

    assert result.returncode == 1
    assert "First Fit cannot construct an initial solution" in result.stderr
    assert "Traceback" not in result.stderr
    assert result.stdout == ""


def _calibrate(path: Path) -> subprocess.CompletedProcess[str]:
    options = (
        ("--seed", "7"),
        ("--trials", "3"),
        ("--max-iterations", "0", "1"),
        ("--stagnation-limit", "5", "5"),
        ("--tabu-tenure-min", "1", "1"),
        ("--tabu-tenure-max", "4", "4"),
    )
    arguments = [path.name]
    for option in options:
        arguments.extend(option)
    return _run_cli(path.parent, *arguments)


def _run_cli(cwd: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "cvrp_calibration", *arguments],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def _write_instance(
    directory: Path, *, capacity: int = 3, reference_cost: str | None = "14"
) -> Path:
    path = directory / "rectangle-n4-k1.vrp"
    comment = f"COMMENT : Optimal value: {reference_cost}" if reference_cost else ""
    path.write_text(
        f"""\
        NAME : rectangle-n4-k1
        {comment}
        CAPACITY : {capacity}
        NODE_COORD_SECTION
        1 0 0
        2 0 3
        3 4 0
        4 4 3
        DEMAND_SECTION
        1 0
        2 1
        3 1
        4 1
        DEPOT_SECTION
        1
        -1
        EOF
        """,
        encoding="utf-8",
    )
    return path
