from collections import Counter
from collections.abc import Callable, Generator, Iterable
from contextlib import contextmanager

from rich.console import Console, RenderableType
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    TaskProgressColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)
from rich.text import Text

from ..run_result import RunResult, RunStatus


@contextmanager
def experiment_progress(
    console: Console, name: str, total: int, *, enabled: bool = True
) -> Generator[Callable[[RunResult], None] | None]:
    if not enabled or not console.is_interactive:
        yield None
        return

    with _ExperimentProgress(console, name, total) as progress:
        yield progress.on_run_completed


class _ExperimentProgress(Progress):
    def __init__(self, console: Console, name: str, total: int) -> None:
        # Rich renders the initial frame during Progress construction.
        self._title = Text(f"Time-to-Target · {name}", style="bold")
        self._counts: Counter[RunStatus] = Counter()
        super().__init__(
            BarColumn(),
            TaskProgressColumn(),
            MofNCompleteColumn(),
            TimeElapsedColumn(),
            "ETA",
            TimeRemainingColumn(),
            console=console,
            transient=True,
            refresh_per_second=1,
        )
        self._task_id = self.add_task(name, total=total)

    def on_run_completed(self, result: RunResult) -> None:
        self._counts[result.status] += 1
        self.update(self._task_id, advance=1, refresh=True)

    def get_renderables(self) -> Iterable[RenderableType]:
        yield self._title
        yield from super().get_renderables()
        yield Text(
            f"Target reached: {self._counts[RunStatus.TARGET_REACHED]}    "
            f"Timeouts: {self._counts[RunStatus.TIMEOUT]}    "
            f"No admissible move: {self._counts[RunStatus.NO_ADMISSIBLE_MOVE]}"
        )
