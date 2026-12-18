"""Start RailSaathi locally, verify the API, then open the browser."""
import argparse
import getpass
import json
import os
import errno
import socket
import sys
import threading
import webbrowser
from http.server import ThreadingHTTPServer
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from serve import STATIC, Server
from backend.providers import feeds


class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def probe(base):
    http = build_opener(ProxyHandler({}), LocalOnly())
    with http.open(base + "/", timeout=4) as response:
        if b"RailSaathi" not in response.read(1_000_000):
            raise ValueError("Unexpected homepage")
    with http.open(base + "/api/health", timeout=4) as response:
        if json.load(response).get("ok") is not True:
            raise ValueError("Unexpected health check")
    event = json.loads((STATIC.parents[1] / "infrastructure/event.json").read_text(encoding="utf8"))
    request = Request(base + event["path"], event["body"].encode(), event["headers"])
    with http.open(request, timeout=4) as response:
        result = json.load(response)
        if result.get("margin") != -15 or result.get("risk") != "High risk":
            raise ValueError("Unexpected simulation response")


def local_environment():
    feeds.set_session_key(None)
    for name in ("TABLE", "TOPIC", "BEDROCK_MODEL", "MONITOR_TOKEN", "RAIL_URL", "RAIL_TOKEN", "RAIL_PROVIDER", "RAILRADAR_API_KEY", "RAIL_SECRET_ARN", "RAIL_PARAMETER", "MONITOR_PARAMETER"):
        os.environ.pop(name, None)


class DesktopServer(ThreadingHTTPServer):
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def listen(port):
    try:
        return DesktopServer(("127.0.0.1", port), Server)
    except OSError as exc:
        code = getattr(exc, "winerror", None) or exc.errno
        if not port or code not in {errno.EADDRINUSE, errno.EACCES, 10013, 10048}:
            raise
        # Ask the OS to reserve a free port atomically. Never send data to an unknown listener.
        print(f"Port {port} unavailable ({code}). Selecting a free local port.", flush=True)
        return DesktopServer(("127.0.0.1", 0), Server)


def connect_railradar():
    """An explicit, local opt-in. Never persist or print the provider key."""
    from backend.services.planner import search
    if not sys.stdin.isatty():
        sys.exit("Use a private interactive terminal for --live.")
    token = getpass.getpass("RailRadar API key (hidden, this session only): ").strip()
    if not token or not token.isascii() or not token.isprintable():
        sys.exit("No usable key. Start without --live to use the timetable.")
    os.environ["RAIL_PROVIDER"] = "railradar"
    feeds.set_session_key(token)
    del token
    try:
        hits = search("12074", "en")
        if not any(hit["number"] == "12074" for hit in hits):
            raise ConnectionError
    except feeds.RailAccessError as err:
        local_environment()
        sys.exit(str(err))
    except ConnectionError:
        local_environment()
        sys.exit("RailRadar lookup failed. Check key, network and quota. Start without --live for offline planning.")
    print("RailRadar search verified. Track either train individually. Live transfer risk needs two observed trains.")


def run(open_browser=True, port=8080, check=False, live=False):
    if not (STATIC / "index.html").is_file():
        sys.exit("Build the frontend first or run Start-RailSaathi.cmd.")
    local_environment()
    if live:
        connect_railradar()
    with listen(port) as server:
        base = f"http://127.0.0.1:{server.server_port}"
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        print("Local RailSaathi server listening at", base, flush=True)
        try:
            try:
                probe(base)
            except OSError as err:
                if getattr(getattr(err, "reason", err), "winerror", None) != 10013:
                    raise
                print("Windows denied this process's loopback connection (10013). "
                      "Try the printed URL in a desktop browser. Keep Windows security enabled.")
                if check:
                    sys.exit(1)
            else:
                print("Homepage, health check and simulated transfer verified at", base, flush=True)
                if check:
                    return
                if open_browser and not webbrowser.open(base):
                    print("Open the verified URL above in your browser.")
            print("Leave this terminal open. Press Ctrl+C to stop.", flush=True)
            while worker.is_alive():
                worker.join(1)
        except KeyboardInterrupt:
            print("Stopping RailSaathi.")
        finally:
            server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Privately connect a RailRadar key for this session")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--check", action="store_true", help="Probe over real HTTP and exit")
    parser.add_argument("--port", type=int, default=8080, help="Preferred port, 0 for automatic selection")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Choose a port between 0 and 65535.")
    run(not args.no_browser, args.port, args.check, args.live)
