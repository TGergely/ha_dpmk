"""Times for the last stop of a line direction are worked out from the stops before it."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from custom_components.dpmk.api import Pattern
from custom_components.dpmk.routing import Router

DAY_TYPES = ("school", "holidays", "free")


class FakeApi:
    """Timetable pages by stop id; a stop that is missing has a page without any times."""

    def __init__(self, pages):
        self.pages = pages
        self.calls = []

    async def get_timetable(self, route, stop_id, seq):
        self.calls.append(stop_id)
        rows = self.pages.get(stop_id, [])
        return SimpleNamespace(tables={dtype: list(rows) for dtype in DAY_TYPES}, stops=[])


def make_router(pages):
    router = Router.__new__(Router)  # only the timetable cache and the page source are needed here
    router._tables = {}
    router.api = FakeApi(pages)
    return router


def last_stop_arrival(stops):
    pattern = Pattern("40001", "RA8", "A", "0", "End", tuple((s, str(i + 1)) for i, s in enumerate(stops)))
    router = make_router({"A": [("t1", 100)], "B": [("t1", 104)]})  # the last stop has no times
    tables = asyncio.run(router.table(pattern, stops[-1]))
    return tables, router.api.calls


def test_last_stop_gets_estimated_times():
    tables, _ = last_stop_arrival(["A", "B", "C"])
    assert tables["free"]["t1"] == 104 + 4  # the gap from A to B is 4 minutes


def test_a_last_stop_listed_twice_does_not_loop_forever():
    tables, calls = last_stop_arrival(["A", "B", "C", "C"])
    assert tables["free"]["t1"] == 104 + 4
    assert calls.count("C") == 1  # its own page was asked for once
