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
