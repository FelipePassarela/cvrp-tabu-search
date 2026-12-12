from pydantic import ConfigDict, PositiveFloat, PositiveInt
from pydantic.dataclasses import dataclass as validated_dataclass

from cvrp_core.search.search_progress import SearchProgress
from cvrp_core.search.stop_criteria import StopCriterion


@validated_dataclass(frozen=True, config=ConfigDict(strict=True, allow_inf_nan=False))
class TimeToTargetStop(StopCriterion):
    """Stop at the first target hit or when the run exhausts its time budget."""

    target_cost: PositiveInt
    time_limit_seconds: PositiveFloat

    def reached_target(self, progress: SearchProgress) -> bool:
        return (
            progress.best_cost <= self.target_cost
            and progress.elapsed_seconds <= self.time_limit_seconds
        )

    def should_stop(self, progress: SearchProgress) -> bool:
        return (
            self.reached_target(progress)
            or progress.elapsed_seconds >= self.time_limit_seconds
        )
