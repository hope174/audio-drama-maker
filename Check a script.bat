@echo off
rem Looks for mistakes in a script without making the drama.
cd /d "%~dp0"
set "DRAMA=%~1"
if not "%DRAMA%"=="" goto check
echo These are the dramas:
call dramaengine\run.bat dramas
echo.
set /p "DRAMA=Type the name of the drama to check, then press Enter: "
:check
call dramaengine\run.bat check "%DRAMA%"
echo.
pause
