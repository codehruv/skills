"""Harbor Boards, a made-up rental shop for trying out UX reviews. Run: python3 server.py"""
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
BOARDS = [
    {"id": 1, "name": "Heron 9'2\" longboard", "level": "Beginner", "price": 32},
    {"id": 2, "name": "Tern 7'0\" funboard", "level": "Improver", "price": 36},
    {"id": 3, "name": "Petrel 6'1\" shortboard", "level": "Advanced", "price": 41},
    {"id": 4, "name": "Gannet 10'6\" paddleboard", "level": "Beginner", "price": 45},
]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def record(self):
        with open(HERE / "requests.log", "a", encoding="utf-8") as log:
            log.write(f"{time.time():.2f} {self.command} {self.path}\n")

    def reply(self, body, kind="application/json", status=200):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.record()
        url = urlparse(self.path)
        if url.path == "/api/boards":
            wanted = parse_qs(url.query).get("q", [""])[0].lower()
            items = [b for b in BOARDS if wanted in (b["name"] + b["level"]).lower()]
            time.sleep(0.3)
            self.reply(json.dumps({"items": items, "total": len(items)}))
        elif url.path == "/":
            self.reply((HERE / "index.html").read_text(encoding="utf-8"), "text/html")
        else:
            self.reply("{}", status=404)

    def do_POST(self):
        self.record()
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.reply('{"ok": true}', status=201)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    print(f"Harbor Boards is at http://127.0.0.1:{server.server_port}", flush=True)
    server.serve_forever()
