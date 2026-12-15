"""A fake web admin login page that logs every attempt.

Bots constantly crawl the web looking for admin panels (/admin, /wp-login.php,
/phpmyadmin) to try default passwords on. This server answers every path with a
convincing login page, records what was requested and what credentials were
typed, and always replies "invalid credentials".

Built only on Python's standard library, so there is very little code that could
itself be attacked.

Lesson: lessons/03-web-honeypot.md
"""
import html
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from event_log import log_event

PORT = int(os.environ.get("HTTP_PORT", "8080"))
MAX_BODY = 4096  # never read more than 4 KB from an attacker: protects our memory

PAGE = """<!DOCTYPE html>
<html><head><title>Router Admin - Login</title>
<style>body{{font-family:sans-serif;background:#eef1f4;display:grid;place-items:center;height:100vh;margin:0}}
form{{background:#fff;padding:32px;border-radius:8px;box-shadow:0 2px 12px #0002;width:300px}}
input{{display:block;width:100%;margin:8px 0 16px;padding:8px;box-sizing:border-box}}
.err{{color:#c00}}</style></head>
<body><form method="POST" action="/login">
<h2>Admin console</h2>{error}
<label>Username<input name="username" autocomplete="off"></label>
<label>Password<input name="password" type="password"></label>
<button>Sign in</button></form></body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "Apache/2.4.41 (Ubuntu)"  # pretend to be a common web server
    sys_version = ""

    def _ip(self):
        return self.client_address[0]

    def _send_page(self, error=""):
        body = PAGE.format(error=error).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        log_event("http", self._ip(), "request", method="GET", path=self.path[:300],
                  user_agent=self.headers.get("User-Agent", "")[:300])
        self._send_page()

    def do_POST(self):
        length = min(int(self.headers.get("Content-Length") or 0), MAX_BODY)
        raw = self.rfile.read(length).decode("utf-8", "replace")
        form = parse_qs(raw)
        log_event("http", self._ip(), "login_attempt", path=self.path[:300],
                  username=form.get("username", [""])[0][:200],
                  password=form.get("password", [""])[0][:200],
                  user_agent=self.headers.get("User-Agent", "")[:300], success=False)
        # html.escape is not strictly needed for a fixed string, but it is the habit
        # that prevents cross-site scripting whenever user input is echoed back.
        self._send_page(error=f'<p class="err">{html.escape("Invalid username or password")}</p>')

    def log_message(self, *args):
        pass  # silence the default access log; we write our own structured one


def main():
    print(f"[http] fake admin login listening on port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
