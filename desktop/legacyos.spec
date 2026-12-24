# PyInstaller spec - absolute paths from SPECPATH, works from any cwd.
import os
SPEC_DIR = os.path.abspath(SPECPATH)
ROOT = os.path.dirname(SPEC_DIR)
def P(*parts): return os.path.join(ROOT, *parts)
icon_path = P("icons", "favicon.ico")
datas = [(P("index.html"), "web"), (P("manifest.json"), "web"),
        (P("icon.svg"), "web"), (P("sw.js"), "web"), (P("js-dos.css"), "web"),
        (P("icons"), os.path.join("web", "icons"))]
for src, _dst in datas:
    if not os.path.exists(src):
        raise SystemExit("Missing bundled file: " + src)
a = Analysis([os.path.join(SPEC_DIR, "legacyos.py")], pathex=[SPEC_DIR], binaries=[],
    datas=datas, hiddenimports=[], hookspath=[], runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure, a.zipped_data)
exe = EXE(pyz, a.scripts, a.binaries, a.zipfiles, a.datas, [], name="LegacyOS",
    debug=False, strip=False, upx=True, console=False,
    icon=icon_path if os.path.exists(icon_path) else None)
