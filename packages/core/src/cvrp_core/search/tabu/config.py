from typing import Annotated

from pydantic import ConfigDict, Field
from pydantic.dataclasses import dataclass as validated_dataclass

from ..stop_criteria import IterationStop, StopCriterion
from .tenure import DEFAULT_TABU_TENURE, TabuTenure

DEFAULT_MAX_ITERATIONS = 60
DEFAULT_STOP_CRITERIA = (IterationStop(DEFAULT_MAX_ITERATIONS),)


@validated_dataclass(
    frozen=True, config=ConfigDict(arbitrary_types_allowed=True, extra="forbid")
)
class TabuSearchConfig:
    """Configure tabu tenure and search stopping criteria."""

    tenure: TabuTenure = DEFAULT_TABU_TENURE
    stop_criteria: Annotated[tuple[StopCriterion, ...], Field(min_length=1)] = (
        DEFAULT_STOP_CRITERIA
    )
