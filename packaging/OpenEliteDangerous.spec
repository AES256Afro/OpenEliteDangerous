# PyInstaller spec: one folder holding two programs that share the same files.
#   OpenEliteDangerous.exe  windowed, opens the app window
#   openelite.exe           console, the command line (serve, summary, where, doctor)
#
# From the repo root, after `npm run build` in web/:
#   uv run pyinstaller packaging/OpenEliteDangerous.spec --noconfirm
# Output: dist/OpenEliteDangerous/

import re
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).parent  # noqa: F821  (SPECPATH is set by PyInstaller)
version = re.search(r'__version__\s*=\s*"([^"]+)"', (ROOT / "src" / "openelite" / "__init__.py").read_text(encoding="utf-8")).group(1)
page = ROOT / "web" / "dist"
if not (page / "index.html").exists():
    raise SystemExit("web/dist is missing: run `npm ci` and `npm run build` in web/ first")

# Same layout the code looks for when frozen (kb/loader.py kb_dir, app/server.py static_dir).
datas = [
    (str(ROOT / "kb"), "openelite/kb_data"),
    (str(page), "openelite/app/static"),
] + collect_data_files("webview")

# uvicorn picks its loop, protocol and lifespan modules by name at run time.
hiddenimports = collect_submodules("uvicorn") + collect_submodules("openelite") + ["webview.platforms.winforms", "webview.platforms.edgechromium"]

excludes = ["tkinter", "matplotlib", "numpy", "PIL", "pytest", "IPython"]
pathex = [str(ROOT / "src")]


def analysis(script):
    return Analysis(  # noqa: F821
        [str(ROOT / "packaging" / script)],
        pathex=pathex,
        datas=datas,
        hiddenimports=hiddenimports,
        excludes=excludes,
        noarchive=False,
    )


gui_a = analysis("gui_entry.py")
cli_a = analysis("cli_entry.py")

common = dict(
    exclude_binaries=True,
    debug=False,
    strip=False,
    upx=False,
    icon=str(ROOT / "packaging" / "icon.ico"),
    version=None,
)

gui_exe = EXE(PYZ(gui_a.pure), gui_a.scripts, [], name="OpenEliteDangerous", console=False, **common)  # noqa: F821
cli_exe = EXE(PYZ(cli_a.pure), cli_a.scripts, [], name="openelite", console=True, **common)  # noqa: F821

coll = COLLECT(  # noqa: F821
    gui_exe, gui_a.binaries, gui_a.datas,
    cli_exe, cli_a.binaries, cli_a.datas,
    strip=False,
    upx=False,
    name="OpenEliteDangerous",
)
