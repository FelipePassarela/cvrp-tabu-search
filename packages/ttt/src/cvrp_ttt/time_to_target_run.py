from collections.abc import Callable
from time import monotonic

from pydantic import ConfigDict, PositiveFloat, validate_call
from pydantic.dataclasses import dataclass as validated_dataclass

from cvrp_core.search.instance import Instance
from cvrp_core.search.tabu import TabuSearch, TabuSearchConfig, TabuTenure

from .run_result import RunResult
from .time_to_target_observer import TimeToTargetObserver
from .time_to_target_stop import TimeToTargetStop


@validated_dataclass(frozen=True, config=ConfigDict(strict=True, allow_inf_nan=False))
class TimeToTargetRun:
    """Run tabu search until the known optimum or the time limit is reached."""

    tenure: TabuTenure
    time_limit_seconds: PositiveFloat
    clock: Callable[[], float] = monotonic

    @validate_call(config=ConfigDict(strict=True))
    def run(self, instance: Instance, *, seed: int) -> RunResult:
        if instance.optimal_cost is None:
            raise ValueError("Time-to-target requires an instance with optimal_cost.")

        stop = TimeToTargetStop(instance.optimal_cost, self.time_limit_seconds)
        observer = TimeToTargetObserver(stop)
        config = TabuSearchConfig(tenure=self.tenure, stop_criteria=(stop,))
        search = TabuSearch(config, clock=self.clock)

        if search.solve(instance, seed=seed, observer=observer) is None:
            raise ValueError("First Fit cannot construct an initial solution.")
        return observer.result(seed=seed)
