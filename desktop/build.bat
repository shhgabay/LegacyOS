@echo off
title LegacyOS - build EXE
cd /d %~dp0
echo Building LegacyOS.exe ...
where py >nul 2>nul
if errorlevel 1 goto usepython
set PY=py
goto checkpy
:usepython
set PY=python
:checkpy
%PY% --version
if errorlevel 1 goto nopython
echo Installing dependencies...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo Building EXE...
%PY% -m PyInstaller --clean --noconfirm legacyos.spec
if errorlevel 1 goto failed
echo.
echo Done! File is in dist\LegacyOS.exe
start "" dist
pause
exit /b 0
:nopython
echo Python not found. Install from python.org and tick Add to PATH.
pause
exit /b 1
:failed
echo Build failed. See the error above.
pause
exit /b 1
