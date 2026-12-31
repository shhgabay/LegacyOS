# LegacyOS — ארקייד DOS 🕹️

```
███████╗██╗  ██╗ █████╗ ██╗  ██╗ █████╗ ██████╗ 
██╔════╝██║  ██║██╔══██╗██║  ██║██╔══██╗██╔══██╗
███████╗███████║███████║███████║███████║██████╔╝
╚════██║██╔══██║██╔══██║██╔══██║██╔══██║██╔══██╗
███████║██║  ██║██║  ██║██║  ██║██║  ██║██║  ██║
╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝
------------------------------------------------
        Developed by Shahar Software
      מוקדש באהבה לאשתי וילדיי היקרים
------------------------------------------------
```

מסוף DOS רטרו בדפדפן — מהדף הירוק המקורי עם כפתור `START_BUBBLE`
לארקייד מלא, בלי לאבד את הזהות.

## מה יש כאן

- **ספריית משחקים**: Bubble (משחק המבחן החופשי של js-dos), מסוף DOS ריק,
  חיפוש, סינון (מועדפים / שוחק לאחרונה / שלי / מובנים) ומיון.
- **הוספת משחק משלך**: גרירה, בחירה או הדבקה של קובץ ZIP / ‎.jsdos,
  או כתובת https לחבילה חופשית. הקובץ נשמר רק במכשיר (IndexedDB),
  נפתח בדפדפן, ואם יש כמה קבצי הפעלה — בוחרים אחד והבחירה נשמרת.
  חבילות ‎.jsdos עם `.jsdos/dosbox.conf` נתמכות כמות שהן.
- **אמולטור מודרני**: js-dos v8 (DOSBox / DOSBox-X), עם נפילה חזרה
  למנוע הישן 6.22 עבור Bubble אם החדש לא נטען.
- **שליטה מלאה**: מסך מלא, השהיה/המשך, הפעלה מחדש, קול ומיוּט,
  שמירת מצב, צילום מסך, טיימר session.
- **מובייל**: רספונסיבי, כפתורים 48px, בקרת מגע (חצים/רווח/Enter/Esc)
  בנוסף למקלדת הווירטואלית ושכבת המגע המובנות של js-dos.
- **חמש ערכות**: מטריקס ירוק (מקורי), ענבר טרמינל, כחול DOS,
  סגול ניאון, נייר בהיר. ההגדרות נשמרות במכשיר.
- **הגדרות**: עוצמת קול, מנוע, יחס תצוגה, רינדור, cycles, לכידת עכבר,
  ייצוא/ייבוא ספרייה (JSON, בלי קבצי המשחקים), מחיקת נתונים באישור.
- **PWA אופליין**: הממשק והאמולטור נשמרים במטמון אחרי טעינה ראשונה.
- **דסקטופ**: אותה אפליקציה בחלון pywebview, פורט 8781 — ראה `desktop/`.
- **ענן והוספת תוכן**: התחברות Google + Firestore לסנכרון ספרייה,
  מועדפים, סטטיסטיקה והגדרות, וטופס פשוט להוספת תוכן (שם + כתובת
  חבילה חופשית + קטגוריה + תיאור) שנשמר בשרת תחת החשבון שלך בלבד.
  קבצי ZIP גדולים נשארים במכשיר; רק מטא־דאטה עולה לשרת.

## הגדרת ענן (פעם אחת)

1. צור פרויקט Firebase, הפעל Authentication עם Google ו־Firestore.
2. מלא את `firebaseConfig` ב־`index.html`.
3. פרסם את `firestore.rules` (תקן עמיד: רק `users/{uid}`, ברירת מחדל אסור).
4. הוסף את דומיין ה־Vercel ל־Authorized domains, הוסף rewrite
   `/__/auth/:path*` ל־`https://<project>.firebaseapp.com/__/auth/:path*`
   ב־`vercel.json`, ואת `https://<domain>/__/auth/handler` ל־redirect URIs
   ב־Google Cloud.
5. עד אז האפליקציה עובדת מקומית לגמרי ואומרת שהענן לא הוגדר.

## חשוב לדעת

- שחק רק במשחקים **חופשיים** או בקבצים משלך. הפרויקט לא מארז
  משחקים מוגני זכויות.
- טעינת האמולטור הראשונה ו־Bubble דורשים אינטרנט (CDN של js-dos).
- בלי התחברות הכול מקומי. עם Google מסונכרן רק מטא־דאטה, תחת החשבון שלך.

## הרצה מקומית

```bash
python -m http.server 8781
# פתח http://localhost:8781/
```

---

## English

LegacyOS is a retro DOS terminal in the browser, upgraded from the original
green `START_BUBBLE` page into a full arcade: game library with search,
filters and favorites; add your own DOS game as ZIP / `.jsdos` (stored only
on-device in IndexedDB) or by https bundle URL; modern js-dos v8 emulator
(DOSBox / DOSBox-X) with a legacy 6.22 fallback for Bubble; fullscreen,
pause, restart, volume/mute, save state, screenshot; touch controls plus
the player's built-in soft keyboard; five themes (original matrix green
first); settings with library export/import; offline-first PWA; and a
pywebview desktop build of the same app (port 8781, see `desktop/`).

Only play free games or your own files — no copyrighted games are bundled.
First emulator load and Bubble need network (js-dos CDN); afterwards the
emulator is cached. No server, no account: everything stays on the device.

Run locally with `python -m http.server 8781` and open
`http://localhost:8781/`.

מוקדש באהבה לאשתי וילדיי היקרים ❤️

## בניית EXE / Build EXE

הרץ `build.bat` בתיקייה הראשית (או `desktop\build.bat`). הבנייה יוצרת
לבד את תיקיית `icons/` ואת כל האייקונים לפני PyInstaller, בלי Pillow
ובלי תלויות נוספות — גם מהורדת ZIP נקייה בלי תיקיית אייקונים.
התוצאה: `desktop\dist\LegacyOS.exe`.

Run `build.bat` in the main folder (or `desktop\build.bat`). It creates
the `icons/` folder and all icons itself before PyInstaller, with no
Pillow and no extra dependencies — even from a clean ZIP download with
no icons folder. Result: `desktop\dist\LegacyOS.exe`.

[shaharworlds.win — העולמות של שחר](https://shaharworlds.win/)


---

## EXE בשיטה הפשוטה — גרסה 2.1.1 / Simple-method EXE — v2.1.1

🔗 [ShaharWorlds | shaharworlds.win](https://shaharworlds.win/)

- דסקטופ: קובץ EXE אחד שלם (`LegacyOS.exe`) שנפתח בלחיצה — כל האפליקציה מוטמעת בתוכו, **בלי שרת מקומי, בלי פורט, בלי המתנה או רענון**, ועובד אופליין. אפשר להעתיק את ה־EXE לבדו לכל תיקייה.
- בנייה: הרץ `build.bat` בשורש הפרויקט ב־Windows (צריך Python מ־python.org עם "Add to PATH"). הסקריפט מתקין תלויות (wheels בלבד), יוצר אייקונים (`tools/make_icons.py`), בונה עם PyInstaller onefile + pywebview ופותח את `dist`. על כשל הוא עוצר ומדווח בעברית — לעולם לא "הצליח" על כשל. קבצי ה־desktop הישנים נשארו במאגר ולא נמחקו; הבנייה הנוכחית היא מהשורש (`desktop/main.py`).
- שמירה בדסקטופ: קובץ אמיתי ב־`%APPDATA%\LegacyOS\saves\save.json` (כתיבה אטומית עם מנעול, קובץ זמני ייחודי ומספר סדרה, גיבוי `save.json.bak`, שמירה ריקה לא דורסת שמירה קיימת, קובץ פגום נשמר בצד ומשוחזר מהגיבוי). לוג ב־`%APPDATA%\LegacyOS\logs\legacyos.log`. מחוון "נשמר לקובץ ✓" עם שעה בתחתית המסך (או סיבת כישלון קצרה בעברית). סגירה ב־X מיידית, בלי evaluate_js. בווב השמירה ב־localStorage, והשמירה מהמכשיר מתמזגת עם הקובץ לפי החדשה מביניהן.
- ספריית המשחקים, ההגדרות והמועדפים עובדים אופליין ונשמרים בקובץ. מנוע ה־DOS (js-dos) והורדת Bubble/חבילות מכתובת נטענים מהרשת רק בלחיצת שחק כשיש אינטרנט; בלי רשת מוצגת שגיאה ברורה והספרייה ממשיכה לעבוד. משחקים שהועלו נשמרים ב־IndexedDB במכשיר. התחברות Google וסנכרון ענן זמינים בגרסת האתר בלבד; ב־EXE אין התחברות אוטומטית.
- בדיקה אחרי בנייה: פתח את ה־EXE בלי אינטרנט, עשה פעולה ששומרת, ראה "נשמר לקובץ ✓", סגור ב־X ופתח שוב — ההתקדמות נשמרה. ריחוף עכבר על הקובץ מציג פרטי גרסה 2.1.1. ב־2.1.1 הוקשח האתחול: שמירת הקובץ מיושמת ישירות למצב גם כשאחסון המכשיר חסום במסמך המוטמע, כל גישות האחסון מוגנות, ושגיאת אתחול מציגה מיד אבחון בעברית עם שלב וסיבה (watchdog אחרי 8 שניות אם לא הגיע ready).

- Desktop: one complete EXE (`LegacyOS.exe`) that opens on a click — the whole app is embedded, **no local server, no port, no wait or refresh**, and it works offline. Copy the EXE alone to any folder.
- Build: run `build.bat` at the project root on Windows (needs Python from python.org with "Add to PATH"). It installs dependencies (wheels only), generates icons (`tools/make_icons.py`), builds with PyInstaller onefile + pywebview and opens `dist`. On failure it stops and reports in Hebrew — never "Success" on failure. The old desktop files remain in the repo, undeleted; the current build is from the root (`desktop/main.py`).
- Desktop save: a real file at `%APPDATA%\LegacyOS\saves\save.json` (atomic write with lock, unique tmp file and sequence number, `save.json.bak` backup; an empty save never overwrites an existing one; a corrupted file is kept aside and recovered from backup). Log at `%APPDATA%\LegacyOS\logs\legacyos.log`. A "saved to file ✓" indicator with the time sits at the bottom (or a short Hebrew failure reason). Closing with X is immediate, with no evaluate_js. On the web, saves use localStorage, and device progress merges with the file by whichever is newer.
- The game library, settings and favorites work offline and save to file. The DOS engine (js-dos) and Bubble/URL package downloads load from the network only when Play is pressed while online; offline, a clear error is shown and the library keeps working. Uploaded games stay in on-device IndexedDB. Google sign-in and cloud sync are web-only; the EXE never signs in automatically.
- Check after building: open the EXE with no internet, do something that saves, see "saved to file ✓", close with X and reopen — progress persists. Hovering the file shows version 2.1.1 details. In 2.1.1 startup was hardened: the file save is applied directly to state even when device storage is denied in the embedded document, every storage access is guarded, and an init error immediately shows a Hebrew diagnostic with stage and reason (8s watchdog if ready never arrives).
