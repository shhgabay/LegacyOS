r"""LegacyOS desktop 2.1.0 - single-file EXE, fully embedded app.

No local server, no port, no wait/refresh, works offline.
The whole web app (index.html: CSS/JS inline) is embedded in the EXE,
transformed in memory into ONE self-contained HTML document and handed
to pywebview as html=. Saves go through a js_api bridge to a real file:
%APPDATA%\LegacyOS\saves\save.json (atomic write + backup).
"""
import base64
import json
import os
import re
import sys
import threading
import time
import traceback
import webbrowser

VERSION = "2.1.0"
APP_NAME = "LegacyOS"
SAVE_KEY = "legacyos-v10"
LEGACY_SAVE_FILES = ()
MAX_SAVE_BYTES = 5 * 1024 * 1024
ALLOWED_EXTERNAL = ('https://shaharworlds.win/',)


def app_data_dir():
    base = os.environ.get("APPDATA")
    if base:
        return os.path.join(base, APP_NAME)
    return os.path.join(os.path.expanduser("~"), ".local", "share", APP_NAME)


def resource_root():
    return getattr(sys, "_MEIPASS", None) or os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))


def log(message):
    try:
        log_dir = os.path.join(app_data_dir(), "logs")
        os.makedirs(log_dir, exist_ok=True)
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(os.path.join(log_dir, "legacyos.log"), "a", encoding="utf-8") as f:
            f.write(f"[{stamp}] v{VERSION} {message}\n")
    except Exception:
        pass


def _is_empty_data(data):
    if not isinstance(data, dict) or not data:
        return True
    return all(v in (None, "", [], {}) for v in data.values())


class SaveStore:
    """Durable save file: atomic writes, backup, empty-save guard."""

    def __init__(self, save_dir):
        self.save_dir = save_dir
        self.path = os.path.join(save_dir, "save.json")
        self.backup_path = self.path + ".bak"
        # pywebview runs each js_api call on its own thread, and the page
        # saves immediately on every action. Without this lock concurrent
        # saves collide on the same tmp file: one os.replace wins, the
        # rest fail with ENOENT and the page shows a save failure
        # (Shahar, EretzIr 2.0.1).
        self._lock = threading.Lock()
        self._last_seq = 0

    def _read_json(self, path):
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
            raise ValueError("bad save shape")
        return payload

    def load(self):
        with self._lock:
            return self._load_locked()

    def _load_legacy_locked(self):
        """Migrate an old-format save file (raw store JSON) if present.

        The old file is kept untouched; the next save writes save.json.
        """
        for name in LEGACY_SAVE_FILES:
            path = os.path.join(self.save_dir, name)
            if not os.path.exists(path):
                continue
            try:
                with open(path, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                if isinstance(raw, dict) and raw:
                    log("migrating legacy save file " + name)
                    return {"ok": True, "data": {SAVE_KEY: raw},
                            "recovered": False, "migrated": True}
            except Exception as exc:
                log(f"legacy save {name} unreadable ({exc}); keeping it")
        return None

    def _load_locked(self):
        os.makedirs(self.save_dir, exist_ok=True)
        if not os.path.exists(self.path):
            legacy = self._load_legacy_locked()
            if legacy is not None:
                return legacy
            return {"ok": True, "data": {}, "recovered": False}
        try:
            return {"ok": True, "data": self._read_json(self.path)["data"], "recovered": False}
        except Exception as exc:
            log(f"save corrupted ({exc}); keeping it, trying backup")
            try:
                aside = self.path + ".corrupt-" + time.strftime("%Y%m%d-%H%M%S")
                if not os.path.exists(aside):
                    with open(self.path, "rb") as s, open(aside, "wb") as d:
                        d.write(s.read())
            except Exception:
                pass
            try:
                data = self._read_json(self.backup_path)["data"]
                log("recovered save from backup")
                return {"ok": True, "data": data, "recovered": True}
            except Exception:
                legacy = self._load_legacy_locked()
                if legacy is not None:
                    return legacy
                log("no usable backup; starting empty (corrupted file kept)")
                return {"ok": True, "data": {}, "recovered": True}

    def save(self, payload_json):
        with self._lock:
            return self._save_locked(payload_json)

    def _save_locked(self, payload_json):
        tmp = None
        try:
            if not isinstance(payload_json, str) or len(payload_json) > MAX_SAVE_BYTES:
                return {"ok": False, "reason": "too-large"}
            payload = json.loads(payload_json)
            if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
                return {"ok": False, "reason": "bad-shape"}
            seq = payload.get("seq")
            if isinstance(seq, int) and seq <= self._last_seq:
                # A newer snapshot already reached the file; an older
                # in-flight save must never overwrite it.
                return {"ok": True, "reason": "superseded", "seq": seq}
            os.makedirs(self.save_dir, exist_ok=True)
            if _is_empty_data(payload["data"]) and os.path.exists(self.path):
                try:
                    if not _is_empty_data(self._read_json(self.path)["data"]):
                        log("rejected empty save over existing save")
                        return {"ok": False, "reason": "empty-over-existing"}
                except Exception:
                    pass
            payload["version"] = VERSION
            payload["savedAt"] = int(time.time() * 1000)
            text = json.dumps(payload, ensure_ascii=False)
            if os.path.exists(self.path):
                try:
                    self._read_json(self.path)
                    with open(self.path, "rb") as s, open(self.backup_path, "wb") as d:
                        d.write(s.read())
                except Exception:
                    pass
            tmp = "%s.%d.%d.tmp" % (self.path, os.getpid(), threading.get_ident())
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(text); f.flush(); os.fsync(f.fileno())
            os.replace(tmp, self.path)
            tmp = None
            if isinstance(seq, int):
                self._last_seq = seq
            return {"ok": True, "savedAt": payload["savedAt"], "seq": seq}
        except Exception as exc:
            log(f"save failed: {exc}")
            return {"ok": False, "reason": "error", "error": str(exc)}
        finally:
            if tmp:
                try:
                    os.remove(tmp)
                except OSError:
                    pass


def build_embedded_html(root=None):
    """ONE self-contained HTML document from index.html (no server/port/SW)."""
    root = root or resource_root()
    with open(os.path.join(root, "index.html"), encoding="utf-8") as f:
        html = f.read()
    html = re.sub(r'<link rel="manifest"[^>]*>\n?', "", html)
    html = re.sub(r'<link rel="apple-touch-icon"[^>]*>\n?', "", html)
    # Inline any local stylesheet so the document needs no sibling files.
    def _inline_css(m):
        path = os.path.join(root, m.group(1))
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return "<style>\n" + f.read() + "\n</style>"
        return ""
    html = re.sub(r'<link rel="stylesheet" href="([^"h][^"]*\.css)">', _inline_css, html)
    icon = os.path.join(root, "icon.svg")
    if os.path.exists(icon):
        with open(icon, "rb") as f:
            uri = "data:image/svg+xml;base64," + base64.b64encode(f.read()).decode("ascii")
        html = re.sub(r'<link rel="icon"[^>]*>',
                      f'<link rel="icon" href="{uri}" type="image/svg+xml">', html)
    else:
        html = re.sub(r'<link rel="icon"[^>]*>\n?', "", html)
    # Background music file is web-only; the desktop synth fallback plays.
    html = html.replace(' src="music.mp3"', "")
    if "/*__CT_DESKTOP__*/false" not in html:
        raise ValueError("desktop flag placeholder missing in index.html")
    return html.replace("/*__CT_DESKTOP__*/false", "/*__CT_DESKTOP__*/true")


class Api:
    """js_api bridge: window.pywebview.api"""

    def __init__(self, store):
        self._store = store
        self._last_payload = None
        self._last_seq = 0
        self._cache_lock = threading.Lock()

    def load_save(self):
        return self._store.load()

    def save_save(self, payload_json):
        if isinstance(payload_json, str):
            try:
                seq = json.loads(payload_json).get("seq")
            except Exception:
                seq = None
            with self._cache_lock:
                if not isinstance(seq, int) or seq >= self._last_seq:
                    self._last_payload = payload_json
                    if isinstance(seq, int):
                        self._last_seq = seq
        return self._store.save(payload_json)

    def flush_cached(self):
        """Final save on window close, in Python only.

        NEVER call evaluate_js from the closing event: on
        Windows/WebView2 it blocks the GUI thread waiting for a script
        result that can only arrive through that same thread, so the
        window deadlocks and never closes (ClockTime 2.0.0 bug Shahar
        hit on 2026-12-31). The page sends every snapshot through
        save_save as it happens, so the last one is already here.
        """
        if self._last_payload:
            return self._store.save(self._last_payload)
        return {"ok": True, "reason": "nothing-cached"}

    def open_external(self, url):
        if isinstance(url, str) and url.startswith(ALLOWED_EXTERNAL):
            webbrowser.open(url)
            return {"ok": True}
        return {"ok": False, "reason": "not-allowed"}

    def log_message(self, message):
        log("page: " + str(message)[:500])
        return {"ok": True}


def _show_fatal(message):
    log("FATAL: " + message)
    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                0, message + "\n\nLog: " + os.path.join(app_data_dir(), "logs", "legacyos.log"),
                "LegacyOS " + VERSION, 0x10)
            return
        except Exception:
            pass
    print(message, file=sys.stderr)


def main():
    log("starting")
    os.environ.setdefault("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS",
                          "--disable-features=WebContentsForceDark,AutoDarkMode")
    try:
        html = build_embedded_html()
    except Exception:
        _show_fatal("Failed to load embedded app.\n" + traceback.format_exc(limit=2))
        return 1
    store = SaveStore(os.path.join(app_data_dir(), "saves"))
    try:
        import webview
    except Exception:
        _show_fatal("pywebview missing. Rebuild with build.bat.")
        return 1
    api = Api(store)
    window = webview.create_window("LegacyOS — ארקייד DOS", html=html, js_api=api,
                                   width=1180, height=860, background_color="#000000")
    def on_closing():
        # Python-only final save. No evaluate_js here (deadlocks the
        # close on WebView2); returning None lets the window close.
        try:
            api.flush_cached()
        except Exception:
            pass
    try:
        window.events.closing += on_closing
    except Exception:
        pass
    storage = os.path.join(app_data_dir(), "webview")
    os.makedirs(storage, exist_ok=True)
    webview.start(private_mode=False, storage_path=storage)
    log("closed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
