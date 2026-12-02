"""Functional, performance and security checks against the live dashboard."""
import json
import ssl
import socket
import time
import urllib.request
import urllib.error

BASE = "https://mangrove.cvcahayarv.site"
PATHS = [
    "/", "/index.html", "/data.json", "/prov_overlays.json",
    "/data/sumatra_fcc2023_health.json", "/data/sumatra_mangrove_pmn_official.json",
    "/assets/sumatra_health_overlay.png", "/assets/sumatra_extent_overlay.png",
    "/assets/provinsi_sumatera.geojson", "/assets/hero.jpg", "/assets/banner.jpg",
    "/assets/prov_overlays/riau_health.png", "/assets/prov_overlays/jambi_extent.png",
]

print("== FUNCTIONAL: asset availability ==")
ok = 0
total_bytes = 0
for p in PATHS:
    t0 = time.perf_counter()
    try:
        req = urllib.request.Request(BASE + p, headers={"User-Agent": "capstone-test/1.0"})
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read()
            dt = (time.perf_counter() - t0) * 1000
            total_bytes += len(body)
            print(f"  {r.status}  {dt:7.1f} ms  {len(body):>9,} B  {p}")
            ok += 1
    except Exception as e:
        print(f"  ERR  {p}  {e}")

print(f"\nreachable: {ok}/{len(PATHS)}  total payload {total_bytes:,} bytes "
      f"({total_bytes/1024/1024:.2f} MB)")

print("\n== SECURITY ==")
# TLS
ctx = ssl.create_default_context()
with socket.create_connection(("mangrove.cvcahayarv.site", 443), timeout=15) as s:
    with ctx.wrap_socket(s, server_hostname="mangrove.cvcahayarv.site") as ss:
        print("  TLS:", ss.version(), "| cipher:", ss.cipher()[0])

req = urllib.request.Request(BASE + "/", headers={"User-Agent": "capstone-test/1.0"})
with urllib.request.urlopen(req, timeout=25) as r:
    h = dict(r.headers)
for k in ("Server", "Strict-Transport-Security", "X-Content-Type-Options",
          "X-Frame-Options", "Content-Security-Policy", "Referrer-Policy",
          "Content-Encoding", "Cache-Control"):
    print(f"  {k}: {h.get(k, '(absent)')}")

print("\n  -- plain HTTP redirect --")
try:
    req = urllib.request.Request("http://mangrove.cvcahayarv.site/",
                                 headers={"User-Agent": "capstone-test/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        print(f"  http:// -> {r.status} final={r.geturl()}")
except urllib.error.HTTPError as e:
    print(f"  http:// -> {e.code} location={e.headers.get('Location')}")
except Exception as e:
    print("  http:// ->", type(e).__name__, e)

print("\n  -- sensitive path exposure --")
for p in ("/.git/config", "/.env", "/data/", "/back up/", "/build_assets.py",
          "/data.json.bak", "/README.md"):
    try:
        req = urllib.request.Request(BASE + p, headers={"User-Agent": "capstone-test/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            print(f"  {r.status}  {p}  ({len(r.read())} B)  <-- EXPOSED")
    except urllib.error.HTTPError as e:
        print(f"  {e.code}  {p}")
    except Exception as e:
        print(f"  ERR  {p}  {type(e).__name__}")
