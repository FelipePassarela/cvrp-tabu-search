from concurrent.futures import BrokenExecutor
from pathlib import Path

import typer
from rich.console import Console

from cvrp_core.search.instance import Instance
from cvrp_core.search.instance_factory import load_instance
from cvrp_core.search.tabu import DEFAULT_TABU_TENURE

from ..experiment_result import ExperimentResult
from ..time_to_target_experiment import TimeToTargetExperiment
from .args import (
    BaseSeed,
    InstancePath,
    NoProgress,
    OutputDirectory,
    Overwrite,
    PlotFormatOption,
    RunCount,
    TabuTenureMaximum,
    TabuTenureMinimum,
    TimeLimit,
    WorkerCount,
    build_executor,
    build_experiment_config,
)
from .output import PlotFormat, export_result, prepare_output
from .presenter import print_experiment_result
from .progress import experiment_progress

app = typer.Typer(add_completion=False)


@app.command()
def run(
    path: InstancePath,
    runs: RunCount,
    time_limit: TimeLimit,
    base_seed: BaseSeed = 42,
    workers: WorkerCount = 1,
    tabu_tenure_min: TabuTenureMinimum = DEFAULT_TABU_TENURE.minimum,
    tabu_tenure_max: TabuTenureMaximum = DEFAULT_TABU_TENURE.maximum,
    output_dir: OutputDirectory = Path("results/ttt"),
    plot_format: PlotFormatOption = PlotFormat.PNG,
    overwrite: Overwrite = False,
    no_progress: NoProgress = False,
) -> None:
    """Measure time to the known optimum for one CVRP instance."""
    config = build_experiment_config(
        runs, base_seed, time_limit, tabu_tenure_min, tabu_tenure_max
    )
    instance = _read_instance(path)
    experiment = TimeToTargetExperiment(config, executor=build_executor(workers))

    try:
        paths = prepare_output(path, output_dir, plot_format, overwrite=overwrite)
        result = _run_experiment(
            experiment,
            instance,
            instance.name or path.stem,
            show_progress=not no_progress,
        )
        export_result(result, paths)
    except (OSError, ValueError, BrokenExecutor) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error

    print_experiment_result(result, paths)


def _run_experiment(
    experiment: TimeToTargetExperiment,
    instance: Instance,
    name: str,
    *,
    show_progress: bool,
) -> ExperimentResult:
    console = Console(stderr=True)
    with experiment_progress(
        console, name, experiment.config.n_runs, enabled=show_progress
    ) as notify:
        return experiment.run(instance, on_run_completed=notify)


def _read_instance(path: Path) -> Instance:
    try:
        return load_instance(path)
    except (OSError, ValueError) as error:
        raise typer.BadParameter(str(error), param_hint="PATH") from error
