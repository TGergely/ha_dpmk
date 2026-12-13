"""Client and parsers for the public dpmk.sk timetable pages and live feed."""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field

import aiohttp

from .const import BASE_URL

HEADERS = {"User-Agent": "Mozilla/5.0 (Home Assistant dpmk integration)"}
TIMEOUT = aiohttp.ClientTimeout(total=20)


@dataclass(frozen=True)
class Route:
    """One line in one direction serving a stop."""

    line_id: str
    line: str
    line_type: str
    destination: str
    seq: str
    direction: str

    @property
    def key(self) -> str:
        return f"{self.line_id}_{self.direction}"

    def to_json(self) -> list[str]:
        return [self.line_id, self.line, self.line_type, self.destination, self.seq, self.direction]

    @classmethod
    def from_json(cls, data: list[str]) -> "Route":
        return cls(*[str(x) for x in data])


@dataclass
class Stop:
    stop_id: str
    name: str
    routes: list[Route] = field(default_factory=list)


@dataclass
class Timetable:
    """Parsed line page: stops in travel order and times per day type."""

    stops: list[tuple[str, str]]  # (stop_id, seq), first = origin
    tables: dict[str, list[tuple[str, int]]]  # day type -> [(conn_id, minutes)]
    # derived data (sorted times, start-time lookups) that schedule.py builds once and reuses
    _cache: dict = field(default_factory=dict, init=False, repr=False, compare=False)

    def to_json(self) -> dict:
        return {"stops": [list(s) for s in self.stops], "tables": {d: [list(r) for r in rows] for d, rows in self.tables.items()}}

    @classmethod
    def from_json(cls, data: dict) -> "Timetable":
        return cls(
            [(str(s), str(q)) for s, q in data["stops"]],
            {str(d): [(str(c), int(m)) for c, m in rows] for d, rows in data["tables"].items()},
        )


@dataclass(frozen=True)
class Pattern:
    """One line in one direction with every stop it serves, in travel order."""

    line_id: str
    line: str
    line_type: str
    direction: str
    destination: str
    stops: tuple[tuple[str, str], ...]  # (stop_id, seq) first stop first

    def completed(self, page_stops: list[tuple[str, str]]) -> "Pattern":
        """This pattern with the stops of a timetable page of the same line direction.

        The line page does not link the last stop, but the timetable page lists every stop in order.
        The page is used only when it continues this pattern (the same stops first, then more).
        """
        stops = tuple((str(s), str(q)) for s, q in page_stops)
        if len(stops) > len(self.stops) and stops[: len(self.stops)] == self.stops:
            return Pattern(self.line_id, self.line, self.line_type, self.direction, self.destination, stops)
        return self

    def to_json(self) -> list:
        return [self.line_id, self.line, self.line_type, self.direction, self.destination,
                [list(s) for s in self.stops]]

    @classmethod
    def from_json(cls, data: list) -> "Pattern":
        line_id, line, line_type, direction, destination, stops = data
        return cls(str(line_id), str(line), str(line_type), str(direction), str(destination),
                   tuple((str(s), str(q)) for s, q in stops))


def _strip(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text).strip()


def day_type(label: str) -> str:
    """Classify a timetable header into school / holidays / free."""
    norm = unicodedata.normalize("NFKD", label.lower())
    norm = "".join(c for c in norm if not unicodedata.combining(c))
    if "prazdn" in norm:
        return "holidays"
    if "volne" in norm or "sobot" in norm or "nedel" in norm:
        return "free"
    return "school"


def parse_stop_page(html: str, stop_id: str) -> Stop:
    m = re.search(r"<h1[^>]*>\s*Zast[^<]*?\s(.*?)</h1>", html, re.S)
    name = _strip(m.group(1)) if m else stop_id
    routes: list[Route] = []
    for row in re.split(r"<tr\b", html)[1:]:
        r = re.search(
            r'line--type-(\w+) line--name-([^"]+)".*?'
            r'href="/cp/linka/(\d+)/\d+/(\d+)/(\d)">(.*?)</a>',
            row,
            re.S,
        )
        if r:
            routes.append(
                Route(r.group(3), r.group(2), r.group(1), _strip(r.group(6)), r.group(4), r.group(5))
            )
    return Stop(stop_id, name, routes)


def parse_timetable(html: str) -> Timetable:
    stops = re.findall(r'<tr\s+data-id="(\d+)_(\d+)"', html)
    tables: dict[str, list[tuple[str, int]]] = {}
    parts = html.split('cp-table--time"')[1:]
    for part in parts:
        table = part.split("</table>")[0]
        th = re.search(r"<th[^>]*>(.*?)</th>", table, re.S)
        dtype = day_type(_strip(th.group(1))) if th else "school"
        times = []
        for conn, raw in re.findall(r'data-conn-id="(\d+)"\s+data-time="(\d+)"', table):
            n = int(raw)
            times.append((conn, (n // 100) * 60 + n % 100))
        tables[dtype] = times
    return Timetable(stops, tables)


def parse_line_ids(html: str) -> list[str]:
    """Every line id linked from the /cp page."""
    return sorted(set(re.findall(r'href="/cp/linka/(\d+)"', html)), key=int)


def parse_line_page(html: str, line_id: str) -> list[Pattern]:
    """The two directions of a line from its own page: a table per direction, stops in order."""
    name = re.search(r"line--name-([^\"\s]+)", html)
    kind = re.search(r"line--type-(\w+)", html)
    patterns: list[Pattern] = []
    for table in html.split("<table")[1:]:
        table = table.split("</table>")[0]
        links = re.findall(rf'href="/cp/linka/{line_id}/(\d+)/(\d+)/(\d)"', table)
        if not links:
            continue
        head = re.search(r"<th[^>]*>(.*?)</th>", table, re.S)
        patterns.append(
            Pattern(
                line_id,
                name.group(1) if name else line_id,
                kind.group(1) if kind else "A",
                links[0][2],
                _strip(head.group(1)) if head else "",
                tuple((stop, seq) for stop, seq, _direction in links),
            )
        )
    return patterns


def parse_line_colors(css: str) -> dict[str, dict[str, str]]:
    """Read per-line badge colours from DPMK's stylesheet (later rules override)."""
    colors: dict[str, dict[str, str]] = {}
    for selectors, body in re.findall(r"([^{}]+)\{([^}]*)\}", css):
        names = re.findall(r"(?<![\w-])\.line--name-([\w]+)", selectors)
        if not names or "h1" in selectors:
            continue
        for prop, value in re.findall(r"(?<![\w-])(color|background-color|background)\s*:\s*([^;!]+)", body):
            key = "fg" if prop == "color" else "bg"
            for name in names:
                colors.setdefault(name, {})[key] = value.strip()
    return colors


class DpmkApi:
    """Thin async client for dpmk.sk."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _get(self, path: str, **params) -> aiohttp.ClientResponse:
        resp = await self._session.get(
            BASE_URL + path, params=params or None, headers=HEADERS, timeout=TIMEOUT
        )
        resp.raise_for_status()
        return resp

    async def get_stop(self, stop_id: str) -> Stop:
        resp = await self._get(f"/cp/zastavka/{stop_id}")
        return parse_stop_page(await resp.text(), stop_id)

    async def get_timetable(self, route: Route, stop_id: str, seq: str | None = None) -> Timetable:
        resp = await self._get(
            f"/cp/linka/{route.line_id}/{stop_id}/{seq or route.seq}/{route.direction}"
        )
        return parse_timetable(await resp.text())

    async def get_line_ids(self) -> list[str]:
        resp = await self._get("/cp")
        return parse_line_ids(await resp.text())

    async def get_patterns(self, line_id: str) -> list[Pattern]:
        resp = await self._get(f"/cp/linka/{line_id}")
        return parse_line_page(await resp.text(), line_id)

    async def get_line_types(self) -> dict[str, str]:
        """{line: 'A' (bus) | 'E' (tram)} for every line, from the config of DPMK's map page."""
        resp = await self._get("/cp/mapa")
        m = re.search(r'id="vue-app-config">(.*?)</script>', await resp.text(), re.S)
        lines = json.loads(m.group(1)).get("lines", {}) if m else {}
        return {name: info.get("type", "A") for name, info in lines.items()}

    async def get_line_colors(self) -> dict[str, dict[str, str]]:
        resp = await self._get("/themes/dpmk/assets/dist/css/dpmk.styles.css")
        return parse_line_colors(await resp.text())

    async def get_vehicles(self) -> list[dict]:
        resp = await self._get("/api/cp/map")
        data = await resp.json(content_type=None)
        # the server sometimes answers with an empty body or `null`: no vehicles, not an error
        return data if isinstance(data, list) else []
