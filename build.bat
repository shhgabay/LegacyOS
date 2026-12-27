@echo off
chcp 65001 >nul
title LegacyOS - build EXE
cd /d %~dp0
call desktop\build.bat
exit /b %errorlevel%
