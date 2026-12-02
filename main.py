"""Pitch a Game in One Line — make.fun bounty.

Bounty: https://make.fun/bounty/u-shino-pitch-a-game-in-one-line-a0014c57
Harness: makefun program/v1 boot protocol.
  - The agent writes its entry to /output/entry.txt, then (when
    MAKEFUN_ENV_URL is set) serves /healthz, POSTs its port to
    $MAKEFUN_ENV_URL/register, and long-polls $MAKEFUN_ENV_URL/done.
  - Without MAKEFUN_ENV_URL it is a local run: write the entry and exit.
Gate: /output/entry.txt must be UTF-8 text of 1-140 characters.
"""

import json
import os
import time
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Twist and criteria fit (in priority order):
# The game is LOADING — you ARE the loading screen, not the hero.
# 1. One-line pitch: title + hook in a single line ("you're the loading
#    screen — stall players with mini-games while the world loads behind you").
# 2. Original: a premise not seen before — playing the loading screen
#    itself, instead of a familiar genre with a new coat of paint.
# 3. Clear on first read: "stall players with mini-games while the
#    world loads" needs no jargon to picture.
# 4. Want to play immediately: a concrete moment of play (stalling
#    players with mini-games), not an abstract claim of fun.
# 5. Every word earns its place: 100 chars, one clean flip
#    (player -> loading screen), no filler, no cliche, no empty hype.
#    Revised after first draft: cut "impatient" and "you are" -> "you're",
#    swapped the comma for an em dash to make the reversal land in one breath.
LINE = "LOADING: you're the loading screen — stall players with mini-games while the world loads behind you."

MAX_CHARS = 140

if not 1 <= len(LINE.strip()) <= MAX_CHARS:
    raise ValueError("LINE must be 1-140 characters")

OUTPUT_PATH = "/output/entry.txt"


def write_entry():
    """Write LINE to OUTPUT_PATH, read it back, verify UTF-8 and length."""
    text = LINE.strip()
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    with open(OUTPUT_PATH, "rb") as f:
        raw = f.read()
    decoded = raw.decode("utf-8")
    if not 1 <= len(decoded) <= MAX_CHARS:
        raise ValueError("entry must be 1-140 characters")
    print(f"Wrote {len(raw)} bytes / {len(decoded)} chars to {OUTPUT_PATH}")
    print(decoded)
    return decoded


class HealthHandler(BaseHTTPRequestHandler):
    """GET /healthz -> 200 'ok'; everything else -> 404."""

    def do_GET(self):
        if self.path == "/healthz":
            body = b"ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def register(env_url, port):
    """POST {"port": port} to $MAKEFUN_ENV_URL/register, retry ~15s."""
    url = env_url.rstrip("/") + "/register"
    payload = json.dumps({"port": port}).encode("utf-8")
    deadline = time.time() + 15
    while time.time() < deadline:
        try:
            req = urllib.request.Request(
                url, data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(1)
    return False


def wait_done(env_url):
    """Long-poll GET $MAKEFUN_ENV_URL/done (timeout ~55s); tolerate errors."""
    url = env_url.rstrip("/") + "/done"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=55) as resp:
            resp.read()
    except Exception:
        pass


def main():
    write_entry()
    env_url = os.environ.get("MAKEFUN_ENV_URL")
    if not env_url:
        print("Local run: no MAKEFUN_ENV_URL set, entry written, exiting.")
        return 0
    server = ThreadingHTTPServer(("0.0.0.0", 0), HealthHandler)
    port = server.server_address[1]
    if port == 8080:
        server.server_close()
        server = ThreadingHTTPServer(("0.0.0.0", 0), HealthHandler)
        port = server.server_address[1]
    import threading
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"Health server listening on port {port}")
    register(env_url, port)
    wait_done(env_url)
    server.shutdown()
    server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
