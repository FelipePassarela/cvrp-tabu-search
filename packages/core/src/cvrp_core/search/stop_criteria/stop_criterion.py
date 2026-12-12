from abc import ABC, abstractmethod

from ..search_progress import SearchProgress


class StopCriterion(ABC):
    @abstractmethod
    def should_stop(self, progress: SearchProgress) -> bool:
        """Decide whether to stop without side effects.

        Evaluation may short-circuit. Use a SearchObserver to record progress.
        """
