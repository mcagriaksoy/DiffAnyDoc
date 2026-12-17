# PyInstaller spec: one folder with DiffAnyDoc (windowed) + diffanydoc-cli.
import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules

ROOT = Path(SPECPATH).parent
WIN = sys.platform == "win32"
STATIC = ROOT / "src" / "diffanydoc" / "web" / "static"

datas, binaries, hiddenimports = [], [], []
for package in ("rapidocr_onnxruntime", "onnxruntime", "tokenizers", "pypdfium2", "pypdfium2_raw", "pdfminer", "pdfplumber"):
    try:
        d, b, h = collect_all(package)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception:
        pass
# diffanydoc ships locales/*.json and web/static/*
d, b, h = collect_all("diffanydoc")
datas += d
binaries += b
hiddenimports += h
hiddenimports += collect_submodules("uvicorn") + collect_submodules("webview")

analysis = Analysis(
    [str(ROOT / "packaging" / "entry.py")],
    pathex=[str(ROOT / "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=[
        "tkinter",
        "_tkinter",
        "idlelib",
        "unittest",
        "pydoc",
        "pydoc_data",
        "doctest",
        "lib2to3",
        "ensurepip",
        "curses",
        "pytest",
        "setuptools",
        "pip",
        "wheel",
        "matplotlib",
        "scipy",
        "pandas",
        "IPython",
        "notebook",
    ],
)

# Trim third-party type stubs, test suites, and debug symbols to shrink the bundle
# without enabling UPX (which triggers antivirus false-positives on Windows).
def _keep_data(entry):
    dest = entry[0].replace("\\", "/").lower()
    if dest.startswith("diffanydoc/"):
        return True
    if dest.endswith((".pyi", ".pdb")):
        return False
    parts = dest.split("/")
    return "tests" not in parts and "test" not in parts

analysis.datas = [d for d in analysis.datas if _keep_data(d)]
analysis.binaries = [
    b for b in analysis.binaries
    if not b[0].replace("\\", "/").lower().endswith(".pdb")
]
pyz = PYZ(analysis.pure)

# Icon, version resource, and asInvoker manifest apply to Windows only.
win_only = (
    {
        "icon": str(STATIC / "icon.ico"),
        "version": str(ROOT / "build" / "version_info.txt"),
        "manifest": str(ROOT / "packaging" / "windows" / "diffanydoc.manifest"),
    }
    if WIN
    else {}
)
gui = EXE(
    pyz, analysis.scripts, [], exclude_binaries=True,
    name="DiffAnyDoc", console=False, upx=False, **win_only,
)
cli = EXE(
    pyz, analysis.scripts, [], exclude_binaries=True,
    name="diffanydoc-cli", console=True, upx=False, **win_only,
)
COLLECT(gui, cli, analysis.binaries, analysis.datas, upx=False, name="DiffAnyDoc")

# Single-file portable .exe is opt-in only (PyInstaller onefile bootloaders
# extract into %TEMP% and trigger frequent antivirus false positives on Windows).
if WIN and os.environ.get("DIFFANYDOC_BUILD_ONEFILE") == "1":
    portable = EXE(
        pyz,
        analysis.scripts,
        analysis.binaries,
        analysis.zipfiles,
        analysis.datas,
        [],
        name="DiffAnyDoc-portable",
        console=False,
        upx=False,
        **win_only,
    )
