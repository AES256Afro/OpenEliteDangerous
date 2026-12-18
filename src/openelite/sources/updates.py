"""Is there a newer release? GitHub's latest release of this repository, read at most twice a day.

Only the release list is read; nothing is downloaded or installed. The `bubble-data` release that carries the
offline map data is a prerelease, so GitHub never reports it as the latest.
"""

from __future__ import annotations

import re
from typing import Any

from openelite import __version__
from openelite.sources.http import Cache

API = "https://api.github.com/repos/AES256Afro/OpenEliteDangerous/releases/latest"
RELEASES = "https://github.com/AES256Afro/OpenEliteDangerous/releases"


def parse(version: str) -> tuple[int, ...] | None:
    m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)$", (version or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None


def latest(cache: Cache, current: str = __version__) -> dict[str, Any]:
    data, at = cache.get_json(API, 12 * 3600)
    tag = str((data or {}).get("tag_name") or "")
    new, have = parse(tag), parse(current)
    return {
        "current": current, "latest": tag.lstrip("v"), "url": (data or {}).get("html_url") or RELEASES,
        "published": (data or {}).get("published_at") or "", "newer": bool(new and have and new > have), "checked_at": at,
    }
