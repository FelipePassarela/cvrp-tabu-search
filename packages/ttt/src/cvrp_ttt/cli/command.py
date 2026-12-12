from pathlib import Path

import typer

from cvrp_core.search.instance import Instance
from cvrp_core.search.instance_factory import load_instance
from cvrp_core.search.tabu import DEFAULT_TABU_TENURE

from ..time_to_target_experiment import TimeToTargetExperiment
from .args import (
    BaseSeed,
    InstancePath,
    OutputDirectory,
    Overwrite,
    PlotFormatOption,
    RunCount,
    TabuTenureMaximum,
    TabuTenureMinimum,
    TimeLimit,
    build_experiment_config,
)
from .output import PlotFormat, export_result, prepare_output
from .presenter import print_experiment_result

app = typer.Typer(add_completion=False)


@app.command()
def run(
    path: InstancePath,
    runs: RunCount,
    time_limit: TimeLimit,
    base_seed: BaseSeed = 42,
    tabu_tenure_min: TabuTenureMinimum = DEFAULT_TABU_TENURE.minimum,
    tabu_tenure_max: TabuTenureMaximum = DEFAULT_TABU_TENURE.maximum,
    output_dir: OutputDirectory = Path("results/ttt"),
    plot_format: PlotFormatOption = PlotFormat.PNG,
    overwrite: Overwrite = False,
) -> None:
    """Measure time to the known optimum for one CVRP instance."""
    config = build_experiment_config(
        runs, base_seed, time_limit, tabu_tenure_min, tabu_tenure_max
    )
    instance = _read_instance(path)

    try:
        paths = prepare_output(path, output_dir, plot_format, overwrite=overwrite)
        result = TimeToTargetExperiment(config).run(instance)
        export_result(result, paths)
    except (OSError, ValueError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error

    print_experiment_result(result, paths)


def _read_instance(path: Path) -> Instance:
    try:
        return load_instance(path)
    except (OSError, ValueError) as error:
        raise typer.BadParameter(str(error), param_hint="PATH") from error
