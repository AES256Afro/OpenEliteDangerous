"""Settings and the on-disk layout.

Everything the app writes lives under one data folder: OPENELITE_HOME if set, else the
OS app-data folder (Windows: %LOCALAPPDATA%\\OpenEliteDangerous). Secrets (API keys,
OAuth tokens) are kept in their own file so exports and LLM briefs never include them.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

import platformdirs
from pydantic import BaseModel, Field

APP_NAME = "OpenEliteDangerous"


def data_home() -> Path:
    env = os.environ.get("OPENELITE_HOME")
    home = Path(env) if env else Path(platformdirs.user_data_dir(APP_NAME, appauthor=False))
    home.mkdir(parents=True, exist_ok=True)
    return home


def atomic_write_text(path: Path, text: str) -> None:
    """Write through a temp file in the same folder so a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


class InaraSettings(BaseModel):
    enabled: bool = False
    commander_name: str = ""


class EdsmSettings(BaseModel):
    enabled: bool = False
    commander_name: str = ""


class CapiSettings(BaseModel):
    enabled: bool = False
    client_id: str = ""
    # Frontier accepts only https redirect URIs, so a static page bounces the code back to 127.0.0.1.
    redirect_uri: str = "https://aes256afro.github.io/OpenEliteDangerous/auth/"
    redirect_port: int = 51835


class EddnSettings(BaseModel):
    enabled: bool = True


class AiSettings(BaseModel):
    """Optional assistant. Everything else works without it."""

    provider: str = "none"  # none | anthropic | openai | gemini | local (an OpenAI-compatible server: Ollama, LM Studio)
    base_url: str = "http://127.0.0.1:1234/v1"
    model: str = ""
    # advisor.assistant.SECTIONS keys sent with each question; the Ask page switches them.
    sections: list[str] = Field(default_factory=lambda: ["ship", "location", "missions", "progress", "fleet", "materials", "tonight"])


class AlertSettings(BaseModel):
    """Live warnings from the journal and Status.json."""

    enabled: bool = True
    min_severity: str = "info"  # info | warn | danger: the least severe alert shown as a toast
    voice: bool = False
    voice_min_severity: str = "warn"  # spoken alerts start at this severity
    voice_rate: int = 0  # -5 slow .. 5 fast
    hazard_lookup: bool = True  # ask Spansh and EDSM about the dangers of each system you jump to or plot to
    bgs_tick: bool = True  # an info alert when the daily BGS tick lands while the game runs
    off: list[str] = Field(default_factory=list)  # rules turned off one by one (advisor.alerts.RULES keys)
    quiet: list[str] = Field(default_factory=list)  # rules shown but never spoken
    quiet_on_foot: bool = False  # on foot, speak only danger alerts and the suit warnings
    quiet_mining: bool = False  # while mining, speak only danger alerts, full material stores and wishlist targets
    lines: dict[str, str] = Field(default_factory=dict)  # rule key -> own spoken line; {line} is the app's words, {title} the alert title


class Settings(BaseModel):
    journal_dir: str = ""  # empty = auto-detect
    look: str = "cockpit"  # cockpit | chart | paper
    comfort_mode: bool = True  # prefer comfort loadouts (supercruise assist, docking computer)
    text_size: int = 100
    inara: InaraSettings = Field(default_factory=InaraSettings)
    edsm: EdsmSettings = Field(default_factory=EdsmSettings)
    capi: CapiSettings = Field(default_factory=CapiSettings)
    eddn: EddnSettings = Field(default_factory=EddnSettings)
    ai: AiSettings = Field(default_factory=AiSettings)
    alerts: AlertSettings = Field(default_factory=AlertSettings)
    update_check: bool = True  # read GitHub's latest release twice a day; nothing is downloaded
    offline_bubble: bool = True  # keep a weekly copy of the populated bubble for the map without a connection
    first_run_done: bool = False


class Secrets(BaseModel):
    inara_api_key: str = ""
    edsm_api_key: str = ""
    capi_refresh_token: str = ""
    capi_access_token: str = ""
    capi_token_expires: float = 0.0
    capi_customer_id: str = ""
    ai_api_key: str = ""


class Store:
    """Loads and saves settings.json and secrets.json under the data folder."""

    def __init__(self, home: Path | None = None):
        self.home = home or data_home()
        self.settings_path = self.home / "settings.json"
        self.secrets_path = self.home / "secrets.json"
        self.settings = self._load(self.settings_path, Settings)
        self.secrets = self._load(self.secrets_path, Secrets)

    @staticmethod
    def _load(path: Path, model: type[BaseModel]) -> Any:
        if not path.exists():
            return model()
        try:
            return model.model_validate_json(path.read_text(encoding="utf-8"))
        except Exception:
            # A damaged file is kept aside, never silently overwritten.
            bad = path.with_suffix(f".bad-{int(path.stat().st_mtime)}.json")
            try:
                path.replace(bad)
            except OSError:
                pass
            return model()

    def save(self) -> None:
        atomic_write_text(self.settings_path, self.settings.model_dump_json(indent=2))
        atomic_write_text(self.secrets_path, self.secrets.model_dump_json(indent=2))
        try:
            # Secrets are only for this user. Best effort on Windows (ACLs differ).
            os.chmod(self.secrets_path, 0o600)
        except OSError:
            pass

    # Folders the rest of the app uses
    @property
    def cache_dir(self) -> Path:
        p = self.home / "cache"
        p.mkdir(exist_ok=True)
        return p

    @property
    def db_path(self) -> Path:
        return self.home / "openelite.sqlite"

    @property
    def galaxy_db_path(self) -> Path:
        return self.home / "galaxy.sqlite"

    @property
    def logs_dir(self) -> Path:
        p = self.home / "logs"
        p.mkdir(exist_ok=True)
        return p

    @property
    def builds_path(self) -> Path:
        return self.home / "builds.json"

    @property
    def prefs_path(self) -> Path:
        return self.home / "prefs.json"

    def read_json(self, path: Path, default: Any) -> Any:
        if not path.exists():
            return default
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default

    def write_json(self, path: Path, value: Any) -> None:
        atomic_write_text(path, json.dumps(value, indent=2, ensure_ascii=False))
