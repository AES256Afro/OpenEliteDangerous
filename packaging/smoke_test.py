"""Smoke-test the frozen Windows build (used by the release workflow and local builds).

    uv run python packaging/smoke_test.py dist/OpenEliteDangerous

Runs both executables against a fresh temporary data folder whose settings point the journal
at an empty folder and switch EDDN off, so it never reads the real journal or sends anything:
- openelite-cli.exe: --version (must match openelite.__version__), where, doctor (knowledge
  base, page files and pywebview's WinForms backend must load), serve;
- OpenEliteDangerous.exe serve: the windowed exe's server path. Started from here it inherits
  this script's output handles; started from a shortcut it has none and writes logs/app.log.
Against each server it checks /api/health, the page, and knowledge-base answers (materials,
activities, tips, blueprints), which fail if web/dist or kb/ (with kb/vendor) is not bundled.
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def version() -> str:
    text = (ROOT / "src" / "openelite" / "__init__.py").read_text(encoding="utf-8")
    return re.search(r'__version__ = "([^"]+)"', text).group(1)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run(exe: Path, *args: str, env: dict) -> str:
    out = subprocess.run([str(exe), *args], capture_output=True, text=True, env=env, timeout=120, check=False)
    if out.returncode != 0:
        raise SystemExit(f"`{exe.name} {' '.join(args)}` failed ({out.returncode}):\n{out.stdout}\n{out.stderr}")
    return out.stdout


def get(port: int, path: str) -> tuple[int, bytes]:
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}")
    with urllib.request.urlopen(req, timeout=10) as r:  # noqa: S310 (loopback only)
        return r.status, r.read()


def check_server(exe: Path, env: dict, label: str) -> None:
    port = free_port()
    server = subprocess.Popen(
        [str(exe), "serve", "--port", str(port)], env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(60):
            if server.poll() is not None:
                raise SystemExit(f"{label}: the server exited with {server.returncode}")
            try:
                health = json.loads(get(port, "/api/health")[1])
                break
            except OSError:
                time.sleep(1)
        else:
            raise SystemExit(f"{label}: no answer on /api/health within 60 s")
        if health.get("version") != version():
            raise SystemExit(f"{label}: /api/health reports {health}, expected {version()}")
        status, page = get(port, "/")
        if status != 200 or b'<div id="root">' not in page:
            raise SystemExit(f"{label}: the page was not served (web/dist missing from the build?)")
        materials = json.loads(get(port, "/api/materials")[1])
        if len(materials) < 100:
            raise SystemExit(f"{label}: /api/materials lists {len(materials)} materials (kb/ missing?)")
        activities = json.loads(get(port, "/api/activities")[1])
        if not activities:
            raise SystemExit(f"{label}: /api/activities is empty (kb/activities.yaml missing?)")
        tips = json.loads(get(port, "/api/tips")[1])
        if not tips:
            raise SystemExit(f"{label}: /api/tips is empty (kb/tips.yaml missing?)")
        blueprints = json.loads(get(port, "/api/kb/blueprints")[1])
        if not blueprints:
            raise SystemExit(f"{label}: /api/kb/blueprints is empty (kb/vendor/coriolis missing?)")
        print(f"{label}: health, page, {len(materials)} materials, activities, tips, blueprints ok")
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()


def main() -> None:
    build = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "dist" / "OpenEliteDangerous").resolve()
    app, cli = build / "OpenEliteDangerous.exe", build / "openelite-cli.exe"
    for exe in (app, cli):
        if not exe.exists():
            raise SystemExit(f"missing {exe}")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        home, journal = Path(tmp) / "home", Path(tmp) / "journal"
        home.mkdir()
        journal.mkdir()
        settings = {"journal_dir": str(journal), "eddn": {"enabled": False}, "first_run_done": True}
        (home / "settings.json").write_text(json.dumps(settings), encoding="utf-8")
        env = {**os.environ, "OPENELITE_HOME": str(home), "PYTHONIOENCODING": "utf-8"}

        got = run(cli, "--version", env=env).strip()
        if got != version():
            raise SystemExit(f"openelite-cli.exe --version says {got!r}, expected {version()!r}")
        print("version:", got)
        where = run(cli, "where", env=env)
        if str(journal) not in " ".join(where.split()):
            raise SystemExit(f"`where` did not pick up the test journal folder:\n{where}")
        # doctor exits 1 here because the test journal folder is empty; the rows below must pass
        doc = subprocess.run([str(cli), "doctor"], capture_output=True, text=True, timeout=120, check=False,
                             env={**env, "COLUMNS": "250"})
        for row in ("Knowledge base", "Page files", "Window library"):
            if not re.search(rf"^\s*{row}\s+ok\b", doc.stdout, re.MULTILINE):
                raise SystemExit(f"doctor: {row} is not ok:\n{doc.stdout}\n{doc.stderr}")
        print("doctor: knowledge base, page files, window library ok")

        check_server(cli, env, "openelite-cli.exe serve")
        check_server(app, env, "OpenEliteDangerous.exe serve")
    print("smoke test passed")


if __name__ == "__main__":
    main()
