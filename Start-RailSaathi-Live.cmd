@echo off
setlocal
title RailSaathi - RailRadar setup
cd /d "%~dp0" || exit /b 1
call Start-RailSaathi.cmd --live
exit /b %errorlevel%
