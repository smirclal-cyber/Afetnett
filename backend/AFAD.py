"""Run with Python 3.11+. The preview is only available on this computer."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser

from app.afad import fetch


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") != self.server.address:
            return self.send_error(403)
        if self.path == "/":
            data = Path(__file__).with_name("AFETNET-AFAD.html").read_bytes()
            mime = "text/html; charset=utf-8"
        elif self.path == "/api/v1/earthquakes/afad":
            try:
                data = json.dumps(fetch()).encode()
            except (OSError, ValueError):
                return self.send_error(503)
            mime = "application/json"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Preview) as server:
        server.address = "127.0.0.1:" + str(server.server_port)
        url = "http://" + server.address + "/"
        print("AFETNET", url, "  |  Durdurmak için Ctrl+C", flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
