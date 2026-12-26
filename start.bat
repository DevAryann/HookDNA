@echo off
rem Tries each Python until one really runs and is new enough.
set "OK=import sys; sys.exit(sys.version_info < (3, 9))"
"%~dp0.venv\Scripts\python.exe" -c "%OK%" >nul 2>nul && ("%~dp0.venv\Scripts\python.exe" "%~dp0src\hookdna" %* & goto end)
py -3 -c "%OK%" >nul 2>nul && (py -3 "%~dp0src\hookdna" %* & goto end)
python -c "%OK%" >nul 2>nul && (python "%~dp0src\hookdna" %* & goto end)
echo HookDNA needs Python 3.9 or newer. Get it at https://www.python.org/downloads/
:end
pause
