"""Frontier's public server status: https://ed-server-status.orerve.net/ answers
{"status": "Good", "message": "", "code": 1, "product": "..."} (checked 2026-12-18)."""

from __future__ import annotations

from typing import Any

from openelite.sources.http import Cache

URL = "https://ed-server-status.orerve.net/"


def server_status(cache: Cache) -> dict[str, Any]:
    data, at = cache.get_json(URL, ttl=4 * 60)
    if not isinstance(data, dict):
        raise ValueError("server status answer is not an object")
    return {"status": str(data.get("status") or ""), "message": str(data.get("message") or ""), "code": data.get("code"), "at": at}
