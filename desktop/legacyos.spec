# PyInstaller spec - absolute paths from SPECPATH, works from any cwd.
import os
import subprocess
import sys
SPEC_DIR = os.path.abspath(SPECPATH)
ROOT = os.path.dirname(SPEC_DIR)
def P(*parts): return os.path.join(ROOT, *parts)
icon_path = P("icons", "favicon.ico")
# Binary icons are not stored in GitHub: create icons/ on the fly if missing,
# so a fresh ZIP download builds without "Missing bundled file: ...\icons".
if not os.path.isfile(icon_path):
    gen = P("generate_icons.py")
    if os.path.isfile(gen):
        print("Creating icons folder and icons... / יוצר אייקונים...")
        subprocess.run([sys.executable, gen], check=False)
datas = [(P("index.html"), "web"), (P("manifest.json"), "web"),
        (P("icon.svg"), "web"), (P("sw.js"), "web"), (P("js-dos.css"), "web"),
        (P("icons"), os.path.join("web", "icons"))]
datas = [(src, dst) for src, dst in datas
         if os.path.exists(src) or os.path.basename(src) != "icons"]
for src, _dst in datas:
    if not os.path.exists(src):
        raise SystemExit("Missing bundled file: " + src
                         + " (download the full project ZIP and run build.bat)")
a = Analysis([os.path.join(SPEC_DIR, "legacyos.py")], pathex=[SPEC_DIR], binaries=[],
    datas=datas, hiddenimports=[], hookspath=[], runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure, a.zipped_data)
exe = EXE(pyz, a.scripts, a.binaries, a.zipfiles, a.datas, [], name="LegacyOS",
    debug=False, strip=False, upx=True, console=False,
    icon=icon_path if os.path.exists(icon_path) else None)
