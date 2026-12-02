"""End-to-end UI test: renders every page in Chromium and asserts no console
errors, no 'undefined'/'NaN' leaking into the visible text, no horizontal
overflow at three viewports, and that the map tiles actually load.
"""
import json
import os
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8094/"
PAGES = ["beranda", "peta", "ringkasan", "provinsi", "metode"]
VIEWPORTS = [("desktop", 1440, 900), ("tablet", 820, 1024), ("mobile", 390, 844)]
OUT = "/home/ubuntu/mangrove_v2/docs_figs"
os.makedirs(OUT, exist_ok=True)

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


with sync_playwright() as p:
    browser = p.chromium.launch()
    for vname, w, h in VIEWPORTS:
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto(URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)

        for pid in PAGES:
            page.evaluate(f"document.querySelector('[data-page=\"{pid}\"]').click()")
            page.wait_for_timeout(2500 if pid != "peta" else 5000)
            text = page.inner_text("body")
            check(f"{vname}/{pid}: no 'undefined' in text", "undefined" not in text.lower())
            check(f"{vname}/{pid}: no 'NaN' in text", "NaN" not in text)
            overflow = page.evaluate(
                "document.documentElement.scrollWidth > window.innerWidth + 1")
            check(f"{vname}/{pid}: no horizontal overflow", not overflow,
                  page.evaluate("document.documentElement.scrollWidth"))

            if pid == "peta":
                total = page.evaluate("document.querySelectorAll('img.leaflet-tile').length")
                loaded = page.evaluate(
                    "Array.from(document.querySelectorAll('img.leaflet-tile'))"
                    ".filter(i=>i.complete&&i.naturalWidth>0).length")
                check(f"{vname}/peta: all {total} tiles loaded", total > 0 and total == loaded,
                      f"{loaded}/{total}")

        check(f"{vname}: no console errors", not errors, "; ".join(errors[:2]))
        page.close()

    # capture figures once, at desktop resolution
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2000)
    page.screenshot(path=f"{OUT}/fig_beranda.png")
    for pid, name in [("peta", "fig_peta"), ("provinsi", "fig_provinsi")]:
        page.evaluate(f"document.querySelector('[data-page=\"{pid}\"]').click()")
        page.wait_for_timeout(6000)
        page.screenshot(path=f"{OUT}/{name}.png")
    page.close()
    browser.close()

passed = sum(1 for _, ok, _ in results if ok)
print(f"=== {passed}/{len(results)} passed ===")
for name, ok, detail in results:
    if not ok:
        print(f"FAIL  {name}   [{detail}]")
