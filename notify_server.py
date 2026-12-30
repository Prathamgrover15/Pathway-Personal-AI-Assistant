import json, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = open("secret.txt").read().strip()
FILE = "inbox.json"
inbox = []
if os.path.exists(FILE):
    with open(FILE, encoding="utf-8") as f:
        inbox = json.load(f)

def save():
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(inbox, f, ensure_ascii=False)

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/" + SECRET:
            self.send_response(403)
        else:
            size = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(size).decode("utf-8", "ignore")
            new = [p.strip() for p in body.split("###") if p.strip()]
            inbox.extend(new)
            del inbox[:-200]
            save()
            print("Received from:", [p.splitlines()[0] for p in new])
            self.send_response(200)
        self.end_headers()

def start():
    server = HTTPServer(("0.0.0.0", 8765), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()