@echo off
rem Makes a new drama folder with a starter script, then opens the script in Notepad.
cd /d "%~dp0"
set "NAME=%*"
if not "%NAME%"=="" goto new
set /p "NAME=Type a name for the new drama, then press Enter: "
:new
call dramaengine\run.bat new %NAME% --open
echo.
pause
