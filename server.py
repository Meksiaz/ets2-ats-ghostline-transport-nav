#!/usr/bin/env python3
"""Serve Ghostline Truck Nav on your LAN and proxy the local telemetry API."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import argparse
import json
import os
import socket


class Handler(SimpleHTTPRequestHandler):
    telemetry_host = "127.0.0.1"
    telemetry_port = 25555

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/api/ets2/telemetry", "/api/ats/telemetry"):
            self.proxy_telemetry(path)
            return
        if path == "/health":
            body = json.dumps({"ok": True, "service": "ghostline-nav-bridge"}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()

    def proxy_telemetry(self, path):
        target = f"http://{self.telemetry_host}:{self.telemetry_port}{path}"
        try:
            with urlopen(Request(target, headers={"Accept": "application/json"}), timeout=3) as response:
                body = response.read(2_000_000)
                self.send_response(response.status)
                self.send_header("Content-Type", response.headers.get("Content-Type", "application/json"))
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        except HTTPError as exc:
            self.send_error(exc.code, "Telemetry server returned an error")
        except (URLError, TimeoutError, socket.timeout, OSError):
            body = json.dumps({"error": "Telemetry server unavailable"}).encode()
            self.send_response(503)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, fmt, *args):
        # Keep normal request logging useful without exposing request bodies.
        super().log_message(fmt, *args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="0.0.0.0", help="Listen address (default: all network interfaces)")
    parser.add_argument("--port", type=int, default=8080, help="Web app port (default: 8080)")
    parser.add_argument("--telemetry-host", default="127.0.0.1", help="Telemetry server host on the gaming PC")
    parser.add_argument("--telemetry-port", type=int, default=25555, help="Telemetry server port (default: 25555)")
    args = parser.parse_args()
    Handler.telemetry_host = args.telemetry_host
    Handler.telemetry_port = args.telemetry_port
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.daemon_threads = True
    print(f"Truck Nav is running at http://<gaming-PC-LAN-IP>:{args.port}/")
    print(f"Proxying game telemetry to http://{args.telemetry_host}:{args.telemetry_port}/api/<ets2|ats>/telemetry")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Truck Nav.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
