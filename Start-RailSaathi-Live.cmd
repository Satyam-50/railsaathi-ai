@echo off
setlocal
title RailSaathi - Private RailRadar sign-in
cd /d "%~dp0" || exit /b 1
echo RailSaathi AI - private RailRadar connection
echo Paste ONLY at the hidden prompt below. Use right-click to paste, then press Enter.
echo Nothing will appear while you paste. Never share this terminal or the key.
echo.
call Start-RailSaathi.cmd --live
exit /b %errorlevel%
