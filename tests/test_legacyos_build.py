"""LegacyOS EXE build regression tests (icons folder missing from ZIP)."""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def main():
    gen = read("generate_icons.py")
    assert "PIL" not in gen and "Pillow" in gen  # stdlib only, documented
    bat = read("desktop", "build.bat")
    assert "generate_icons.py" in bat
    assert bat.index("generate_icons.py") < bat.index("PyInstaller")
    assert 'mkdir "..\\icons"' in bat
    assert "favicon.ico" in bat
    with open(os.path.join(ROOT, "desktop", "build.bat"), "rb") as f:
        assert b"\r\n" in f.read()
    root_bat = read("build.bat")
    # Simple method: root build.bat builds the single embedded EXE itself.
    assert "desktop\\main.py" in root_bat and "--onefile" in root_bat
    assert "--version-file" in root_bat and "tools\\make_icons.py" in root_bat
    spec = read("desktop", "legacyos.spec")
    assert "generate_icons.py" in spec and "subprocess" in spec
    assert "https://shaharworlds.win/" in read("index.html")
    assert "https://shaharworlds.win/" in read("README.md")
    # Generator really creates icons/ from nothing.
    with tempfile.TemporaryDirectory() as tmp:
        script = os.path.join(tmp, "generate_icons.py")
        with open(script, "w", encoding="utf-8") as f:
            f.write(gen)
        subprocess.run([sys.executable, script], check=True,
                       capture_output=True, text=True)
        for name in ("favicon.ico", "icon-16.png", "icon-192.png",
                     "icon-512.png"):
            path = os.path.join(tmp, "icons", name)
            assert os.path.isfile(path) and os.path.getsize(path) > 0, name
        with open(os.path.join(tmp, "icons", "favicon.ico"), "rb") as f:
            assert f.read(4) == b"\x00\x00\x01\x00"
    print("ALL_TESTS_PASS")


if __name__ == "__main__":
    main()
