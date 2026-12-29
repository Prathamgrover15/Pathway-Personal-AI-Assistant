import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = open("secret.txt").read().strip()
inbox = []

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/" + SECRET:
            self.send_response(403)
        else:
            size = int(self.headers.get("Content-Length", 0))
            inbox.append(self.rfile.read(size).decode("utf-8", "ignore"))
            del inbox[:-20]
            self.send_response(200)
        self.end_headers()

def start():
    server = HTTPServer(("0.0.0.0", 8765), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()