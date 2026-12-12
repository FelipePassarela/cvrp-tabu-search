from enum import StrEnum

from pydantic import ConfigDict, NonNegativeFloat, NonNegativeInt
from pydantic.dataclasses import dataclass as validated_dataclass


class RunStatus(StrEnum):
    TARGET_REACHED = "target_reached"
    TIMEOUT = "timeout"
    NO_ADMISSIBLE_MOVE = "no_admissible_move"


@validated_dataclass(frozen=True, config=ConfigDict(strict=True, allow_inf_nan=False))
class RunResult:
    """One observation. The best cost is unknown if First Fit exceeded the deadline."""

    seed: int
    elapsed_seconds: NonNegativeFloat
    best_cost: NonNegativeInt | None
    status: RunStatus

    @property
    def reached_target(self) -> bool:
        return self.status is RunStatus.TARGET_REACHED
