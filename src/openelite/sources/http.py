"""One HTTP client for every outside service, with a disk cache and the EDCD-style User-Agent.

Every request identifies the app as Frontier and the community ask (`EDCD-<app>-<version>`).
Cached responses live under the data folder so a restart does not refetch, and a failed fetch
falls back to a stale copy when one exists.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

import httpx

from openelite import __version__

USER_AGENT = f"EDCD-OpenEliteDangerous-{__version__}"


class Cache:
    def __init__(self, folder: Path):
        self.folder = folder
        self.folder.mkdir(parents=True, exist_ok=True)
        self._client = httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20.0, follow_redirects=True)

    def _path(self, key: str) -> Path:
        return self.folder / (hashlib.sha1(key.encode("utf-8")).hexdigest() + ".json")

    def get_text(self, url: str, ttl: float, params: dict[str, Any] | None = None) -> tuple[str, float]:
        """(body, fetched_at). Serves the cached copy while it is younger than ttl seconds."""
        key = url + ("?" + json.dumps(params, sort_keys=True) if params else "")
        p = self._path(key)
        now = time.time()
        if p.exists():
            try:
                rec = json.loads(p.read_text(encoding="utf-8"))
                if now - rec["at"] < ttl:
                    return rec["body"], rec["at"]
            except (OSError, ValueError, KeyError):
                rec = None
        else:
            rec = None
        try:
            r = self._client.get(url, params=params)
            r.raise_for_status()
            body = r.text
            p.write_text(json.dumps({"at": now, "url": key, "body": body}), encoding="utf-8")
            return body, now
        except (httpx.HTTPError, OSError):
            if rec:
                return rec["body"], rec["at"]
            raise

    def peek_text(self, url: str) -> tuple[str, float] | None:
        """The cached (body, fetched_at) for a GET, whatever its age, or None. Never touches the network."""
        p = self._path(url)
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
            return rec["body"], rec["at"]
        except (OSError, ValueError, KeyError):
            return None

    def get_json(self, url: str, ttl: float, params: dict[str, Any] | None = None) -> tuple[Any, float]:
        body, at = self.get_text(url, ttl, params)
        return json.loads(body), at

    def post_json(self, url: str, ttl: float, payload: dict[str, Any]) -> tuple[Any, float]:
        """POST a JSON body and cache the answer under the url plus the body, same rules as get_text."""
        key = "POST " + url + " " + json.dumps(payload, sort_keys=True)
        p = self._path(key)
        now = time.time()
        rec = None
        if p.exists():
            try:
                rec = json.loads(p.read_text(encoding="utf-8"))
                if now - rec["at"] < ttl:
                    return json.loads(rec["body"]), rec["at"]
            except (OSError, ValueError, KeyError):
                rec = None
        try:
            r = self._client.post(url, json=payload)
            r.raise_for_status()
            body = r.text
            p.write_text(json.dumps({"at": now, "url": key, "body": body}), encoding="utf-8")
            return json.loads(body), now
        except (httpx.HTTPError, OSError):
            if rec:
                return json.loads(rec["body"]), rec["at"]
            raise

    def live(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        """An uncached request on the shared client, for jobs whose answer changes between calls."""
        return self._client.request(method, url, **kwargs)
