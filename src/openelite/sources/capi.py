"""Frontier's Companion API: sign in once with PKCE, keep the token fresh, pull the account.

The redirect lands on an https page (GitHub Pages) because Frontier accepts only https redirect
URIs; that page hands the one-time code to this server on 127.0.0.1. The app never sees the
Frontier password. Tokens live in secrets.json. Rules followed: EDCD User-Agent, scope "auth capi",
the customer_id of the token must match the journal's FID, at most one query set a minute.
Sources: docs/research/frontier-rules-and-capi.md section 3.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse

import httpx

from openelite import __version__
from openelite.config import Store, atomic_write_text

AUTH = "https://auth.frontierstore.net"
LIVE = "https://companion.orerve.net"
LEGACY = "https://legacy-companion.orerve.net"
USER_AGENT = f"EDCD-OpenEliteDangerous-{__version__}"
SCOPE = "auth capi"
AUDIENCE = "frontier,steam,epic"
MIN_GAP = 60.0
REFRESH_MARGIN = 300.0


class CapiError(Exception):
    """A sentence the page can show."""


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def pkce_pair() -> tuple[str, str]:
    """verifier, challenge (S256 over the verifier's bytes, as Frontier's page insists)."""
    verifier = _b64(os.urandom(32))
    challenge = _b64(hashlib.sha256(verifier.encode("ascii")).digest())
    return verifier, challenge


def parse_callback(text: str) -> tuple[str, str]:
    """code and state from a pasted callback link (either the relay page's or this server's)."""
    s = (text or "").strip()
    if not s:
        raise CapiError("Paste the whole link the browser ended on.")
    q = parse_qs(urlparse(s).query) if "?" in s else parse_qs(s)
    code = (q.get("code") or [""])[0]
    state = (q.get("state") or [""])[0]
    if not code or not state:
        raise CapiError("That link carries no code and state. It should look like ...auth/?code=...&state=...")
    return code, state


def carrier_name(v: Any) -> str:
    """The companion API sends a carrier's vanity name hex-encoded."""
    s = str(v or "")
    try:
        return bytes.fromhex(s).decode("utf-8").strip() if s and len(s) % 2 == 0 else s
    except ValueError:
        return s


def _summary(profile: dict[str, Any]) -> dict[str, Any]:
    c = profile.get("commander") or {}
    ship = profile.get("ship") or {}
    ships = profile.get("ships") or {}
    if isinstance(ships, dict):
        ships = list(ships.values())
    return {
        "commander": c.get("name", ""),
        "credits": int(c.get("credits") or 0),
        "debt": int(c.get("debt") or 0),
        "docked": bool(c.get("docked")),
        "system": (profile.get("lastSystem") or {}).get("name", ""),
        "starport": (profile.get("lastStarport") or {}).get("name", ""),
        "ship_type": str(ship.get("name") or ""),
        "ship_name": str(ship.get("shipName") or ""),
        "ship_id": ship.get("id"),
        "ships": len(ships),
        "ranks": {k: v for k, v in (c.get("rank") or {}).items()} if isinstance(c.get("rank"), dict) else {},
    }


class Capi:
    def __init__(self, store: Store, transport: httpx.BaseTransport | None = None):
        self.store = store
        self._client = httpx.Client(timeout=httpx.Timeout(20.0), headers={"User-Agent": USER_AGENT}, transport=transport)
        self._pending: dict[str, float] = {}  # state -> started at
        self._verifiers: dict[str, str] = {}  # state -> verifier
        self.last_pull_at = 0.0
        self.last_error = ""
        self.last_result: dict[str, Any] = {}
        self.folder: Path = store.home / "capi"

    # ------------------------------------------------------------------ settings
    @property
    def client_id(self) -> str:
        return self.store.settings.capi.client_id.strip()

    @property
    def redirect_uri(self) -> str:
        return self.store.settings.capi.redirect_uri.strip()

    @property
    def connected(self) -> bool:
        return bool(self.store.secrets.capi_refresh_token)

    # ------------------------------------------------------------------ login
    def login_url(self) -> str:
        if not self.client_id:
            raise CapiError("Paste your Client ID from user.frontierstore.net/developer first and save.")
        if not self.redirect_uri.startswith("https://"):
            raise CapiError("The redirect endpoint must be an https address; Frontier refuses anything else.")
        verifier, challenge = pkce_pair()
        state = _b64(os.urandom(32))
        # Keep only the last few login attempts.
        for old in sorted(self._pending, key=self._pending.get)[:-4]:
            self._pending.pop(old, None)
            self._verifiers.pop(old, None)
        self._pending[state] = time.time()
        self._verifiers[state] = verifier
        params = {
            "response_type": "code",
            "audience": AUDIENCE,
            "scope": SCOPE,
            "client_id": self.client_id,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "state": state,
            "redirect_uri": self.redirect_uri,
        }
        return f"{AUTH}/auth?{urlencode(params)}"

    @property
    def login_pending(self) -> bool:
        return any(time.time() - t < 900 for t in self._pending.values())

    def finish_login(self, code: str, state: str, fid: str = "") -> dict[str, Any]:
        verifier = self._verifiers.pop(state, None)
        self._pending.pop(state, None)
        if not verifier:
            raise CapiError("This login did not start from this app (or the app restarted in between). Press Connect again.")
        r = self._client.post(
            f"{AUTH}/token",
            data={"grant_type": "authorization_code", "code": code, "code_verifier": verifier, "client_id": self.client_id, "redirect_uri": self.redirect_uri},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        if r.status_code != 200:
            raise CapiError(f"Frontier refused the code ({r.status_code}): {_text(r)}. The redirect endpoint in your client must match exactly: {self.redirect_uri}")
        tokens = r.json()
        customer = self._customer_id(tokens.get("access_token", ""))
        if fid and customer and f"F{customer}" != fid:
            raise CapiError(f"That Frontier account (customer F{customer}) is not the one in this journal ({fid}). Sign in with the account that plays this commander.")
        self._store_tokens(tokens, customer)
        self.last_error = ""
        return {"ok": True, "customer_id": customer}

    def _customer_id(self, access_token: str) -> str:
        try:
            r = self._client.get(f"{AUTH}/decode", headers={"Authorization": f"Bearer {access_token}"})
            if r.status_code == 200:
                data = r.json()
                usr = data.get("usr") if isinstance(data, dict) else None
                cid = (usr or {}).get("customer_id") if isinstance(usr, dict) else data.get("customer_id")
                return str(cid or "")
        except (httpx.HTTPError, ValueError):
            pass
        return ""

    def _store_tokens(self, tokens: dict[str, Any], customer: str | None = None) -> None:
        s = self.store.secrets
        s.capi_access_token = str(tokens.get("access_token") or "")
        s.capi_refresh_token = str(tokens.get("refresh_token") or s.capi_refresh_token)
        s.capi_token_expires = time.time() + float(tokens.get("expires_in") or 14400)
        if customer is not None:
            s.capi_customer_id = customer
        self.store.save()

    def disconnect(self) -> None:
        s = self.store.secrets
        s.capi_access_token = ""
        s.capi_refresh_token = ""
        s.capi_token_expires = 0.0
        s.capi_customer_id = ""
        self.store.save()
        self.last_result = {}
        self.last_error = ""

    # ------------------------------------------------------------------ tokens
    def ensure_token(self) -> str:
        s = self.store.secrets
        if not s.capi_refresh_token:
            raise CapiError("Not connected to Frontier yet. Press Connect in Settings.")
        if s.capi_access_token and s.capi_token_expires - time.time() > REFRESH_MARGIN:
            return s.capi_access_token
        r = self._client.post(
            f"{AUTH}/token",
            data={"grant_type": "refresh_token", "client_id": self.client_id, "refresh_token": s.capi_refresh_token},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        if r.status_code == 401:
            self.disconnect()
            raise CapiError("Frontier no longer accepts the saved login. It expires 25 days after you signed in, or you revoked the app. Press Connect again.")
        if r.status_code != 200:
            raise CapiError(f"Frontier's login server answered {r.status_code}: {_text(r)}. Try again in a minute.")
        self._store_tokens(r.json())
        return self.store.secrets.capi_access_token

    # ------------------------------------------------------------------ queries
    def _request(self, path: str, legacy: bool = False) -> httpx.Response:
        token = self.ensure_token()
        host = LEGACY if legacy else LIVE
        r = self._client.get(f"{host}{path}", headers={"Authorization": f"Bearer {token}"})
        if r.status_code == 401:
            self.store.secrets.capi_access_token = ""
            token = self.ensure_token()
            r = self._client.get(f"{host}{path}", headers={"Authorization": f"Bearer {token}"})
        return r

    def journal(self, day: str) -> tuple[int, str]:
        """Frontier's copy of one day's journal (`/journal/YYYY/MM/DD`): (status, text). 204 means no play
        that day; 206 means the day is not complete yet."""
        r = self._request(f"/journal/{day.replace('-', '/')}")
        if r.status_code in (200, 204, 206):
            return r.status_code, r.text if r.status_code != 204 else ""
        if r.status_code == 418:
            raise CapiError("Frontier's API is down for maintenance (418). Try later.")
        if r.status_code == 429:
            raise CapiError("Frontier asks us to slow down (429). Wait a minute.")
        raise CapiError(f"Frontier's API answered {r.status_code} for the journal of {day}.")

    def get(self, path: str, legacy: bool = False) -> Any:
        r = self._request(path, legacy)
        if r.status_code == 204:
            return None
        if r.status_code == 418:
            raise CapiError("Frontier's API is down for maintenance (418). Try later.")
        if r.status_code == 429:
            raise CapiError("Frontier asks us to slow down (429). Wait a minute.")
        if r.status_code >= 500:
            raise CapiError(f"Frontier's API answered {r.status_code}. Try again in a minute.")
        if r.status_code not in (200, 206):
            raise CapiError(f"Frontier's API answered {r.status_code} for {path}: {_text(r)}")
        try:
            return r.json()
        except ValueError as e:
            raise CapiError(f"Frontier's API returned something that is not JSON for {path}.") from e

    def pull(self, fid: str = "", docked_station: str = "", legacy: bool = False, has_carrier: bool = False, force: bool = False) -> dict[str, Any]:
        gap = time.time() - self.last_pull_at
        if not force and gap < MIN_GAP:
            raise CapiError(f"Frontier asks for at most one query set a minute. The last pull was {int(gap)} s ago.")
        self.last_pull_at = time.time()
        try:
            profile = self.get("/profile", legacy)
            if not isinstance(profile, dict):
                raise CapiError("Frontier returned an empty profile.")
            self.folder.mkdir(parents=True, exist_ok=True)
            atomic_write_text(self.folder / "profile.json", json.dumps(profile, indent=1))
            out = _summary(profile)
            customer = self.store.secrets.capi_customer_id
            out["fid_match"] = (f"F{customer}" == fid) if (customer and fid) else None
            out["market_items"] = out["shipyard_ships"] = 0
            out["station_match"] = None
            if out["docked"] and out["starport"]:
                out["station_match"] = (not docked_station) or (docked_station == out["starport"])
                if out["station_match"]:
                    market = self.get("/market", legacy)
                    if isinstance(market, dict):
                        atomic_write_text(self.folder / "market.json", json.dumps(market, indent=1))
                        out["market_items"] = len(market.get("commodities") or [])
                    yard = self.get("/shipyard", legacy)
                    if isinstance(yard, dict):
                        atomic_write_text(self.folder / "shipyard.json", json.dumps(yard, indent=1))
                        ships = yard.get("ships") or {}
                        listed = ships.get("shipyard_list") or {} if isinstance(ships, dict) else {}
                        out["shipyard_ships"] = len(listed) + len(ships.get("unavailable_list") or []) if isinstance(ships, dict) else 0
                        out["outfitting_modules"] = len(yard.get("modules") or {})
            if has_carrier:
                carrier = self.get("/fleetcarrier", legacy)
                if isinstance(carrier, dict):
                    atomic_write_text(self.folder / "fleetcarrier.json", json.dumps(carrier, indent=1))
                    out["carrier"] = carrier_name((carrier.get("name") or {}).get("vanityName", "")) if isinstance(carrier.get("name"), dict) else ""
            out["pulled_at"] = self.last_pull_at
            self.last_result = out
            self.last_error = ""
            return out
        except CapiError as e:
            self.last_error = str(e)
            raise
        except httpx.HTTPError as e:
            self.last_error = f"Could not reach Frontier: {e}"
            raise CapiError(self.last_error) from e

    # ------------------------------------------------------------------ status
    def status(self, fid: str = "") -> dict[str, Any]:
        s = self.store.secrets
        customer = s.capi_customer_id
        return {
            "enabled": self.store.settings.capi.enabled,
            "client_id_set": bool(self.client_id),
            "redirect_uri": self.redirect_uri,
            "connected": self.connected,
            "customer_id": f"F{customer}" if customer else "",
            "fid": fid,
            "fid_match": (f"F{customer}" == fid) if (customer and fid) else None,
            "token_expires_in": max(0, int(s.capi_token_expires - time.time())) if s.capi_access_token else 0,
            "login_pending": self.login_pending,
            "last_pull_at": self.last_pull_at,
            "last_error": self.last_error,
            "last_result": self.last_result,
            "next_pull_in": max(0, int(MIN_GAP - (time.time() - self.last_pull_at))) if self.last_pull_at else 0,
            "folder": str(self.folder),
        }


def _text(r: httpx.Response) -> str:
    try:
        data = r.json()
        if isinstance(data, dict):
            return str(data.get("error_description") or data.get("message") or data.get("error") or r.text[:200])
    except ValueError:
        pass
    return r.text[:200]
