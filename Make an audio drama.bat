@echo off
rem Double-click to make a drama, or drag a drama's script.txt onto this file.
cd /d "%~dp0"
set "DRAMA=%~1"
if not "%DRAMA%"=="" goto make
echo These are the dramas:
call dramaengine\run.bat dramas
echo.
set /p "DRAMA=Type the name of the drama to make, then press Enter: "
:make
call dramaengine\run.bat make "%DRAMA%" --ask-play
echo.
pause
