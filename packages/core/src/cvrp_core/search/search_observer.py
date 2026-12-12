from typing import Protocol

from .search_progress import SearchProgress


class SearchObserver(Protocol):
    def on_progress(self, progress: SearchProgress) -> None:
        """Observe the initial solution and each completed iteration before stopping."""
        ...
