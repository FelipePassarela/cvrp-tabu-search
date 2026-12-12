import json
from pathlib import Path

from cvrp_core.domain import Client, Depot
from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuTenure
from cvrp_ttt.experiment_config import ExperimentConfig
from cvrp_ttt.experiment_result import ExperimentResult
from cvrp_ttt.report.json_exporter import export_json
from cvrp_ttt.run_result import RunResult, RunStatus


def _experiment(name: str | None) -> ExperimentResult:
    instance = Instance(
        name=name,
        depot=Depot(id=1, coord_x=0, coord_y=0),
        capacity=3,
        vehicle_count=2,
        optimal_cost=24,
    )
    for client_id, x in enumerate((1, 2, 9, 10), start=2):
        instance.add_client(Client(id=client_id, coord_x=x, coord_y=0, demand=1))
    config = ExperimentConfig(
        tenure=TabuTenure(1, 5), n_runs=3, base_seed=42, time_limit_seconds=5
    )
    runs = (
        RunResult(42, 1.25, 24, RunStatus.TARGET_REACHED),
        RunResult(43, 5, None, RunStatus.TIMEOUT),
        RunResult(44, 2, 30, RunStatus.NO_ADMISSIBLE_MOVE),
    )
    return ExperimentResult(instance=instance, config=config, runs=runs)


def test_export_includes_only_instance_metadata_and_preserves_utf8(
    tmp_path: Path,
) -> None:
    destination = tmp_path / "experiment.json"

    export_json(_experiment("São José-k2"), destination)

    content = destination.read_text(encoding="utf-8")
    assert "São José-k2" in content
    report = json.loads(content)
    assert set(report) == {"instance", "config", "workers", "runs"}
    assert report["instance"] == {
        "name": "São José-k2",
        "optimal_cost": 24,
        "vehicle_count": 2,
        "capacity": 3,
    }


def test_export_preserves_settings_and_ordered_observations(tmp_path: Path) -> None:
    destination = tmp_path / "experiment.json"

    export_json(_experiment(None), destination)

    report = json.loads(destination.read_text(encoding="utf-8"))
    assert report["instance"]["name"] is None
    assert report["config"] == {
        "tenure": {"minimum": 1, "maximum": 5},
        "n_runs": 3,
        "base_seed": 42,
        "time_limit_seconds": 5.0,
    }
    assert report["runs"] == [
        {
            "seed": 42,
            "elapsed_seconds": 1.25,
            "best_cost": 24,
            "status": "target_reached",
        },
        {"seed": 43, "elapsed_seconds": 5.0, "best_cost": None, "status": "timeout"},
        {
            "seed": 44,
            "elapsed_seconds": 2.0,
            "best_cost": 30,
            "status": "no_admissible_move",
        },
    ]
