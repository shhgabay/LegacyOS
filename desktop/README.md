# LegacyOS — Desktop / דסקטופ

אותה אפליקציית ווב בדיוק, בחלון משלה (pywebview), פורט מקומי 8781.

## בניית EXE (Windows)

1. עדכן את המאגר.
2. היכנס לתיקיית `desktop`.
3. הרץ `build.bat`.
4. הקובץ ייווצר ב־`dist\LegacyOS.exe`.

## הערות

- הממשק, ההגדרות והמשחקים שהוספת נשמרים במכשיר
  (`~/.legacyos-desktop-v2`, כולל `desktop.log` לאבחון).
- טעינת האמולטור (js-dos) הראשונה ומשחק Bubble דורשים רשת;
  אחר כך האמולטור נשמר במטמון הדפדפן של החלון.
- אם משהו נכשל, החלון מציג דף שגיאה בעברית עם נתיב הלוג — לעולם לא חלון ריק.

## English

Same web app in its own pywebview window (local port 8781).
Run `build.bat` on Windows to produce `dist\LegacyOS.exe`.
First emulator load and Bubble need network; afterwards the emulator is cached.
