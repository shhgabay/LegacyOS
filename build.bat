@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
echo ============================================
echo  LegacyOS 2.1.1 - בניית LegacyOS.exe
echo  קובץ אחד שלם, נפתח בלחיצה, עובד בלי אינטרנט.
echo ============================================
echo.
echo [1/5] בודק Python...
python --version
if errorlevel 1 goto :no_python
echo.
echo [2/5] מתקין תלויות (wheels בלבד)...
python -m pip install --only-binary=:all: "pywebview>=5.0" "pyinstaller>=6.0"
if errorlevel 1 goto :fail_deps
echo.
echo [3/5] יוצר אייקונים...
if not exist icons mkdir icons
if errorlevel 1 goto :fail_icons
python tools\make_icons.py
if errorlevel 1 goto :fail_icons
if not exist favicon.ico goto :fail_icons
if not exist icons\icon-256.png goto :fail_icons
echo.
echo [4/5] בונה את קובץ ה-EXE היחיד...
python -m PyInstaller --onefile --windowed --name LegacyOS --icon favicon.ico --version-file version_info.txt --add-data "index.html;." --add-data "icon.svg;." --add-data "js-dos.css;." desktop\main.py
if errorlevel 1 goto :fail_build
echo.
echo [5/5] בודק את התוצאה...
if not exist dist\LegacyOS.exe goto :fail_missing
echo.
echo הצליח! הקובץ מוכן: dist\LegacyOS.exe
echo אפשר להעתיק אותו לבדו לכל תיקייה - עובד לבד, בלי אינטרנט, בלי התקנה.
explorer dist
pause
exit /b 0

:no_python
echo.
echo שגיאה: Python לא נמצא.
echo התקן Python מ-python.org וסמן "Add to PATH", ואז הרץ שוב.
pause
exit /b 1

:fail_deps
echo.
echo שגיאה: התקנת התלויות נכשלה. בדוק חיבור ונסה שוב.
pause
exit /b 1

:fail_icons
echo.
echo שגיאה: יצירת האייקונים נכשלה. ראה את השגיאה למעלה.
pause
exit /b 1

:fail_build
echo.
echo שגיאה: הבנייה נכשלה. ראה את השגיאה למעלה. לא נוצר EXE.
pause
exit /b 1

:fail_missing
echo.
echo שגיאה: dist\LegacyOS.exe לא נוצר.
pause
exit /b 1
