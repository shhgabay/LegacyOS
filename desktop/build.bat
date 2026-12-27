@echo off
chcp 65001 >nul
title LegacyOS - build EXE
cd /d %~dp0
echo Building LegacyOS.exe ...
echo בונה את LegacyOS.exe ...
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
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo Creating icons folder and icons...
echo יוצר תיקיית אייקונים ואייקונים...
if not exist "..\icons" mkdir "..\icons"
%PY% "..\generate_icons.py"
if errorlevel 1 goto iconfailed
if not exist "..\icons\favicon.ico" goto iconfailed
echo Icons ready.
echo Building EXE...
%PY% -m PyInstaller --clean --noconfirm legacyos.spec
if errorlevel 1 goto failed
echo.
echo Done! File is in dist\LegacyOS.exe
echo סיימנו! הקובץ בתיקיית dist
start "" dist
pause
exit /b 0
:nopython
echo Python not found. Install from python.org and tick Add to PATH.
echo לא נמצא Python. התקן מ-python.org וסמן Add to PATH.
pause
exit /b 1
:iconfailed
echo Icon creation failed. Check that generate_icons.py is in the main folder.
echo יצירת האייקונים נכשלה. בדוק שהקובץ generate_icons.py בתיקייה הראשית.
pause
exit /b 1
:failed
echo Build failed. See the error above.
echo הבנייה נכשלה. ראה את השגיאה למעלה.
pause
exit /b 1
