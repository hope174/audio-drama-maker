@echo off
rem Closes the local voice software and frees its memory. It starts again by itself when needed.
cd /d "%~dp0"
call dramaengine\run.bat voices-off
pause
