"""Performance and security measurements.

Performance is measured against the hardened server on port 8094.
Security is measured twice: once against a plain `python3 -m http.server`
started on port 18095 from the same directory (the baseline that was in
service before), and once against the hardened server (port 8094).
"""
import json
import os
import statistics
import subprocess
import time
import urllib.request

HARD = "http://127.0.0.1:8094"
PLAIN = "http://127.0.0.1:18095"
ROOT = "/home/ubuntu/mangrove_v2/dashboard"

# ---------- performance ----------
def timed(url, n=7):
    out = []
    for _ in range(n):
        t0 = time.perf_counter()
        with urllib.request.urlopen(url, timeout=30) as r:
            data = r.read()
        out.append((time.perf_counter() - t0) * 1000)
    return statistics.median(out), len(data)

print("=== PERFORMANCE (median of 7 runs, hardened server) ===")
rows = []
for path in ["/", "/data.json", "/prov_overlays.json",
             "/assets/sumatra_health_overlay.png",
             "/assets/sumatra_extent_overlay.png",
             "/assets/provinsi_sumatera.geojson"]:
    ms, size = timed(HARD + path)
    rows.append((path, ms, size))
    print(f"{path:42s} {ms:8.1f} ms  {size:10,d} B")

total = sum(r[2] for r in rows)
print(f"total payload: {total:,d} B")
print(f"TTFB/index: {rows[0][1]:.1f} ms")

# compressed index size
req = urllib.request.Request(HARD + "/", headers={"Accept-Encoding": "gzip"})
with urllib.request.urlopen(req, timeout=30) as r:
    gz = len(r.read())
print(f"index gzip: {gz:,d} B ({100*gz/rows[0][2]:.1f}% of raw)")

# ---------- security ----------
def probe(base, path, method="GET"):
    try:
        req = urllib.request.Request(base + path, method=method)
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, len(r.read()), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, 0, dict(e.headers)
    except Exception as e:
        return -1, 0, {"error": repr(e)}


import urllib.error

plain = subprocess.Popen(
    ["python3", "-m", "http.server", "18095", "--bind", "127.0.0.1"],
    cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(2)

SEC_PATHS = ["/.git/config", "/.git/HEAD", "/data/", "/data.json", "/README.md",
             "/tests/", "/serve.py"]
print("\n=== SECURITY: baseline (python http.server) vs hardened ===")
before, after = {}, {}
for p in SEC_PATHS:
    before[p] = probe(PLAIN, p)[0]
    after[p] = probe(HARD, p)[0]
    print(f"{p:18s} baseline={before[p]:>4}  hardened={after[p]:>4}")

h = probe(HARD, "/")[2]
hdr_names = {k.lower(): v for k, v in h.items()}
SEC_HEADERS = ["x-content-type-options", "x-frame-options", "referrer-policy",
               "content-security-policy", "strict-transport-security"]
print("\nsecurity headers on hardened server:")
for s in SEC_HEADERS:
    print(f"  {s:32s} {'present' if s in hdr_names else 'MISSING'}")

print("\nmethod handling:")
for m in ("GET", "HEAD", "POST", "TRACE"):
    print(f"  {m:5s} -> {probe(HARD, '/', m)[0]}")

plain.terminate()
print("\nbaseline server stopped")
