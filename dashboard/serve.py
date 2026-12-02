#!/usr/bin/env python3
"""Hardened static file server for the mangrove dashboard.

Replaces `python3 -m http.server`, which exposes the repository metadata
(.git/), directory listings and uncompressed assets.

Behaviour:
  - dotfiles and dot-directories are never served (404)
  - directories without index.html return 404 instead of a listing
  - text assets are gzip-compressed when the client accepts it
  - baseline security headers are attached to every response
  - only GET/HEAD are allowed
"""
import gzip
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
BLOCKED_EXT = {".py", ".md", ".sh", ".txt", ".log", ".yml", ".yaml", ".env",
               ".pyc", ".bak", ".swp"}
COMPRESSIBLE = {".html", ".json", ".geojson", ".js", ".css", ".svg"}
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": (
        "default-src 'self'; "
        "img-src 'self' data: https://server.arcgisonline.com https://*.basemaps.cartocdn.com https://*.tile.openstreetmap.org; "
        "style-src 'self' 'unsafe-inline' https://unpkg.com https://fonts.googleapis.com; "
        "script-src 'self' 'unsafe-inline' https://unpkg.com; "
        "connect-src 'self'; "
        "font-src 'self' data: https://fonts.gstatic.com"
    ),
}
CACHE = {
    ".png": "public, max-age=604800",
    ".jpg": "public, max-age=604800",
    ".geojson": "public, max-age=3600",
    ".json": "public, max-age=300",
    ".html": "no-cache",
}


class Handler(BaseHTTPRequestHandler):
    server_version = "mangrove-static/1.0"
    sys_version = ""

    def log_message(self, fmt, *args):  # keep the journald log quiet
        pass

    def _resolve(self):
        path = self.path.split("?")[0].split("#")[0]
        path = os.path.normpath(os.path.join(ROOT, path.lstrip("/")))
        if not path.startswith(ROOT):
            return None
        rel = os.path.relpath(path, ROOT)
        if rel != "." and any(part.startswith(".") for part in rel.split(os.sep)):
            return None
        if os.path.isdir(path):
            index = os.path.join(path, "index.html")
            if os.path.isfile(index):
                return index
            return None
        if not os.path.isfile(path):
            return None
        if os.path.splitext(path)[1].lower() in BLOCKED_EXT:
            return None
        return path

    def _send(self, body, status=200, ctype="text/plain; charset=utf-8", extra=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in SECURITY_HEADERS.items():
            self.send_header(k, v)
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _serve(self):
        if self.command not in ("GET", "HEAD"):
            self._send(b"405 method not allowed\n", 405, extra={"Allow": "GET, HEAD"})
            return
        target = self._resolve()
        if target is None:
            self._send(b"404 not found\n", 404)
            return
        ext = os.path.splitext(target)[1].lower()
        ctype = mimetypes.guess_type(target)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ext in (".json", ".geojson"):
            ctype += "; charset=utf-8"
        with open(target, "rb") as fh:
            body = fh.read()
        extra = {"Cache-Control": CACHE.get(ext, "public, max-age=600")}
        if ext in COMPRESSIBLE and "gzip" in self.headers.get("Accept-Encoding", ""):
            body = gzip.compress(body, 6)
            extra["Content-Encoding"] = "gzip"
            extra["Vary"] = "Accept-Encoding"
        self._send(body, 200, ctype, extra)

    do_GET = _serve
    do_HEAD = _serve


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8094
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
