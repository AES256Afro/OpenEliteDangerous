"""Command line: `openelite gui` opens the app, `openelite serve` runs only the local server,
`openelite summary` prints what the journal says about the commander."""

from __future__ import annotations

import logging
import sys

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


def main() -> None:
    try:
        cli()
    except KeyboardInterrupt:
        sys.exit(130)
