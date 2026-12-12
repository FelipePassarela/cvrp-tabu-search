from pathlib import Path

import pytest

from cvrp_calibration.calibration_result import CalibrationResult
from cvrp_calibration.cli.presenter import print_calibration_result
from cvrp_core.search.stop_criteria import IterationStop, StagnationStop
from cvrp_core.search.tabu import TabuSearchConfig, TabuTenure


def test_presenter_shows_the_gap_and_options_for_replaying_the_winner(
    capsys: pytest.CaptureFixture[str],
) -> None:
    config = TabuSearchConfig(
        tenure=TabuTenure(1, 4),
        stop_criteria=(
            IterationStop(1),
            StagnationStop(5),
        ),
    )
    result = CalibrationResult(best_config=config, mean_gap=0.125)

    print_calibration_result(result, Path("rectangle-n4-k1.vrp"), seed=7, trials=3)

    assert capsys.readouterr().out.splitlines() == [
        "Instance: rectangle-n4-k1.vrp",
        "Seed: 7",
        "Trials: 3",
        "Gap: 12.50%",
        (
            "Best configuration: --max-iterations 1 --stagnation-limit 5 "
            "--tabu-tenure-min 1 --tabu-tenure-max 4"
        ),
    ]
