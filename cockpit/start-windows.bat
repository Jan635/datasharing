@echo off
rem Mandat Cockpit starten (Windows). Doppelklick genuegt.
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1

where py >nul 2>nul
if %errorlevel%==0 (
  py -3 server.py --open
  goto ende
)
where python >nul 2>nul
if %errorlevel%==0 (
  python server.py --open
  goto ende
)

echo.
echo Python wurde nicht gefunden.
echo Bitte Python 3 installieren: https://www.python.org/downloads/
echo Bei der Installation "Add python.exe to PATH" anhaken und danach diese Datei erneut starten.
echo.

:ende
pause
