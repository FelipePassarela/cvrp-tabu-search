from pathlib import Path

from pydantic import TypeAdapter

from ..experiment_result import ExperimentResult

_RESULT_ADAPTER = TypeAdapter(ExperimentResult)


def export_json(result: ExperimentResult, destination: Path) -> None:
    """Write the benchmark metadata, settings and ordered observations as UTF-8 JSON."""
    content = _RESULT_ADAPTER.dump_json(
        result,
        include={
            "instance": {"name", "optimal_cost", "vehicle_count", "capacity"},
            "config": True,
            "workers": True,
            "runs": True,
        },
        indent=2,
    )
    destination.write_bytes(content + b"\n")
