"""Where the Player Journal lives.

Windows: <Saved Games>\\Frontier Developments\\Elite Dangerous. Saved Games can be moved,
so it is asked from the shell (FOLDERID_SavedGames) rather than assumed under the profile.
Linux (Steam Proton): inside the game's compatdata prefix.
macOS: the game no longer runs there natively, so the folder is whatever the user points at
(a synced copy of the Windows folder, for example).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

JOURNAL_SUBPATH = Path("Frontier Developments") / "Elite Dangerous"
STEAM_APP_ID = "359320"


def _windows_saved_games() -> Path | None:
    try:
        import ctypes
        from ctypes import wintypes

        class GUID(ctypes.Structure):
            _fields_ = [
                ("Data1", wintypes.DWORD),
                ("Data2", wintypes.WORD),
                ("Data3", wintypes.WORD),
                ("Data4", wintypes.BYTE * 8),
            ]

        # FOLDERID_SavedGames {4C5C32FF-BB9D-43B0-B5B4-2D72E54EAAA4}
        guid = GUID(
            0x4C5C32FF,
            0xBB9D,
            0x43B0,
            (wintypes.BYTE * 8)(0xB5, 0xB4, 0x2D, 0x72, 0xE5, 0x4E, 0xAA, 0xA4),
        )
        path_ptr = ctypes.c_wchar_p()
        shell32 = ctypes.windll.shell32
        if shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(path_ptr)) == 0:
            result = Path(path_ptr.value)
            ctypes.windll.ole32.CoTaskMemFree(path_ptr)
            return result
    except Exception:
        pass
    profile = os.environ.get("USERPROFILE")
    return Path(profile) / "Saved Games" if profile else None


def candidate_dirs() -> list[Path]:
    out: list[Path] = []
    if sys.platform == "win32":
        saved = _windows_saved_games()
        if saved:
            out.append(saved / JOURNAL_SUBPATH)
    elif sys.platform == "darwin":
        home = Path.home()
        out.append(home / "Saved Games" / JOURNAL_SUBPATH)
        out.append(home / "Library" / "Application Support" / JOURNAL_SUBPATH)
    else:
        home = Path.home()
        for steam in (home / ".steam" / "steam", home / ".local" / "share" / "Steam",
                      home / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam"):
            out.append(steam / "steamapps" / "compatdata" / STEAM_APP_ID / "pfx" / "drive_c"
                       / "users" / "steamuser" / "Saved Games" / JOURNAL_SUBPATH)
    return out


def find_journal_dir(override: str | None = None) -> Path | None:
    """The configured folder if it exists, else the first default that holds journals."""
    if override:
        p = Path(override).expanduser()
        return p if p.is_dir() else None
    for p in candidate_dirs():
        if p.is_dir():
            return p
    return None
