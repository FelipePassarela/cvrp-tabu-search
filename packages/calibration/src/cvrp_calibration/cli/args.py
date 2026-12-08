from pathlib import Path
from typing import Annotated

import typer
from optuna.distributions import IntDistribution
from pydantic import ValidationError

from ..optuna.param_sampler import OptunaParamSampler

InstancePath = Annotated[
    Path,
    typer.Argument(
        exists=True, dir_okay=False, help="CVRP instance file with a reference cost."
    ),
]
TrialBudget = Annotated[
    int, typer.Option("--trials", min=1, help="Number of configurations to evaluate.")
]
RandomSeed = Annotated[
    int, typer.Option(help="Seed for sampling configurations and running tabu search.")
]
IterationRange = Annotated[
    tuple[int, int],
    typer.Option(
        min=0, metavar="LOW HIGH", help="Range for the maximum iteration count."
    ),
]
StagnationRange = Annotated[
    tuple[int, int],
    typer.Option(
        min=1,
        metavar="LOW HIGH",
        help="Range for the iteration limit without improvement.",
    ),
]
TabuTenureMinimumRange = Annotated[
    tuple[int, int],
    typer.Option(
        min=0, metavar="LOW HIGH", help="Range for the minimum tabu duration."
    ),
]
TabuTenureMaximumRange = Annotated[
    tuple[int, int],
    typer.Option(
        min=0, metavar="LOW HIGH", help="Range for the maximum tabu duration."
    ),
]


def build_sampler(
    max_iterations: tuple[int, int],
    stagnation_limit: tuple[int, int],
    tabu_tenure_min: tuple[int, int],
    tabu_tenure_max: tuple[int, int],
) -> OptunaParamSampler:
    try:
        return OptunaParamSampler(
            max_iterations=_distribution(max_iterations, "--max-iterations"),
            stagnation_limit=_distribution(stagnation_limit, "--stagnation-limit"),
            tabu_tenure_min=_distribution(tabu_tenure_min, "--tabu-tenure-min"),
            tabu_tenure_max=_distribution(tabu_tenure_max, "--tabu-tenure-max"),
        )
    except ValidationError as error:
        message = error.errors(include_url=False)[0]["msg"].removeprefix(
            "Value error, "
        )
        raise typer.BadParameter(message) from error


def _distribution(bounds: tuple[int, int], option: str) -> IntDistribution:
    try:
        return IntDistribution(*bounds)
    except ValueError as error:
        raise typer.BadParameter(str(error), param_hint=option) from error
