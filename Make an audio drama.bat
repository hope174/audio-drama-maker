@echo off
rem Double-click to make a drama, or drag a drama's script.txt onto this file.
cd /d "%~dp0"
set "FILM=%~1"
if not "%FILM%"=="" goto make
echo These are the dramas:
call filmengine\run.bat films
echo.
set /p "FILM=Type the name of the drama to make, then press Enter: "
:make
call filmengine\run.bat make "%FILM%" --ask-play
echo.
pause
