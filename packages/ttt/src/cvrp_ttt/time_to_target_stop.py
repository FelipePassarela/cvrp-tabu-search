from collections.abc import Callable
from time import monotonic

from pydantic import ConfigDict, PositiveFloat, PositiveInt, validate_call

from cvrp_core.search.search_progress import SearchProgress
from cvrp_core.search.stop_criteria import StopCriterion


class TimeToTargetStop(StopCriterion):
    """Measure one run from construction, including initial solution generation."""

    @validate_call(config=ConfigDict(strict=True, allow_inf_nan=False))
    def __init__(
        self,
        target_cost: PositiveInt,
        time_limit_seconds: PositiveFloat,
        *,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self._target_cost = target_cost
        self._time_limit_seconds = time_limit_seconds
        self._target_elapsed_seconds: float | None = None
        self._clock = clock
        self._started_at = clock()

    @property
    def target_elapsed_seconds(self) -> float | None:
        """Time of the first observed hit, or None if no hit was seen by the deadline."""
        return self._target_elapsed_seconds

    def should_stop(self, progress: SearchProgress) -> bool:
        if self._target_elapsed_seconds is not None:
            return True

        elapsed = self._clock() - self._started_at
        hit = self._record_target_if_reached(progress.best_cost, elapsed)
        return hit or elapsed >= self._time_limit_seconds

    def _record_target_if_reached(self, best_cost: int, elapsed: float) -> bool:
        if best_cost > self._target_cost or elapsed > self._time_limit_seconds:
            return False

        self._target_elapsed_seconds = elapsed
        return True
