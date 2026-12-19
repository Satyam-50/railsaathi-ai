"""Local, same-origin server for the static Next export and the Lambda handler."""
import sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl
from backend.handlers.api import handler

STATIC = Path(__file__).resolve().parent / "frontend" / "out"


class Server(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def handle(self):
        # Navigation can cancel a pending weather response on Windows (10053).
        # Only suppress a disconnected peer. Other request errors must surface.
        try:
            super().handle()
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            self.close_connection = True

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "base-uri 'none'; frame-ancestors 'none'; object-src 'none'; form-action 'self'")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404)

    def log_request(self, code="-", size="-"):
        # Journey paths include private capability IDs.
        self.log_message("%s %s", self.command, code)

    def log_message(self, fmt, *args):
        # pythonw has no standard streams. Do not log any request material there.
        if sys.stderr is not None:
            super().log_message(fmt, *args)

    def do_GET(self):
        if self.path.startswith("/api/"):
            return self.api()
        super().do_GET()

    def do_POST(self):
        if not self.path.startswith("/api/"):
            return self.send_error(404)
        self.api()

    def api(self):
        path = urlsplit(self.path)
        # Only the local UI may spend provider quota or access private trip data.
        port = self.server.server_port
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if port == 80:
            hosts.update(("127.0.0.1", "localhost"))
        host = self.headers.get("Host", "").lower()
        origins = self.headers.get_all("Origin", [])
        if (len(self.headers.get_all("Host", [])) != 1 or host not in hosts
                or (origins and origins != ["http://" + host])
                or self.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site")):
            return self.send_error(403)
        if self.headers.get("Transfer-Encoding") or len(self.headers.get_all("Content-Length", [])) > 1:
            return self.send_error(400)
        try:
            size = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return self.send_error(400)
        if not 0 <= size <= 16384:
            return self.send_error(413)
        if self.command == "POST" and self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        response = handler(dict(path=path.path, httpMethod=self.command,
                                queryStringParameters=dict(parse_qsl(path.query)),
                                headers=dict(self.headers),
                                body=self.rfile.read(size).decode("utf8", "replace")))
        data = response["body"].encode()
        self.send_response(response["statusCode"])
        for k, v in response["headers"].items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    if not (STATIC / "index.html").is_file():
        sys.exit("Build frontend first with npm run build in frontend/")
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    with ThreadingHTTPServer(("127.0.0.1", port), Server) as server:
        print(f"RailSaathi http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()
