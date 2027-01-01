import json, os, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime
import json, os, re, threading, time

SECRET = open("secret.txt").read().strip()
FILE = "inbox.json"
inbox = []
if os.path.exists(FILE):
    with open(FILE, encoding="utf-8") as f:
        inbox = [m if isinstance(m, dict) else {"text": m, "time": time.time(), "read": False}
                 for m in json.load(f)]

def save():
    inbox[:] = [m for m in inbox if time.time() - m["time"] < 86400][-200:]
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(inbox, f, ensure_ascii=False)

def parse(p):
    when = time.time()
    m = re.match(r"T=(\d+-\d+-\d+)\s+(\d+)\s*:\s*(\d+)\s*", p)
    if m:
        date, hour, minute = m.groups()
        when = datetime.strptime(f"{date} {hour}:{minute}", "%Y-%m-%d %H:%M").timestamp()
        p = p[m.end():]
    return {"text": p, "time": when, "read": False}

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/" + SECRET:
            self.send_response(403)
        else:
            size = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(size).decode("utf-8", "ignore")
            for p in body.split("###"):
                if p.strip():
                    inbox.append(parse(p.strip()))
            save()
            self.send_response(200)
        self.end_headers()

def start():
    server = HTTPServer(("0.0.0.0", 8765), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()