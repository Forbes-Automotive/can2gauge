# PyInstaller recipe for the Windows build: pyinstaller packaging/Can2GaugeLogger.spec (from the project folder).
# Makes dist/Can2GaugeLogger/Can2GaugeLogger.exe and the files it needs beside it (one folder: starts faster than a
# single self-unpacking .exe).
import os

project = os.path.abspath(os.path.join(SPECPATH, ".."))

a = Analysis(
    [os.path.join(project, "run.py")],
    pathex=[project],
    hiddenimports=["serial.tools.list_ports"],
    excludes=["tkinter", "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtQml",
              "PySide6.QtQuick", "PySide6.Qt3DCore", "PySide6.QtMultimedia", "PySide6.QtPdf",
              "matplotlib", "scipy", "IPython", "pyqtgraph.opengl"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Can2GaugeLogger",
    console=False,
    icon=None,
    version=os.path.join(SPECPATH, "version_info.txt") if os.path.exists(os.path.join(SPECPATH, "version_info.txt")) else None,
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="Can2GaugeLogger")
