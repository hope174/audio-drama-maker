@echo off
rem Opens Audio Drama Maker, the window for writing and making dramas.
cd /d "%~dp0"
call dramaengine\findpython.bat
if not defined PY (
    echo Python is not installed on this computer. Double-click Setup.bat first.
    pause
    exit /b 1
)
%PY% -c "import wx, edge_tts, miniaudio, numpy, scipy, soundfile" >nul 2>&1
if errorlevel 1 (
    echo Audio Drama Maker is not set up yet. Double-click Setup.bat first.
    pause
    exit /b 1
)
rem pythonw runs the window without a black console window behind it.
set PYW=%PY:python.exe=pythonw.exe%
if "%PY%"=="py -3" set "PYW=pyw -3"
if "%PY%"=="python" set "PYW=pythonw"
start "" %PYW% -m dramaengine.app
