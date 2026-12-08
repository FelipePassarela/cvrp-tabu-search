from pathlib import Path

import typer
from optuna import logging as optuna_logging

from cvrp_core.search.instance import Instance
from cvrp_core.search.instance_factory import load_instance

from .args import (
    InstancePath,
    IterationRange,
    RandomSeed,
    StagnationRange,
    TabuTenureMaximumRange,
    TabuTenureMinimumRange,
    TrialBudget,
    build_sampler,
)
from .calibration import Calibration
from .calibration_result import CalibrationResult
from .optuna_calibration_optimizer import OptunaCalibrationOptimizer
from .presenter import print_calibration_result

app = typer.Typer(add_completion=False)


@app.command()
def run(
    path: InstancePath,
    seed: RandomSeed,
    trials: TrialBudget,
    max_iterations: IterationRange,
    stagnation_limit: StagnationRange,
    tabu_tenure_min: TabuTenureMinimumRange,
    tabu_tenure_max: TabuTenureMaximumRange,
) -> None:
    """Calibrate tabu search on one CVRP instance."""
    sampler = build_sampler(
        max_iterations, stagnation_limit, tabu_tenure_min, tabu_tenure_max
    )
    optimizer = OptunaCalibrationOptimizer(sampler=sampler)
    calibration = Calibration(n_trials=trials, optimizer=optimizer)
    instance = _read_instance(path)
    result = _run_calibration(calibration, instance, seed=seed)
    print_calibration_result(result, path, seed=seed, trials=trials)


def _read_instance(path: Path) -> Instance:
    try:
        return load_instance(path)
    except (OSError, ValueError) as error:
        raise typer.BadParameter(str(error), param_hint="PATH") from error


def _run_calibration(
    calibration: Calibration, instance: Instance, *, seed: int
) -> CalibrationResult:
    verbosity = optuna_logging.get_verbosity()
    optuna_logging.set_verbosity(optuna_logging.ERROR)
    try:
        return calibration.run(instance, seed=seed)
    except ValueError as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error
    finally:
        optuna_logging.set_verbosity(verbosity)
