from cvrp_core.search.search_progress import SearchProgress

from .run_result import RunResult, RunStatus
from .time_to_target_stop import TimeToTargetStop


class TimeToTargetObserver:
    """Track the first hit and the best cost observed within one run's budget."""

    def __init__(self, stop: TimeToTargetStop) -> None:
        self._stop = stop
        self._last_progress: SearchProgress | None = None
        self._best_cost: int | None = None

    @property
    def target_elapsed_seconds(self) -> float | None:
        if self._last_progress is None or not self._stop.reached_target(
            self._last_progress
        ):
            return None
        return self._last_progress.elapsed_seconds

    def on_progress(self, progress: SearchProgress) -> None:
        if self._last_progress is not None and self._stop.should_stop(
            self._last_progress
        ):
            return

        self._last_progress = progress
        if progress.elapsed_seconds <= self._stop.time_limit_seconds:
            self._best_cost = progress.best_cost

    def result(self, *, seed: int) -> RunResult:
        """End the observation at the first hit, deadline or last completed step."""
        if self._last_progress is None:
            raise RuntimeError("Cannot report a run without search progress.")

        elapsed = self._last_progress.elapsed_seconds
        if self.target_elapsed_seconds is not None:
            status = RunStatus.TARGET_REACHED
        elif elapsed >= self._stop.time_limit_seconds:
            status = RunStatus.TIMEOUT
        else:
            status = RunStatus.NO_ADMISSIBLE_MOVE

        return RunResult(
            seed=seed,
            elapsed_seconds=min(elapsed, self._stop.time_limit_seconds),
            best_cost=self._best_cost,
            status=status,
        )
