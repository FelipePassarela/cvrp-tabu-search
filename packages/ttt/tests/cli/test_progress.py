from io import StringIO

import pytest
from rich.console import Console

from cvrp_ttt.cli.progress import experiment_progress
from cvrp_ttt.run_result import RunResult, RunStatus


def test_progress_advances_for_each_outcome(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TERM", "xterm")
    stream = StringIO()
    console = Console(
        file=stream,
        force_terminal=True,
        force_interactive=True,
        color_system=None,
        width=90,
    )

    with experiment_progress(console, "line-k1", 3) as notify:
        assert notify is not None
        notify(RunResult(1, 1, 4, RunStatus.TARGET_REACHED))
        assert "1/3" in stream.getvalue()
        notify(RunResult(2, 5, None, RunStatus.TIMEOUT))
        assert "2/3" in stream.getvalue()
        notify(RunResult(3, 2, 6, RunStatus.NO_ADMISSIBLE_MOVE))

    output = stream.getvalue()
    assert "line-k1" in output
    assert "3/3" in output
    assert "100%" in output
    assert "Target reached: 1" in output
    assert "Timeouts: 1" in output
    assert "No admissible move: 1" in output


@pytest.mark.parametrize(("terminal", "enabled"), [(False, True), (True, False)])
def test_hidden_progress_writes_nothing(terminal: bool, enabled: bool) -> None:
    stream = StringIO()
    console = Console(file=stream, force_terminal=terminal, force_interactive=terminal)

    with experiment_progress(console, "line-k1", 3, enabled=enabled) as notify:
        assert notify is None

    assert stream.getvalue() == ""
