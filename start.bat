@echo off
rem Tries each Python on this computer until one really runs and is new enough.
setlocal
set "OK=import sys; sys.exit(sys.version_info < (3, 9))"
set "APP=%~dp0src\hookdna"
if not exist "%APP%" (
  echo Please extract the whole zip first: right-click it, then Extract All. Then open start.bat in the new folder.
  goto end
)
"%~dp0.venv\Scripts\python.exe" -c "%OK%" >nul 2>nul && ("%~dp0.venv\Scripts\python.exe" "%APP%" %* & goto end)
py -3 -c "%OK%" >nul 2>nul && (py -3 "%APP%" %* & goto end)
for /f "delims=" %%P in ('where python 2^>nul') do "%%P" -c "%OK%" >nul 2>nul && ("%%P" "%APP%" %* & goto end)
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do "%%~D\python.exe" -c "%OK%" >nul 2>nul && ("%%~D\python.exe" "%APP%" %* & goto end)
echo HookDNA needs Python 3.9 or newer.
echo Get it at https://www.python.org/downloads/ and tick "Add python.exe to PATH" on its first screen.
:end
pause
