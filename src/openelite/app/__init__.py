"""The desktop app: local server in a thread, a WebView2 / WKWebView window on top.

When the window cannot open (no WebView2 runtime on Windows, where pywebview would fall back to the old MSHTML
engine and show a blank page, or no pywebview at all), the page opens in the system browser instead and the app
runs until Quit is pressed there. A second launch brings the running copy forward rather than starting a second
server, which would read the journal and send to EDDN, EDSM and Inara twice.
"""

from __future__ import annotations

import json
import logging
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from typing import Any

from openelite import __version__

log = logging.getLogger(__name__)

WEBVIEW2_URL = "https://developer.microsoft.com/microsoft-edge/webview2/"


def _free_port(preferred: int) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", preferred))
            return preferred
        except OSError:
            s.bind(("127.0.0.1", 0))
            return s.getsockname()[1]


def _wait_for(url: str, timeout: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:  # noqa: S310 (loopback only)
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.15)
    return False


def _call(url: str, method: str = "GET") -> dict[str, Any] | None:
    try:
        req = urllib.request.Request(url, method=method, data=b"" if method == "POST" else None)  # noqa: S310 (loopback only)
        with urllib.request.urlopen(req, timeout=2) as r:  # noqa: S310
            return json.loads(r.read())
    except Exception:
        return None


def running_copy(port: int) -> dict[str, Any] | None:
    """The health answer of this app if it already listens on `port`."""
    got = _call(f"http://127.0.0.1:{port}/api/health")
    return got if got and got.get("ok") and got.get("version") else None


def window_problem() -> str:
    """Why the desktop window cannot show the page, or "" when it can."""
    try:
        import webview  # noqa: F401
    except ImportError:
        return "The window library (pywebview) is not installed."
    if sys.platform == "win32":
        try:
            import webview.platforms.winforms as wf
        except Exception as e:  # pythonnet or .NET missing
            return f"The window could not load ({e})."
        if not wf.is_chromium:
            return "The Microsoft Edge WebView2 runtime is not installed, so the window would stay blank."
    return ""


def _window(runtime: Any, base: str) -> None:
    import webview

    window = webview.create_window(
        f"OpenEliteDangerous {__version__}",
        base,
        width=1440,
        height=900,
        min_size=(1024, 680),
        background_color="#0b0b0d",
        text_select=True,
    )

    def focus() -> None:
        try:
            window.restore()
            window.show()
            # Raising a window from another process is refused on Windows; a moment on top brings it forward.
            window.on_top = True
            window.on_top = False
        except Exception:
            log.debug("could not bring the window forward", exc_info=True)

    runtime.shell = {"mode": "window", "reason": ""}
    runtime.focus = focus
    window.events.closed += lambda: runtime.stop()
    webview.start(private_mode=False, storage_path=str(runtime.store.home / "webview"))


def _browser(runtime: Any, base: str, reason: str) -> None:
    runtime.shell = {"mode": "browser", "reason": reason}
    runtime.focus = lambda: webbrowser.open(base)
    log.warning("%s Opening %s in the browser instead.", reason, base)
    webbrowser.open(base)
    try:
        runtime.quit_event.wait()
    except KeyboardInterrupt:
        pass
    runtime.stop()


def main(port: int = 51834) -> None:
    if running_copy(port):
        base = f"http://127.0.0.1:{port}"
        if not (_call(f"{base}/api/app/focus", "POST") or {}).get("ok"):
            webbrowser.open(base)
        log.info("already running on %s", base)
        return

    from openelite.app.runtime import Runtime
    from openelite.app.server import run_server

    port = _free_port(port)
    runtime = Runtime()
    runtime.start()
    threading.Thread(target=run_server, args=(runtime,), kwargs={"port": port}, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    if not _wait_for(f"{base}/api/health"):
        log.error("server did not start on %s", base)
        return
    reason = window_problem()
    if not reason:
        try:
            _window(runtime, base)
            return
        except Exception as e:
            log.exception("the window failed")
            reason = f"The window did not open ({e})."
    _browser(runtime, base, reason)
