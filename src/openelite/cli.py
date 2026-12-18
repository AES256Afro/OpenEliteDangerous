"""Command line: `openelite gui` opens the app, `openelite serve` runs only the local server,
`openelite summary` prints what the journal says about the commander."""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from openelite import __version__

cli = typer.Typer(add_completion=False, no_args_is_help=False, invoke_without_command=True)
console = Console()


def _setup_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


@cli.callback()
def _root(ctx: typer.Context, version: bool = typer.Option(False, "--version", help="Print the version")):
    if version:
        console.print(__version__)
        raise typer.Exit()
    if ctx.invoked_subcommand is None:
        gui()


@cli.command()
def gui(port: int = 51834, verbose: bool = False):
    """Open the desktop window (default)."""
    _setup_logging(verbose)
    from openelite.app import main as app_main

    app_main(port=port)


@cli.command()
def serve(port: int = 51834, verbose: bool = False):
    """Run only the local server, for the browser or the Vite dev page."""
    _setup_logging(verbose)
    from openelite.app.runtime import Runtime
    from openelite.app.server import run_server

    rt = Runtime()
    rt.start()
    console.print(f"OpenEliteDangerous {__version__} on http://127.0.0.1:{port}  (journal: {rt.journal_dir})")
    run_server(rt, port=port, log_level="debug" if verbose else "warning")


@cli.command()
def bubble(
    dump: Annotated[Path, typer.Option(help="EDSM's populated systems dump, from https://www.edsm.net/dump/systemsPopulated.json.gz")],
    out: Annotated[Path, typer.Option(help="Where to write the compact file")] = Path("bubble.json.gz"),
    source_date: Annotated[str, typer.Option(help="When EDSM generated the dump (its Last-Modified header)")] = "",
):
    """Build the offline populated-bubble file the map uses without a connection."""
    from openelite.galaxy.bubble import build

    n = build(dump, out, source_date)
    console.print(f"{n:,} systems written to {out} ({out.stat().st_size / 1e6:.1f} MB)")
    if n < 1000:
        raise typer.Exit(1)


@cli.command()
def summary():
    """Replay the journal and print the commander's state."""
    from openelite.config import Store
    from openelite.journal.paths import find_journal_dir
    from openelite.journal.reader import (
        COMPANION_FILES,
        iter_events,
        list_journal_files,
        read_companion,
    )
    from openelite.journal.state import CommanderState

    store = Store()
    d = find_journal_dir(store.settings.journal_dir or None)
    if d is None:
        console.print("[red]No journal folder found.[/red] Set one in Settings or OPENELITE_HOME/settings.json.")
        raise typer.Exit(1)
    st = CommanderState()
    files = list_journal_files(d)
    for f in files:
        for ev in iter_events(f):
            st.apply(ev)
    for name in COMPANION_FILES:
        obj = read_companion(d, name)
        if obj:
            st.apply_companion(name, obj)
    console.print(f"Journal: {d} ({len(files)} files)")
    console.print(f"CMDR {st.commander}  {st.credits:,} Cr  {st.session.game_mode}  game {st.session.game_version}")
    loc = st.location
    where = f"{loc.system}" + (f", {loc.station}" if loc.station else "") + (" (docked)" if loc.docked else "")
    console.print(f"At {where}")
    ship = st.current_ship
    if ship:
        console.print(f"Ship: {ship.ship_type} {ship.name!r} jump {ship.max_jump_range:.1f} ly, rebuy {ship.rebuy:,} Cr")
    t = Table(title="Ranks")
    t.add_column("Rank")
    t.add_column("Level", justify="right")
    t.add_column("Progress", justify="right")
    for k, v in st.ranks.items():
        t.add_row(k, str(v), f"{st.progress.get(k, 0)}%")
    console.print(t)
    e = Table(title=f"Engineers ({len(st.engineers)} known)")
    e.add_column("Engineer")
    e.add_column("Status")
    e.add_column("Grade", justify="right")
    for s in sorted(st.engineers.values(), key=lambda x: (x.progress != "Unlocked", -x.rank, x.engineer)):
        e.add_row(s.engineer, s.progress, str(s.rank) if s.progress == "Unlocked" else "")
    console.print(e)
    m = st.materials
    console.print(f"Materials: raw {sum(m.raw.values())}, manufactured {sum(m.manufactured.values())}, encoded {sum(m.encoded.values())}")
    console.print(f"Ships: {len(st.ships)}, stored modules: {len(st.stored_modules)}, missions: {len(st.missions)}, visited systems: {len(st.visited)}")


@cli.command()
def where():
    """Print the data folder and the journal folder."""
    from openelite.config import Store
    from openelite.journal.paths import candidate_dirs, find_journal_dir

    store = Store()
    console.print(f"Data folder: {store.home}")
    console.print(f"Journal folder: {find_journal_dir(store.settings.journal_dir or None)}")
    console.print("Candidates: " + ", ".join(str(p) for p in candidate_dirs()))


@cli.command()
def doctor():
    """Check the install: data folder, journal, knowledge base, page files, the window runtime."""
    import socket

    from openelite.app.server import static_dir
    from openelite.config import Store
    from openelite.journal.paths import find_journal_dir
    from openelite.kb.loader import kb_dir, load

    checks: list[tuple[str, bool, str]] = []

    def check(name: str, fn) -> None:
        try:
            ok, detail = fn()
        except Exception as e:  # each check reports its own failure
            ok, detail = False, f"{type(e).__name__}: {e}"
        checks.append((name, ok, detail))

    def data_folder():
        store = Store()
        probe = store.home / ".write-test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return True, str(store.home)

    def journal():
        store = Store()
        d = find_journal_dir(store.settings.journal_dir or None)
        if not d:
            return False, "not found. Start the game once, or set the folder in Settings (usually Saved Games\\Frontier Developments\\Elite Dangerous)"
        n = len(list(d.glob("Journal.*.log")))
        return n > 0, f"{d} ({n} journal files)"

    def knowledge():
        ships = load("ships").get("ships", [])
        return len(ships) > 40, f"{kb_dir()} ({len(ships)} ships)"

    def page():
        sd = static_dir()
        ok = bool(sd and (sd / "index.html").exists())
        return ok, str(sd) if ok else "the built page is missing (web/dist); from a checkout run npm run build in web/"

    def webview2():
        if sys.platform != "win32":
            return True, "not needed on this system"
        import winreg

        key = r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
        for hive, path in ((winreg.HKEY_LOCAL_MACHINE, key), (winreg.HKEY_CURRENT_USER, key.replace("WOW6432Node\\", ""))):
            try:
                with winreg.OpenKey(hive, path) as k:
                    version = winreg.QueryValueEx(k, "pv")[0]
                    if version and version != "0.0.0.0":
                        return True, f"WebView2 runtime {version}"
            except OSError:
                continue
        return False, "WebView2 runtime not found. Install the Evergreen runtime: https://developer.microsoft.com/microsoft-edge/webview2/ (without it the window stays blank; meanwhile run `openelite-cli serve` and open http://127.0.0.1:51834 in a browser)"

    def window_backend():
        if sys.platform == "win32":
            import webview.platforms.winforms  # noqa: F401  loads pythonnet and the WebView2 assemblies, opens nothing

            return True, "pywebview with Edge WebView2"
        import webview  # noqa: F401

        return True, "pywebview"

    def offline_map():
        from openelite.config import data_home
        from openelite.galaxy import bubble

        info = bubble.Bubble([data_home() / bubble.FILE, bubble.PACKAGED]).info()
        if not info:
            return True, f"no copy yet; the app fetches one from {bubble.RELEASE_URL}"
        return True, f"{info['systems']:,} systems, built {info['built'][:10]}{' (bundled)' if info['packaged'] else ''}"

    def port():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", 51834))
                return True, "51834 is free"
            except OSError:
                return True, "51834 is in use: by a running copy, which a new launch brings forward, or by another program, and then the app picks a free port"

    check("Data folder", data_folder)
    check("Journal folder", journal)
    check("Knowledge base", knowledge)
    check("Page files", page)
    check("Window runtime", webview2)
    check("Window library", window_backend)
    check("Local port", port)
    check("Offline map", offline_map)

    table = Table(show_header=False, box=None)
    for name, ok, detail in checks:
        table.add_row(name, "[green]ok[/green]" if ok else "[red]problem[/red]", detail)
    console.print(f"OpenEliteDangerous {__version__}{' (installed build)' if getattr(sys, 'frozen', False) else ''}")
    console.print(table)
    if not all(ok for _, ok, _ in checks):
        raise typer.Exit(1)


def main() -> None:
    try:
        cli()
    except KeyboardInterrupt:
        sys.exit(130)
