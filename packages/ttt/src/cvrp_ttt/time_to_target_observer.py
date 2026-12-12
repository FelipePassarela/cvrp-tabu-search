from cvrp_core.search.search_progress import SearchProgress

from .time_to_target_stop import TimeToTargetStop


class TimeToTargetObserver:
    """Record the first target hit for one search run."""

    def __init__(self, stop: TimeToTargetStop) -> None:
        self._stop = stop
        self._target_elapsed_seconds: float | None = None

    @property
    def target_elapsed_seconds(self) -> float | None:
        return self._target_elapsed_seconds

    def on_progress(self, progress: SearchProgress) -> None:
        if self._target_elapsed_seconds is None and self._stop.reached_target(progress):
            self._target_elapsed_seconds = progress.elapsed_seconds
