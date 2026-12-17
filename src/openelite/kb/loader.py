"""Loads the YAML knowledge base in kb/ (repo root when running from source, the packaged
copy otherwise). Files are read once and cached; `reload()` drops the cache."""

from __future__ import annotations

import sys
from functools import cache, lru_cache
from pathlib import Path
from typing import Any

import yaml


def kb_dir() -> Path:
    here = Path(__file__).resolve()
    candidates = [here.parent / "kb_data", here.parents[3] / "kb"]
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        candidates.insert(0, base / "openelite" / "kb_data")
    for c in candidates:
        if c.is_dir():
            return c
    raise FileNotFoundError("knowledge base folder not found")


@cache
def load(name: str) -> dict[str, Any]:
    path = kb_dir() / f"{name}.yaml"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: top level must be a mapping")
    return data


def reload() -> None:
    load.cache_clear()


class MaterialInfo:
    __slots__ = ("symbol", "name", "type", "category", "grade", "tradeable", "unverified")

    def __init__(self, row: dict[str, Any]):
        self.symbol = str(row.get("symbol", "")).strip().lower().rstrip("?").strip()
        self.name = str(row.get("name", self.symbol))
        self.type = str(row.get("type", ""))
        self.category = str(row.get("category", ""))
        self.grade = int(row.get("grade") or 0)
        self.tradeable = bool(row.get("tradeable", True))
        self.unverified = bool(row.get("unverified", False))

    @property
    def cap(self) -> int:
        caps = load("materials").get("caps", {})
        return int((caps.get(self.type) or {}).get(self.grade, 0))


@lru_cache(maxsize=1)
def materials_by_symbol() -> dict[str, MaterialInfo]:
    out: dict[str, MaterialInfo] = {}
    for row in load("materials").get("materials", []):
        info = MaterialInfo(row)
        if info.symbol:
            out[info.symbol] = info
    return out


def material(symbol: str) -> MaterialInfo | None:
    return materials_by_symbol().get((symbol or "").lower())


@lru_cache(maxsize=1)
def outfitting_names() -> dict[str, str]:
    """Module symbol (lower case) -> display name, from the vendored EDCD FDevIDs outfitting.csv."""
    import csv

    path = kb_dir() / "vendor" / "fdevids" / "outfitting.csv"
    out: dict[str, str] = {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            sym = (row.get("symbol") or "").lower()
            name = row.get("name") or ""
            cls, rating, mount = row.get("class") or "", row.get("rating") or "", row.get("mount") or ""
            label = name
            if cls or rating:
                label = f"{name} {cls}{rating}".strip()
            if mount:
                label = f"{label} ({mount.lower()})"
            # Odyssey "mercgear" rows reuse some ship symbols (an Enduring Feedback Rail Gun) and must not rename them.
            if sym and not (sym in out and (row.get("category") or "") == "mercgear"):
                out[sym] = label
    return out
