"""PyInstaller entry point for OpenEliteDangerous.exe (windowed).

Arguments go to the same command line as `openelite`: no arguments opens the window,
`OpenEliteDangerous.exe serve` runs only the local server. A windowed exe has no console, so
its output goes to <data folder>/logs/app.log; openelite-cli.exe prints to the terminal instead.
"""

import sys

LOG_LIMIT = 2 * 1024 * 1024


def _streams_to_log() -> None:
    # Without a console sys.stdout and sys.stderr are None, and uvicorn's log formatter calls
    # sys.stdout.isatty() when the server starts, which would kill the server thread.
    if sys.stdout is not None and sys.stderr is not None:
        return
    from openelite.config import data_home

    logs = data_home() / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    log = logs / "app.log"
    if log.exists() and log.stat().st_size > LOG_LIMIT:
        log.replace(logs / "app.1.log")
    f = open(log, "a", encoding="utf-8", buffering=1)  # noqa: SIM115 (lives as long as the app)
    sys.stdout = sys.stdout or f
    sys.stderr = sys.stderr or f


if __name__ == "__main__":
    _streams_to_log()
    from openelite.cli import main

    main()
