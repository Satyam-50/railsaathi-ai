@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "NEXT_TELEMETRY_DISABLED=1"
set "NEXT_PUBLIC_API_URL=/api"
where python >nul 2>&1
if errorlevel 1 (
  echo Python 3.10 or newer is required. Check the Python installation and PATH.
  pause
  exit /b 1
)
if not exist "frontend\out\index.html" (
  echo Preparing the local frontend. This first build needs Node.js 22 and npm.
  pushd frontend
  if not exist "node_modules\.bin\next.cmd" call npm.cmd ci
  if errorlevel 1 goto failure
  call npm.cmd run build
  if errorlevel 1 goto failure
  popd
)
if /I "%~1"=="--check" goto check
if /I "%~1"=="--live" goto live
python -u start_local.py
if errorlevel 1 goto failure
exit /b 0
:live
where pythonw >nul 2>&1
if not errorlevel 1 (
  start "" pythonw -E -s start_local.py --live
  exit /b 0
)
python -u start_local.py --live
if errorlevel 1 goto failure
exit /b 0
:check
python -u start_local.py --check
exit /b %errorlevel%
:failure
if /I "%~1"=="--check" exit /b 1
echo The local app could not start. See the error above.
pause
exit /b 1
