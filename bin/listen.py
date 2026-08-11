#!/usr/bin/env python3
"""Receive problems from the Competitive Companion browser extension.

Codeforces sits behind Cloudflare's JavaScript challenge, so a plain HTTP
scraper is blocked. Competitive Companion runs inside your browser (which has
already cleared Cloudflare), parses the samples, and POSTs them here.

Usage:
    ./cf listen                     # runs until you press Ctrl-C
    # then open a Codeforces problem and click the green (+) in the extension.

One click writes:  problems/<id>/sol.py  +  samples/N.in N.out  +  custom/
Leave it running and click through a whole contest to fetch every problem.

Install the extension (one time):
    Chrome:  https://chromewebstore.google.com/detail/competitive-companion/cjnmckjndlpiamhfimnnjmnckgghkjbl
    Firefox: https://addons.mozilla.org/firefox/addon/competitive-companion/
Its default port list already includes 10043 (this listener) — no config needed.
"""
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 10043


def slugify(name):
    """'A. Watermelon' -> 'Watermelon';  'Two Buttons' -> 'Two-Buttons'."""
    name = re.sub(r"^\s*[A-Za-z0-9]+\.\s*", "", name or "")  # drop leading 'A. '
    return re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-")


def problem_id(url, name):
    """Directory name like 4A-Watermelon from the problem URL + name."""
    slug = slugify(name)
    for pat in (r"(?:contest|gym)/(\d+)/problem/([A-Za-z]\d*|\d+)",
                r"problemset/problem/(\d+)/([A-Za-z]\d*|\d+)"):
        m = re.search(pat, url or "")
        if m:
            code = f"{m.group(1)}{m.group(2).upper()}"
            return f"{code}-{slug}" if slug else code
    # Fallback for non-Codeforces sites: just the slugified name.
    return slug or "problem"


def save(payload):
    pid = problem_id(payload.get("url", ""), payload.get("name", ""))
    pdir = os.path.join(REPO, "problems", pid)
    sdir = os.path.join(pdir, "samples")
    os.makedirs(sdir, exist_ok=True)
    os.makedirs(os.path.join(pdir, "custom"), exist_ok=True)

    for f in os.listdir(sdir):
        os.remove(os.path.join(sdir, f))
    tests = payload.get("tests", [])
    for n, t in enumerate(tests, 1):
        with open(os.path.join(sdir, f"{n}.in"), "w") as f:
            f.write(t.get("input", ""))
        with open(os.path.join(sdir, f"{n}.out"), "w") as f:
            f.write(t.get("output", ""))

    sol = os.path.join(pdir, "sol.py")
    if not os.path.exists(sol):
        with open(os.path.join(REPO, "template", "sol.py")) as f:
            tmpl = f.read()
        with open(sol, "w") as f:
            f.write(tmpl)

    print(f"  ✓ {pid}: {len(tests)} sample(s)  ->  ./cf test {pid}", flush=True)
    return pid


class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        self.send_response(200)
        self._cors()
        self.end_headers()
        try:
            save(json.loads(body))
        except Exception as e:  # noqa: BLE001
            print(f"  ! could not parse payload: {e}", file=sys.stderr)

    def do_OPTIONS(self):  # CORS preflight some browsers send before POST
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_GET(self):  # friendly reply if you open the port in a browser
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"cf listener is running. Open a Codeforces problem "
                         b"and click the green (+) in Competitive Companion.\n")

    def log_message(self, *_):  # silence default request logging
        pass


def main():
    try:
        server = HTTPServer(("127.0.0.1", PORT), Handler)
    except OSError as e:
        sys.exit(f"Could not bind port {PORT}: {e}\n"
                 "Another listener may already be running.")
    print(f"Listening on http://127.0.0.1:{PORT} — open a Codeforces problem and")
    print("click the green (+) in Competitive Companion. Ctrl-C to stop.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
