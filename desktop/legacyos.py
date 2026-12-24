"""LegacyOS desktop - offline-first, self-diagnosing.

Serves the bundled web app on 127.0.0.1 in a pywebview window.
Never shows a blank window: storage folder is versioned (escapes a
corrupted WebView2/SW cache from older builds), the local server is
self-tested before the window opens, everything is logged to
desktop.log, and any failure shows a Hebrew error page in the window
itself instead of white emptiness.
"""
import functools
import html as html_lib
import http.server
import os
import sys
import threading
import time
import urllib.request

import webview

APP_TITLE = "LegacyOS"
APP_VERSION = "v2"
PREFERRED_PORT = 8781
LIVE_URL = ""  # fill after Vercel deploy; empty = explain, never guess
MARKER = 'LEGACY_OS'

SW_CLEANUP = (
    b"self.addEventListener('install',function(){self.skipWaiting();});"
    b"self.addEventListener('activate',function(e){e.waitUntil("
    b"caches.keys().then(function(ks){return Promise.all("
    b"ks.map(function(k){return caches.delete(k);}));})"
    b".then(function(){return self.registration.unregister();})"
    b".then(function(){return self.clients.matchAll();})"
    b".then(function(cs){cs.forEach(function(c){c.navigate(c.url);});})"
    b");});"
)

STORAGE = os.path.join(os.path.expanduser("~"), ".legacyos-desktop-" + APP_VERSION)
LOG_PATHS = []


def log(msg):
    line = "%s %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    for path in LOG_PATHS:
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass


def setup_logging():
    try:
        os.makedirs(STORAGE, exist_ok=True)
    except OSError:
        pass
    LOG_PATHS.append(os.path.join(STORAGE, "desktop.log"))
    if getattr(sys, "frozen", False):
        LOG_PATHS.append(os.path.join(
            os.path.dirname(os.path.abspath(sys.executable)), "desktop.log"))
    log("=== start %s frozen=%s python=%s" % (APP_TITLE, getattr(sys, "frozen", False), sys.version.split()[0]))


def web_root():
    if getattr(sys, "frozen", False):
        return os.path.join(getattr(sys, "_MEIPASS", ""), "web")
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        ".html": "text/html; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".mjs": "text/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".webmanifest": "application/manifest+json; charset=utf-8",
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".ico": "image/x-icon",
        ".txt": "text/plain; charset=utf-8",
        ".md": "text/plain; charset=utf-8",
        "": "application/octet-stream",
    }

    def do_GET(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        if path.startswith("/api/"):
            body = (b'{"error":"desktop_no_api","code":"desktop_no_api",'
                    b'"message":"Desktop build has no /api server; use demo mode or the live site."}')
            self.send_response(404)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if path in ("/sw.js", "sw.js"):
            self.send_response(200)
            self.send_header("Content-Type", "text/javascript; charset=utf-8")
            self.send_header("Content-Length", str(len(SW_CLEANUP)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(SW_CLEANUP)
            return
        if path in ("", "/"):
            self.path = "/index.html"
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        log("http " + (fmt % args))


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def start_server(root):
    handler = functools.partial(Handler, directory=root)
    last_error = None
    for port in range(PREFERRED_PORT, PREFERRED_PORT + 20):
        try:
            server = Server(("127.0.0.1", port), handler)
            break
        except OSError as e:
            last_error = e
            log("port %d busy: %r" % (port, e))
    else:
        raise last_error
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]


def self_test(port):
    url = "http://localhost:%d/index.html" % port
    last = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=3) as resp:
                body = resp.read().decode("utf-8", "replace")
            ok = resp.status == 200 and MARKER in body
            log("self-test attempt %d: status=%s bytes=%d marker=%s" % (attempt, resp.status, len(body), MARKER in body))
            if ok:
                return True, "ok"
            last = "status=%s marker missing" % resp.status
        except Exception as e:
            last = repr(e)
            log("self-test attempt %d failed: %r" % (attempt, e))
        time.sleep(0.4)
    return False, last


def error_html(problem, root):
    return """<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<title>LegacyOS</title><style>body{font-family:'Segoe UI',sans-serif;background:#111827;color:#e5e7eb;
padding:40px;line-height:1.8}code{background:#1f2937;padding:2px 8px;border-radius:6px;direction:ltr;
display:inline-block}a{color:#60a5fa}</style></head><body>
<h1>משהו השתבש בטעינת האפליקציה</h1>
<p>החלון לא ריק בכוונה: האפליקציה המקומית לא עלתה. פרטים:</p>
<p><code>%s</code></p>
<p>תיקיית קבצים: <code>%s</code></p>
<p>לוג לאבחון: <code>%s</code></p>
<p>הממשק והמשחקים שהוספת נשמרים במכשיר. טעינת האמולטור הראשונה ומשחק Bubble דורשים רשת; אחר כך האמולטור נשמר במטמון.</p>
<p>נסה לסגור ולפתוח שוב. אם חוזר, שלח את קובץ הלוג.</p>
</body></html>""" % (html_lib.escape(str(problem)), html_lib.escape(root),
                      html_lib.escape(LOG_PATHS[0] if LOG_PATHS else ""))


def main():
    setup_logging()
    root = web_root()
    index = os.path.join(root, "index.html")
    log("web_root=%s index_exists=%s" % (root, os.path.isfile(index)))
    try:
        log("root listing: %s" % sorted(os.listdir(root))[:30])
    except OSError as e:
        log("root listing failed: %r" % e)

    server = None
    window_kwargs = {}
    problem = None
    if os.path.isfile(index):
        try:
            server, port = start_server(root)
            ok, detail = self_test(port)
            if ok:
                window_kwargs["url"] = "http://localhost:%d/index.html" % port
                log("serving on port %d" % port)
            else:
                problem = "local server self-test failed: " + str(detail)
        except Exception as e:
            problem = "local server failed: %r" % e
            log(problem)
        if problem:
            # Fallback: load the bundled HTML directly, never blank.
            try:
                with open(index, encoding="utf-8") as f:
                    window_kwargs = {"html": f.read()}
                log("fallback: direct html load")
                problem = None
            except OSError as e:
                problem = "%s; direct html failed: %r" % (problem, e)
    else:
        problem = "bundled index.html missing"

    if problem:
        log("showing error page: " + problem)
        window_kwargs = {"html": error_html(problem, root)}

    webview.create_window(APP_TITLE, width=1080, height=880,
                          min_size=(640, 600), **window_kwargs)
    log("storage=%s" % STORAGE)
    try:
        webview.start(private_mode=False, storage_path=STORAGE)
    except TypeError:
        webview.start()
    except Exception as e:
        log("webview.start failed: %r" % e)
        raise
    if server is not None:
        server.shutdown()


if __name__ == "__main__":
    main()
