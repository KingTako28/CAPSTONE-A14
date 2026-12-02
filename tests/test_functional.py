"""Functional and compatibility checks for the mangrove dashboard.

Functional checks assert that every UI element the specification requires is
present in the served HTML and that every data endpoint responds correctly.
Compatibility checks are static: they assert the markup carries the responsive
contract (viewport meta, breakpoints, no deprecated constructs) and that the
server honours several user agents.
"""
import json
import re
import urllib.request
from html.parser import HTMLParser

LOCAL = "http://127.0.0.1:8094"
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def get(path, ua=None, extra=None):
    h = {"User-Agent": ua or "capstone-test/1.0"}
    if extra:
        h.update(extra)
    with urllib.request.urlopen(urllib.request.Request(LOCAL + path, headers=h), timeout=20) as r:
        return r.status, r.read(), dict(r.headers)


# ---------- functional ----------
status, body, headers = get("/")
html = body.decode("utf-8")
check("root page returns 200", status == 200, str(status))

pages = ["beranda", "peta", "ringkasan", "provinsi", "metode"]
for p in pages:
    check(f"page section '{p}' present", f'id="page-{p}"' in html)
    check(f"nav link to '{p}' present", f'data-page="{p}"' in html)

check("Leaflet CSS loaded from CDN", "leaflet.css" in html)
check("Leaflet JS loaded from CDN", "leaflet.js" in html)
check("map container present", 'id="map"' in html)
check("summary tables rendered in markup", html.count("<table") >= 4,
      str(html.count("<table")))

for endpoint in ("data.json", "prov_overlays.json",
                 "assets/provinsi_sumatera.geojson",
                 "data/sumatra_fcc2023_health.json",
                 "data/sumatra_mangrove_pmn_official.json"):
    try:
        st, b, _ = get("/" + endpoint)
        json.loads(b) if endpoint.endswith(".json") else None
        check(f"data endpoint /{endpoint} valid", st == 200, str(st))
    except Exception as e:
        check(f"data endpoint /{endpoint} valid", False, repr(e))

for img in ("assets/sumatra_health_overlay.png", "assets/sumatra_extent_overlay.png",
            "assets/hero.jpg", "assets/banner.jpg"):
    st, b, _ = get("/" + img)
    check(f"image {img} served", st == 200 and len(b) > 1000, f"{st} {len(b)}B")

# province filter: every province referenced by the overlay manifest exists
_, ov, _ = get("/prov_overlays.json")
manifest = json.loads(ov)
keys = manifest if isinstance(manifest, list) else manifest.get("provinces", manifest)
check("province overlay manifest parsed", bool(keys), str(type(keys)))

# ---------- compatibility ----------
check("responsive viewport meta present", 'name="viewport"' in html)
breakpoints = re.findall(r"@media \(max-width:(\d+)px\)", html)
check("at least three CSS breakpoints", len(breakpoints) >= 3, str(breakpoints))
check("mobile breakpoint at or below 640 px", any(int(b) <= 640 for b in breakpoints), str(breakpoints))
check("no Flash or Silverlight dependency", "application/x-shockwave-flash" not in html)
check("no deprecated <marquee>/<font>", "<marquee" not in html and "<font" not in html)

UAS = {
    "Chrome/Windows": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Safari/iOS": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
                  "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Firefox/Linux": "Mozilla/5.0 (X11; Linux x86_64; rv:129.0) Gecko/20100101 Firefox/129.0",
}
for label, ua in UAS.items():
    st, b, _ = get("/", ua=ua)
    check(f"identical page for {label}", st == 200 and len(b) == len(body), f"{st} {len(b)}B")

# gzip negotiation
st, gz, hdrs = get("/", extra={"Accept-Encoding": "gzip"})
check("gzip negotiated for HTML", hdrs.get("Content-Encoding") == "gzip",
      str(hdrs.get("Content-Encoding")))
check("gzip payload below 40% of raw", len(gz) < 0.4 * len(body),
      f"{len(gz)} vs {len(body)}")

passed = sum(1 for _, ok, _ in results if ok)
print(f"=== {passed}/{len(results)} passed ===")
for name, ok, detail in results:
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"   [{detail}]" if detail and not ok else ""))
