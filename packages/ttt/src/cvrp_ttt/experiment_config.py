from pydantic import ConfigDict, PositiveFloat, PositiveInt
from pydantic.dataclasses import dataclass as validated_dataclass

from cvrp_core.search.tabu import TabuTenure


@validated_dataclass(
    frozen=True, kw_only=True, config=ConfigDict(strict=True, allow_inf_nan=False)
)
class ExperimentConfig:
    """Fixed search settings and reproducible seeds for a single-instance experiment."""

    tenure: TabuTenure
    n_runs: PositiveInt
    base_seed: int
    time_limit_seconds: PositiveFloat

    @property
    def seeds(self) -> range:
        # Random uses the absolute value of integer seeds, so avoid crossing zero.
        step = -1 if self.base_seed < 0 else 1
        return range(self.base_seed, self.base_seed + step * self.n_runs, step)
