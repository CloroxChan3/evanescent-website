"""Run with python perf-test.py /path/to/nginx after building home/dist."""
import gzip
import subprocess
import sys
import tempfile
import threading
import time
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socket import socket

edge = Path(__file__).resolve().parent
dist = edge.parent / "home/dist"


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        if self.path == "/session":
            self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b"synthetic session")


def free_port():
    with socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def fetch(port, path, **headers):
    conn = HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        conn.request("GET", path, headers=headers)
        response = conn.getresponse()
        return response.status, response.headers, response.read()
    finally:
        conn.close()


with tempfile.TemporaryDirectory() as folder, ThreadingHTTPServer(("127.0.0.1", 0), App) as app:
    threading.Thread(target=app.serve_forever, daemon=True).start()
    home_port, app_port = free_port(), free_port()
    conf = Path(folder) / "nginx.conf"
    conf.write_text(f"""
daemon off;
master_process off;
pid {folder}/pid;
error_log stderr;
events {{}}
http {{
    access_log off;
    client_body_temp_path {folder}/body;
    proxy_temp_path {folder}/proxy;
    fastcgi_temp_path {folder}/fastcgi;
    scgi_temp_path {folder}/scgi;
    uwsgi_temp_path {folder}/uwsgi;
    types {{ text/html html; text/css css; application/javascript js; audio/mp4 m4a; }}
    include {edge}/perf-http.conf;
    server {{
        listen 127.0.0.1:{home_port};
        root {dist};
        include {edge}/perf-home.conf;
        location / {{ try_files $uri /index.html; }}
    }}
    server {{
        listen 127.0.0.1:{app_port};
        include {edge}/perf-app.conf;
        location / {{ proxy_pass http://127.0.0.1:{app.server_port}; }}
    }}
}}
""")
    command = [sys.argv[1], "-p", folder, "-c", str(conf)]
    subprocess.run(command + ["-t"], check=True)
    with subprocess.Popen(command) as nginx:
        try:
            for _ in range(100):
                try:
                    fetch(home_port, "/")
                    break
                except ConnectionRefusedError:
                    time.sleep(0.02)
            for asset in sorted((dist / "assets").glob("index-*")):
                status, headers, body = fetch(home_port, "/assets/" + asset.name, **{"Accept-Encoding": "gzip"})
                assert status == 200 and headers["Content-Encoding"] == "gzip"
                assert headers["Vary"] == "Accept-Encoding"
                assert headers["Cache-Control"] == "public, max-age=31536000, immutable"
                assert gzip.decompress(body) == asset.read_bytes()
                print(asset.name, asset.stat().st_size, "->", len(body), "bytes")
            for path in ("/", "/assets/index-AAAAAAAA.js", "/tab-icon-20261210.png"):
                assert fetch(home_port, path)[1]["Cache-Control"] == "no-cache"
            track = next((dist / "music").rglob("*.m4a"))
            status, headers, body = fetch(home_port, "/" + str(track.relative_to(dist)), Range="bytes=8-31", **{"Accept-Encoding": "gzip"})
            assert status == 206 and headers["Content-Range"] == f"bytes 8-31/{track.stat().st_size}"
            with track.open("rb") as source:
                source.seek(8)
                assert body == source.read(24)
            for path, policy in (("/session", "no-store"), ("/reset", "private, no-store")):
                status, headers, _ = fetch(app_port, path)
                assert status == 200 and headers.get_all("Cache-Control") == [policy]
            print("HTML, missing bundle fallback, stable icon, M4A byte range and private cache fixtures passed")
        finally:
            nginx.terminate()
            app.shutdown()
