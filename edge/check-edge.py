"""Run against an already-started local staging nginx with its temporary CA."""
import http.client
import socket
import ssl
import sys
from pathlib import Path

stage = Path(sys.argv[1])
ctx = ssl.create_default_context(cafile=str(stage / "cert.pem"))


def request(host, path="/", *, tls=True, method="GET", headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", 18443 if tls else 18480, timeout=5)
    if tls:
        sock = socket.create_connection((conn.host, conn.port), timeout=5)
        conn.sock = ctx.wrap_socket(sock, server_hostname=host)
    conn.request(method, path, headers={"Host": host, **(headers or {})})
    response = conn.getresponse()
    result = response.status, response.headers, response.read()
    conn.close()
    return result


for method in ("GET", "POST"):
    for path in ("/", "/login/?next=%2F", "/accounts/login/"):
        status, headers, body = request("img.evanescent.cool", path, tls=False, method=method)
        assert status == 308 and headers["Location"] == "https://img.evanescent.cool" + path
        assert b"<form" not in body.lower()
assert request("unknown.invalid", tls=False)[0] == 404
for host in ("evanescent.cool", "www.evanescent.cool"):
    for path, expected in (("/", 200), ("/missing-fixture", 404)):
        status, headers, _ = request(host, path)
        assert status == expected and headers["Server"] == "nginx"
        assert headers["Strict-Transport-Security"] == "max-age=86400"
        assert headers["X-Frame-Options"] == "DENY"
        assert headers["X-Content-Type-Options"] == "nosniff"
        assert headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
        assert "Content-Security-Policy" not in headers
        csp = headers["Content-Security-Policy-Report-Only"].split("; ")
        assert "frame-src https://medal.tv" in csp and "media-src 'self'" in csp
status, headers, body = request("evanescent.cool", "/music/hold-me-v2.m4a",
                               headers={"Range": "bytes=0-15"})
assert status == 206 and len(body) == 16 and headers["Content-Type"] == "audio/mp4"
assert request("blog.evanescent.cool", "/static/site.css")[0] == 200
print("Passed local HTTP redirects, TLS vhosts, header inheritance, audio range and app static checks.")
