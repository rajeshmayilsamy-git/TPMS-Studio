@echo off
rem Starts TPMS Portable. With the folder "program" no installation is needed.
cd /d "%~dp0"
if exist "program\TPMS_Portable.exe" (
  start "" "program\TPMS_Portable.exe"
  exit /b 0
)
rem No packed program here: run the source with a private Python environment (needs Python 3.10+ and internet once).
set "ENVDIR=%LOCALAPPDATA%\TPMS_Portable_env"
if not exist "%ENVDIR%\ready.txt" (
  echo First start: downloading the needed packages. This takes a few minutes.
  py -3 -m venv "%ENVDIR%" 2>nul || python -m venv "%ENVDIR%" || goto nopython
  "%ENVDIR%\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
  echo ok> "%ENVDIR%\ready.txt"
)
"%ENVDIR%\Scripts\python.exe" -m tpms_portable %*
if errorlevel 1 pause
exit /b %errorlevel%
:nopython
echo Python was not found. Install Python 3.10 or newer from python.org, or use the version with the folder "program".
pause
exit /b 1
:failed
echo The packages could not be installed. Check the internet connection and try again.
pause
exit /b 1
