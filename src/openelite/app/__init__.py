"""The desktop app: local server in a thread, a WebView2 / WKWebView window on top."""

from __future__ import annotations

import logging
import socket
import threading
import time
import urllib.request

from openelite import __version__

log = logging.getLogger(__name__)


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


def main(port: int = 51834) -> None:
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
    try:
        import webview
    except ImportError:
        import webbrowser

        webbrowser.open(base)
        log.info("pywebview not installed; opened the browser instead. Ctrl+C to quit.")
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            return
    window = webview.create_window(
        f"OpenEliteDangerous {__version__}",
        base,
        width=1440,
        height=900,
        min_size=(1024, 680),
        background_color="#0b0b0d",
        text_select=True,
    )
    window.events.closed += lambda: runtime.stop()
    webview.start(private_mode=False, storage_path=str(runtime.store.home / "webview"))
