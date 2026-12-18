"""EDAstro's Galactic Exploration Catalog (GEC): community points of interest with a summary, a rating
and a category (https://edastro.com/api-details.html).

The `nearest` endpoint returns a single entry, so the whole list (`/gec/json/all`, about 660 entries
and 2.3 MB in December 2026) is fetched at most once a day and distances are worked out here. That
keeps the app far inside EDAstro's limit of 100 requests per 15 minutes. GEC content is
CC BY-NC-SA 3.0; the app shows it with attribution and does not ship a copy.
"""

from __future__ import annotations

import json
from typing import Any

from openelite.sources.http import Cache

ALL = "https://edastro.com/gec/json/all"
TTL = 24 * 60 * 60
ATTRIBUTION = "Galactic Exploration Catalog, EDAstro (CC BY-NC-SA 3.0)"

_parsed: dict[float, list[dict[str, Any]]] = {}


def catalog(cache: Cache) -> tuple[list[dict[str, Any]], float]:
    body, at = cache.get_text(ALL, TTL)
    return _parse(body, at), at


def peek(cache: Cache) -> list[dict[str, Any]] | None:
    """The copy already on disk, whatever its age, without touching the network."""
    rec = cache.peek_text(ALL)
    return _parse(*rec) if rec else None


def _parse(body: str, at: float) -> list[dict[str, Any]]:
    # The parsed list is kept per download, so a page refresh does not parse 2 MB again.
    if at not in _parsed:
        _parsed.clear()
        data = json.loads(body)
        _parsed[at] = data if isinstance(data, list) else []
    return _parsed[at]
