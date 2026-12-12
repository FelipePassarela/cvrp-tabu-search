from unittest.mock import Mock

import pytest

from cvrp_core.search.tabu import search


@pytest.fixture
def search_clock(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Control only the monotonic clock used by tabu search for this test."""
    clock = Mock()
    monkeypatch.setattr(search, "monotonic", clock)
    return clock
