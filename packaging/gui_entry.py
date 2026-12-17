"""Entry point of OpenEliteDangerous.exe, the windowed program.

A windowed build has no console, so stdout and stderr are None; anything printed or logged would
be lost or raise. They go to logs/app.log in the data folder instead, which is the file to attach
to a bug report.
"""

import logging
import sys

from openelite.config import data_home

if sys.stdout is None or sys.stderr is None:
    logs = data_home() / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    stream = open(logs / "app.log", "a", encoding="utf-8", buffering=1)  # noqa: SIM115  lives as long as the process
    sys.stdout = sys.stdout or stream
    sys.stderr = sys.stderr or stream

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s", stream=sys.stderr)

from openelite.app import main  # noqa: E402  after the streams exist

main()
