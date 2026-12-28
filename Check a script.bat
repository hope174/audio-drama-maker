@echo off
rem Looks for mistakes in a script without making the drama.
cd /d "%~dp0"
set "FILM=%~1"
if not "%FILM%"=="" goto check
echo These are the dramas:
call filmengine\run.bat films
echo.
set /p "FILM=Type the name of the drama to check, then press Enter: "
:check
call filmengine\run.bat check "%FILM%"
echo.
pause
