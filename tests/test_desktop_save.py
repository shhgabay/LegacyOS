"""LegacyOS desktop save-layer + embedded-document unit tests.

Run: python tests/test_desktop_save.py
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("app_main", os.path.join(ROOT, "desktop", "main.py"))
main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main)
SAMPLE_KEY = "legacyos-v10"


def payload(data, seq=None):
    body = {"version": main.VERSION, "data": data}
    if seq is not None:
        body["seq"] = seq
    return json.dumps(body, ensure_ascii=False)


REAL_DATA = {'legacyos-v10': {'settings': {'theme': 'matrix', 'volume': 80, 'muted': False}, 'meta': {'builtin-bubble': {'favorite': True, 'plays': 3, 'lastPlayed': 1767225600000}}, '_savedAt': 1767225600000}}


def test_save_load_roundtrip():
    with tempfile.TemporaryDirectory() as d:
        store = main.SaveStore(os.path.join(d, "saves"))
        assert store.load() == {"ok": True, "data": {}, "recovered": False}
        data = {SAMPLE_KEY: {"theme": "x", "score": 5}}
        assert store.save(payload(data))["ok"]
        loaded = store.load()
        assert loaded["ok"] and loaded["data"] == data and not loaded["recovered"]
        data2 = {SAMPLE_KEY: {"theme": "y", "score": 6}}
        assert store.save(payload(data2))["ok"]
        assert os.path.exists(store.backup_path)
        with open(store.backup_path, encoding="utf-8") as f:
            assert json.load(f)["data"] == data
    print("PASS save/load roundtrip + backup")


def test_empty_never_overwrites():
    with tempfile.TemporaryDirectory() as d:
        store = main.SaveStore(os.path.join(d, "saves"))
        assert store.save(payload(REAL_DATA))["ok"]
        for empty in [{}, {"a": []}, {"a": None, "b": ""}]:
            res = store.save(payload(empty))
            assert not res["ok"] and res["reason"] == "empty-over-existing", res
        assert store.load()["data"] == REAL_DATA
    print("PASS empty save rejected over existing")


def test_corrupt_recovers_from_backup():
    with tempfile.TemporaryDirectory() as d:
        store = main.SaveStore(os.path.join(d, "saves"))
        assert store.save(payload(REAL_DATA))["ok"]
        assert store.save(payload({SAMPLE_KEY: {"changed": True}}))["ok"]
        with open(store.path, "w", encoding="utf-8") as f:
            f.write("{not json!!")
        loaded = store.load()
        assert loaded["ok"] and loaded["recovered"]
        assert loaded["data"] == REAL_DATA
        assert any(".corrupt-" in n for n in os.listdir(store.save_dir))
    print("PASS corrupted save recovers from backup, original kept")


def test_bad_payloads_rejected():
    with tempfile.TemporaryDirectory() as d:
        store = main.SaveStore(os.path.join(d, "saves"))
        assert not store.save("not json")["ok"]
        assert not store.save(json.dumps({"data": [1, 2]}))["ok"]
        assert not store.save("x" * (main.MAX_SAVE_BYTES + 1))["ok"]
    print("PASS bad payloads rejected")


def test_real_payload_roundtrip():
    with tempfile.TemporaryDirectory() as d:
        store = main.SaveStore(os.path.join(d, "saves"))
        assert store.save(payload(REAL_DATA, seq=1))["ok"]
        assert store.load()["data"] == REAL_DATA
    print("PASS real payload write/read roundtrip")

def test_concurrent_saves_all_succeed():
    # Regression (EretzIr 2.0.1): immediate saves on separate js_api
    # threads collided on one shared tmp file and most failed.
    with tempfile.TemporaryDirectory() as d:
        store = main.SaveStore(os.path.join(d, "saves"))
        results = []
        def worker(i):
            data = json.loads(json.dumps(REAL_DATA))
            data[SAMPLE_KEY]["_savedAt"] = i
            results.append(store.save(payload(data, seq=i + 1)))
        threads = [threading.Thread(target=worker, args=(i,)) for i in range(40)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert len(results) == 40 and all(r["ok"] for r in results), results
        assert store.load()["data"][SAMPLE_KEY]
        assert not [n for n in os.listdir(store.save_dir) if n.endswith(".tmp")]
    print("PASS 40 concurrent saves all succeed, no tmp leftovers")


def test_old_seq_never_overwrites_newer():
    with tempfile.TemporaryDirectory() as d:
        store = main.SaveStore(os.path.join(d, "saves"))
        newer = json.loads(json.dumps(REAL_DATA)); newer[SAMPLE_KEY]["_savedAt"] = 999
        older = json.loads(json.dumps(REAL_DATA)); older[SAMPLE_KEY]["_savedAt"] = 1
        assert store.save(payload(newer, seq=5))["ok"]
        res = store.save(payload(older, seq=3))
        assert res["ok"] and res["reason"] == "superseded", res
        assert store.load()["data"][SAMPLE_KEY]["_savedAt"] == 999
    print("PASS older seq never overwrites newer save")


def test_close_flush_cached_without_evaluate_js():
    # Regression (ClockTime 2.0.0): on_closing called evaluate_js,
    # deadlocking the WebView2 GUI thread so X never closed the window.
    src = open(os.path.join(ROOT, "desktop", "main.py"), encoding="utf-8").read()
    assert ".evaluate_js(" not in src
    assert "api.flush_cached()" in src
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    assert "seq:mySeq" in html and "נשמר לקובץ ✓" in html
    assert "__ctHydrate" in html and "__ctPersist" in html
    assert "DESKTOP_SAVE_URL" not in html and "/__" not in html.split("__ctPersist")[0][-200:]
    with tempfile.TemporaryDirectory() as d:
        store = main.SaveStore(os.path.join(d, "saves"))
        api = main.Api(store)
        assert api.flush_cached()["reason"] == "nothing-cached"
        assert api.save_save(payload(REAL_DATA, seq=1))["ok"]
        assert api.flush_cached()["ok"]
        assert store.load()["data"] == REAL_DATA
    print("PASS close flush_cached, no evaluate_js, immediate seq saves")


def test_embedded_document():
    html = main.build_embedded_html(ROOT)
    assert "/*__CT_DESKTOP__*/true" in html
    assert 'rel="manifest"' not in html
    assert "apple-touch-icon" not in html
    assert "data:image/svg+xml;base64," in html
    assert "127.0.0.1" not in html and "localhost" not in html
    assert "https://shaharworlds.win/" in html
    assert not re.search(r'<script[^>]+src=', html)
    assert not re.search(r'<link[^>]+rel="stylesheet"[^>]+href="(?!https://)', html)
    assert 'src="music.mp3"' not in html
    assert ".jsdos-container" in html  # js-dos.css inlined
    assert "btn-signin" in html
    print("PASS embedded document: single file, no server/port")


def test_no_server_in_desktop():
    src = open(os.path.join(ROOT, "desktop", "main.py"), encoding="utf-8").read()
    for banned in ["http.server", "socketserver", "TCPServer", "serve_forever"]:
        assert banned not in src, banned
    assert "html=html" in src and "js_api" in src and "private_mode=False" in src
    assert "APPDATA" in src and "empty-over-existing" in src
    print("PASS desktop has no server/port")


def test_build_bat():
    data = open(os.path.join(ROOT, "build.bat"), "rb").read()
    assert b"\r\n" in data and data.replace(b"\r\n", b"").find(b"\n") == -1, "CRLF only"
    text = data.decode("utf-8")
    for needle in ["--onefile", "--version-file", "--only-binary", "errorlevel", "pause",
                   "tools\\make_icons.py", "dist\\LegacyOS.exe", "הצליח"]:
        assert needle in text, needle
    vi = open(os.path.join(ROOT, "version_info.txt"), encoding="utf-8").read()
    for needle in ["FileDescription", "CompanyName", "Shahar Gabay / ShaharWorlds",
                   "FileVersion", "ProductVersion", "ProductName", "LegalCopyright", main.VERSION]:
        assert needle in vi, needle
    print("PASS build.bat CRLF/Hebrew/errorlevel + version_info")


def test_js_syntax():
    node = shutil.which("node")
    if not node:
        print("SKIP js syntax (node not found)")
        return
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    scripts = re.findall(r"<script([^>]*)>(.*?)</script>", html, flags=re.S)
    assert scripts
    with tempfile.TemporaryDirectory() as d:
        for i, (attrs, code) in enumerate(scripts):
            if not code.strip():
                continue
            ext = ".mjs" if "module" in attrs else ".js"
            path = os.path.join(d, f"s{i}{ext}")
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            r = subprocess.run([node, "--check", path], capture_output=True, text=True)
            assert r.returncode == 0, r.stderr
    print("PASS js syntax (node --check)")


if __name__ == "__main__":
    test_save_load_roundtrip()
    test_empty_never_overwrites()
    test_corrupt_recovers_from_backup()
    test_bad_payloads_rejected()
    test_real_payload_roundtrip()

    test_concurrent_saves_all_succeed()
    test_old_seq_never_overwrites_newer()
    test_close_flush_cached_without_evaluate_js()
    test_embedded_document()
    test_no_server_in_desktop()
    test_build_bat()
    test_js_syntax()
    print("ALL_DESKTOP_TESTS_PASS")
