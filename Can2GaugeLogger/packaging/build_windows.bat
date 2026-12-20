@echo off
rem Builds dist\Can2GaugeLogger\Can2GaugeLogger.exe on a Windows PC with Python 3.11+ installed.
rem Run from anywhere: it works in the Can2GaugeLogger folder.
cd /d "%~dp0.."
if not exist .venv (
  py -3 -m venv .venv || goto :error
)
call .venv\Scripts\activate.bat || goto :error
python -m pip install --upgrade pip || goto :error
python -m pip install -r requirements-dev.txt || goto :error
python -m pytest -q tests || goto :error
pyinstaller --noconfirm --clean packaging\Can2GaugeLogger.spec || goto :error
echo.
echo Built: %CD%\dist\Can2GaugeLogger\Can2GaugeLogger.exe
goto :eof
:error
echo Build failed.
exit /b 1
