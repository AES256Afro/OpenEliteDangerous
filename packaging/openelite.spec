# PyInstaller spec: one-folder Windows build with two executables sharing one runtime.
#
#   cd web; npm ci; npm run build; cd ..
#   uv sync --all-groups
#   uv run pyinstaller packaging/openelite.spec --noconfirm
#
# Output: dist/OpenEliteDangerous/
#   OpenEliteDangerous.exe   windowed app; no arguments opens the window, `serve` runs only
#                            the local server (output goes to <data folder>/logs/app.log)
#   openelite-cli.exe        console build of the same command line (serve, summary, where)
#   _internal/               Python runtime, pywebview with the WebView2 loader DLLs,
#                            openelite/app/static (web/dist), openelite/kb_data (kb/ with vendor/)
#
# The data paths match what the code looks up when frozen: kb_dir() in kb/loader.py and
# static_dir() in app/server.py both resolve under sys._MEIPASS.
# UPX stays off; packed binaries trip more antivirus heuristics.
# Windows only for now; the macOS bundle comes after the first Windows release.

import re
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules
from PyInstaller.utils.win32 import versioninfo as vi

if sys.platform != "win32":
    raise SystemExit("packaging/openelite.spec builds the Windows app only")

ROOT = Path(SPECPATH).parent  # noqa: F821 (SPECPATH is injected by PyInstaller)
SRC = ROOT / "src"
HERE = ROOT / "packaging"
ICON = str(HERE / "icon.ico")
WEB = ROOT / "web" / "dist"

if not (WEB / "index.html").exists():
    raise SystemExit("web/dist/index.html is missing: run `npm ci` and `npm run build` in web/ first")

datas = [
    (str(WEB), "openelite/app/static"),
    (str(ROOT / "kb"), "openelite/kb_data"),
]
# The offline populated bubble, when the release workflow fetched it from the bubble-data prerelease.
# galaxy/bubble.py looks for it next to itself, which is openelite/galaxy/data when frozen.
BUBBLE = SRC / "openelite" / "galaxy" / "data" / "bubble.json.gz"
if BUBBLE.exists():
    datas.append((str(BUBBLE), "openelite/galaxy/data"))
hidden = (
    collect_submodules("openelite")
    + collect_submodules("uvicorn")
    + collect_submodules("sse_starlette")
    # pywebview picks its backend at run time with imports the analysis cannot see
    + ["webview.platforms.winforms", "webview.platforms.edgechromium"]
)

VERSION = re.search(
    r'__version__ = "([^"]+)"', (SRC / "openelite" / "__init__.py").read_text(encoding="utf-8")
).group(1)
_nums = tuple(int(n) for n in re.findall(r"\d+", VERSION)[:3])
_nums = (_nums + (0, 0, 0, 0))[:4]


def version_info(original_name, description):
    strings = [
        vi.StringStruct("CompanyName", "OpenEliteDangerous contributors"),
        vi.StringStruct("FileDescription", description),
        vi.StringStruct("FileVersion", VERSION),
        vi.StringStruct("InternalName", original_name),
        vi.StringStruct("LegalCopyright", "MIT License"),
        vi.StringStruct("OriginalFilename", original_name),
        vi.StringStruct("ProductName", "OpenEliteDangerous"),
        vi.StringStruct("ProductVersion", VERSION),
    ]
    return vi.VSVersionInfo(
        ffi=vi.FixedFileInfo(filevers=_nums, prodvers=_nums),
        kids=[
            vi.StringFileInfo([vi.StringTable("040904B0", strings)]),
            vi.VarFileInfo([vi.VarStruct("Translation", [0x0409, 1200])]),
        ],
    )


def analysis(script):
    return Analysis(  # noqa: F821
        [str(HERE / script)],
        pathex=[str(SRC)],
        datas=datas,
        hiddenimports=hidden,
        excludes=["tkinter", "pytest", "_pytest", "PyInstaller", "jsonschema"],
        noarchive=False,
    )


app_a = analysis("entry_app.py")
cli_a = analysis("entry_cli.py")

app_exe = EXE(  # noqa: F821
    PYZ(app_a.pure),  # noqa: F821
    app_a.scripts,
    [],
    exclude_binaries=True,
    name="OpenEliteDangerous",
    console=False,
    icon=ICON,
    upx=False,
    version=version_info("OpenEliteDangerous.exe", "OpenEliteDangerous desktop app"),
)
cli_exe = EXE(  # noqa: F821
    PYZ(cli_a.pure),  # noqa: F821
    cli_a.scripts,
    [],
    exclude_binaries=True,
    name="openelite-cli",
    console=True,
    icon=ICON,
    upx=False,
    version=version_info("openelite-cli.exe", "OpenEliteDangerous command line"),
)

COLLECT(  # noqa: F821
    app_exe,
    cli_exe,
    app_a.binaries,
    app_a.datas,
    cli_a.binaries,
    cli_a.datas,
    upx=False,
    name="OpenEliteDangerous",
)
