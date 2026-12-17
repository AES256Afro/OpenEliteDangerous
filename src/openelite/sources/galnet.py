"""Galnet news from Frontier's RSS feed, and the community goal list from Frontier's site."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any

from openelite.sources.http import Cache

FEED = "https://www.elitedangerous.com/news/galnet/feed.xml"
CG_LIST = "https://api.orerve.net/2.0/website/initiatives/list"


def galnet(cache: Cache, mention: str = "", limit: int = 40) -> dict[str, Any]:
    body, at = cache.get_text(FEED, ttl=30 * 60)
    root = ET.fromstring(body)
    items = []
    pat = re.compile(r"\b" + re.escape(mention) + r"\b", re.I) if mention else None
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        desc = (it.findtext("description") or "").strip()
        link = (it.findtext("link") or "").strip()
        date = (it.findtext("pubDate") or "").strip()
        text = f"{title}\n{desc}"
        items.append({
            "title": title,
            "link": link,
            "date": _game_date(date),
            "paragraphs": [p.strip() for p in desc.split("\n") if p.strip()],
            "mentions": bool(pat and pat.search(text)),
        })
        if len(items) >= limit:
            break
    return {"items": items, "fetched_at": at}


def _game_date(rfc: str) -> str:
    # "Sat, 17 Dec 3312 00:00:00 GMT" -> "17 Dec 3312"
    m = re.match(r"\w+,\s+(\d+ \w+ \d+)", rfc)
    return m.group(1) if m else rfc


def community_goals(cache: Cache) -> dict[str, Any]:
    data, at = cache.get_json(CG_LIST, ttl=60 * 60, params={"lang": "en"})
    return {"goals": data.get("activeInitiatives", []) if isinstance(data, dict) else [], "fetched_at": at}
