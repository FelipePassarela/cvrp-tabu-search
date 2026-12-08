import pytest
import typer
from typer.testing import CliRunner

from cvrp_calibration.cli import app
from cvrp_calibration.cli.args import build_sampler


@pytest.mark.parametrize(
    ("option", "values", "message"),
    [
        ("--trials", ("0",), "Invalid value"),
        ("--stagnation-limit", ("0", "3"), "Invalid value"),
        ("--tabu-tenure-max", ("4",), "requires 2 arguments"),
    ],
)
def test_argument_parser_rejects_invalid_values(
    option: str, values: tuple[str, ...], message: str
) -> None:
    result = CliRunner().invoke(app, [option, *values])

    assert result.exit_code == 2
    assert option in result.output
    assert message in result.output


def test_build_sampler_reports_the_option_with_reversed_bounds() -> None:
    with pytest.raises(typer.BadParameter) as error:
        build_sampler(
            max_iterations=(4, 2),
            stagnation_limit=(5, 5),
            tabu_tenure_min=(1, 1),
            tabu_tenure_max=(4, 4),
        )

    assert error.value.param_hint == "--max-iterations"


def test_build_sampler_rejects_incompatible_tabu_tenure_ranges() -> None:
    with pytest.raises(
        typer.BadParameter,
        match="Every tabu tenure minimum must have a feasible maximum",
    ):
        build_sampler(
            max_iterations=(0, 1),
            stagnation_limit=(5, 5),
            tabu_tenure_min=(1, 5),
            tabu_tenure_max=(4, 4),
        )
