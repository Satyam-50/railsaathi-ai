@echo off
setlocal
cd /d "%~dp0" || exit /b 1
title RailSaathi - AWS connection check
python -E -s -m infrastructure.aws_connection --login
set "result=%errorlevel%"
pause
exit /b %result%
