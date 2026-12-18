"""The populated bubble offline: a compact copy of EDSM's nightly populated-systems dump, so the map and the
distance lookups still work when EDSM cannot be reached.

The dump (https://www.edsm.net/dump/systemsPopulated.json.gz, about half a gigabyte) is one system per line.
`build` keeps what the map shows for each system and writes a gzipped file of about 3 MB (some 160,000 systems, colonies included). A weekly
workflow (.github/workflows/bubble.yml) publishes it on the `bubble-data` prerelease; the installer bundles a
copy and the app refreshes its own copy in the data folder when that one is more than a week old.
"""

from __future__ import annotations

import gzip
import json
import math
import threading
import time
from array import array
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import IO, Any

from openelite.config import atomic_write_bytes

DUMP_URL = "https://www.edsm.net/dump/systemsPopulated.json.gz"
RELEASE_URL = "https://github.com/AES256Afro/OpenEliteDangerous/releases/download/bubble-data/bubble.json.gz"
FILE = "bubble.json.gz"
PACKAGED = Path(__file__).resolve().parent / "data" / FILE
MAX_AGE_S = 7 * 24 * 3600
# String columns are stored as indexes into a table of their distinct values.
TABLES = ("star", "allegiance", "government", "economy", "security", "state", "faction")
NUMBERS = {"x": "d", "y": "d", "z": "d", "scoopable": "B", "population": "q"}
COLUMNS = ("name", *NUMBERS, *TABLES)


def _lines(src: IO[bytes]) -> Iterator[dict[str, Any]]:
    for raw in src:
        line = raw.strip().rstrip(b",")
        if not line.startswith(b"{"):
            continue
        try:
            yield json.loads(line)
        except ValueError:
            continue


def compact(systems: Iterable[dict[str, Any]], source_date: str = "") -> dict[str, Any]:
    """EDSM system records to the file's shape: one list per column, strings as indexes into tables."""
    tables: dict[str, list[str]] = {t: [""] for t in TABLES}
    index: dict[str, dict[str, int]] = {t: {"": 0} for t in TABLES}

    def code(table: str, value: Any) -> int:
        v = str(value or "")
        if v not in index[table]:
            index[table][v] = len(tables[table])
            tables[table].append(v)
        return index[table][v]

    rows = []
    for s in systems:
        c = s.get("coords") or {}
        if not s.get("name") or not c:
            continue
        main = next((b for b in s.get("bodies") or [] if b.get("isMainStar")), {})
        rows.append((
            s["name"], round(float(c["x"]), 5), round(float(c["y"]), 5), round(float(c["z"]), 5),
            1 if main.get("isScoopable") else 0, int(s.get("population") or 0),
            code("star", main.get("subType")), code("allegiance", s.get("allegiance")), code("government", s.get("government")),
            code("economy", s.get("economy")), code("security", s.get("security")), code("state", s.get("state")),
            code("faction", (s.get("controllingFaction") or {}).get("name")),
        ))
    rows.sort(key=lambda r: r[0].lower())
    out: dict[str, Any] = {
        "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "version": 2, "source": DUMP_URL, "source_date": source_date,
        "count": len(rows), "tables": tables,
    }
    for i, col in enumerate(COLUMNS):
        out[col] = [r[i] for r in rows]
    return out


def build(dump: Path, out: Path, source_date: str = "") -> int:
    """Read a downloaded dump (gzipped or not) and write the compact file. Returns the number of systems."""
    opener = gzip.open if dump.read_bytes()[:2] == b"\x1f\x8b" else open
    with opener(dump, "rb") as f:
        data = compact(_lines(f), source_date)
    atomic_write_bytes(out, gzip.compress(json.dumps(data, separators=(",", ":")).encode("utf-8"), 9))
    return data["count"]


class Bubble:
    """The newest readable copy among `paths` (the data folder's, then the packaged one), loaded on first use and
    held as columns: about 160,000 systems in some 40 MB, read in about a second."""

    def __init__(self, paths: list[Path]):
        self.paths = paths
        self._cols: dict[str, Any] | None = None
        self._meta: dict[str, Any] = {}
        self._loaded_from: Path | None = None
        self._mtime = 0.0
        self._by_name: dict[str, int] = {}
        self._lock = threading.Lock()

    def _pick(self) -> Path | None:
        best: tuple[str, Path] | None = None
        for p in self.paths:
            try:
                with gzip.open(p, "rb") as f:
                    head = f.read(200).decode("utf-8", "replace")
            except OSError:
                continue
            built = head.split('"built":"', 1)[1][:20] if '"built":"' in head else ""
            if best is None or built > best[0]:
                best = (built, p)
        return best[1] if best else None

    def _load(self) -> dict[str, Any] | None:
        with self._lock:
            p = self._pick()
            if p is None:
                return None
            mtime = p.stat().st_mtime
            if self._cols is not None and p == self._loaded_from and mtime == self._mtime:
                return self._cols
            try:
                data = json.loads(gzip.decompress(p.read_bytes()))
                cols: dict[str, Any] = {"name": data["name"], "tables": data["tables"]}
                for col, kind in NUMBERS.items():
                    cols[col] = array(kind, data[col])
                for col in TABLES:
                    cols[col] = array("I", data[col])
            except (OSError, ValueError, KeyError, TypeError):
                return self._cols
            self._cols, self._loaded_from, self._mtime = cols, p, mtime
            self._meta = {k: data.get(k, "") for k in ("built", "source", "source_date")}
            self._by_name = {n.lower(): i for i, n in enumerate(cols["name"])}
            return cols

    def info(self) -> dict[str, Any] | None:
        cols = self._load()
        if not cols:
            return None
        return {"systems": len(cols["name"]), **self._meta, "path": str(self._loaded_from), "packaged": self._loaded_from == PACKAGED}

    def _record(self, cols: dict[str, Any], i: int, center: list[float] | None) -> dict[str, Any]:
        t = cols["tables"]

        def text(col: str) -> str:
            return t[col][cols[col][i]]

        pos = [cols["x"][i], cols["y"][i], cols["z"][i]]
        rec = {
            "name": cols["name"][i], "coords": {"x": pos[0], "y": pos[1], "z": pos[2]},
            "information": {
                "allegiance": text("allegiance"), "government": text("government"), "economy": text("economy"),
                "security": text("security"), "population": cols["population"][i], "faction": text("faction"), "factionState": text("state"),
            },
            "primaryStar": {"type": text("star"), "isScoopable": bool(cols["scoopable"][i])},
            "offline": True,
        }
        if center is not None:
            rec["distance"] = round(math.dist(pos, center), 2)
        return rec

    def coords(self, names: Iterable[str]) -> dict[str, list[float]]:
        cols = self._load()
        if not cols:
            return {}
        out = {}
        for n in names:
            i = self._by_name.get((n or "").lower())
            if i is not None:
                out[n.lower()] = [cols["x"][i], cols["y"][i], cols["z"][i]]
        return out

    def sphere_at(self, center: list[float], radius: float) -> list[dict[str, Any]]:
        cols = self._load()
        if not cols:
            return []
        cx, cy, cz = center
        r2 = radius * radius
        xs, ys, zs = cols["x"], cols["y"], cols["z"]
        hits = []
        for i in range(len(xs)):
            dx = xs[i] - cx
            if dx > radius or dx < -radius:
                continue
            dy, dz = ys[i] - cy, zs[i] - cz
            if dx * dx + dy * dy + dz * dz <= r2:
                hits.append(i)
        out = [self._record(cols, i, center) for i in hits]
        out.sort(key=lambda s: s["distance"])
        return out

    def sphere(self, name: str, radius: float) -> list[dict[str, Any]]:
        c = self.coords([name]).get((name or "").lower())
        return self.sphere_at(c, radius) if c else []

    def stale(self, path: Path) -> bool:
        try:
            return time.time() - path.stat().st_mtime > MAX_AGE_S
        except OSError:
            return True
