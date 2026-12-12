from pathlib import Path
from typing import Annotated

import typer
from pydantic import ValidationError

from cvrp_core.search.tabu import TabuTenure

from ..execution import DEFAULT_RUN_EXECUTOR, ParallelRunExecutor, RunExecutor
from ..experiment_config import ExperimentConfig
from .output import PlotFormat

InstancePath = Annotated[
    Path,
    typer.Argument(
        exists=True, dir_okay=False, help="CVRP instance with a known optimum."
    ),
]
RunCount = Annotated[int, typer.Option(min=1, help="Number of independent runs.")]
WorkerCount = Annotated[
    int,
    typer.Option(min=1, help="Maximum concurrent searches. Use 1 for sequential runs."),
]
BaseSeed = Annotated[
    int, typer.Option(help="First seed in the deterministic sequence.")
]
TimeLimit = Annotated[
    float, typer.Option(help="Positive time limit in seconds per run.")
]
TabuTenureMinimum = Annotated[
    int, typer.Option(min=0, help="Minimum tabu duration in iterations.")
]
TabuTenureMaximum = Annotated[
    int, typer.Option(min=0, help="Maximum tabu duration in iterations.")
]
OutputDirectory = Annotated[
    Path, typer.Option(file_okay=False, help="Directory for the JSON and plot.")
]
PlotFormatOption = Annotated[PlotFormat, typer.Option(help="Figure format.")]
Overwrite = Annotated[
    bool, typer.Option("--overwrite", help="Replace existing experiment files.")
]
NoProgress = Annotated[
    bool, typer.Option("--no-progress", help="Hide the interactive progress bar.")
]


def build_executor(workers: int) -> RunExecutor:
    if workers == 1:
        return DEFAULT_RUN_EXECUTOR
    return ParallelRunExecutor(workers=workers)


def build_experiment_config(
    runs: int,
    base_seed: int,
    time_limit: float,
    tabu_tenure_min: int,
    tabu_tenure_max: int,
) -> ExperimentConfig:
    try:
        tenure = TabuTenure(minimum=tabu_tenure_min, maximum=tabu_tenure_max)
    except ValidationError as error:
        raise typer.BadParameter(
            "Must be at least --tabu-tenure-min.", param_hint="--tabu-tenure-max"
        ) from error

    try:
        return ExperimentConfig(
            tenure=tenure,
            n_runs=runs,
            base_seed=base_seed,
            time_limit_seconds=time_limit,
        )
    except ValidationError as error:
        detail = error.errors(include_url=False)[0]
        option = {
            "time_limit_seconds": "--time-limit",
            "n_runs": "--runs",
            "base_seed": "--base-seed",
        }
        raise typer.BadParameter(
            detail["msg"], param_hint=option[str(detail["loc"][0])]
        ) from error
