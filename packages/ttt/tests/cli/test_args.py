import pytest
import typer

from cvrp_ttt.cli.args import build_experiment_config


@pytest.mark.parametrize("limit", [0, -1, float("nan"), float("inf")])
def test_invalid_time_limit_identifies_the_option(limit: float) -> None:
    with pytest.raises(typer.BadParameter) as error:
        build_experiment_config(2, 42, limit, 1, 5)
    assert error.value.param_hint == "--time-limit"


def test_reversed_tenure_bounds_identify_the_maximum() -> None:
    with pytest.raises(typer.BadParameter) as error:
        build_experiment_config(2, 42, 5, 4, 1)
    assert error.value.param_hint == "--tabu-tenure-max"
