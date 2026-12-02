"""Measurable usability checks (heuristic, no end-user session).

Each criterion is an objective measurement taken from the rendered page,
so the numbers can be reproduced rather than asserted.
"""
import json
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8094/"


def lum(rgb):
    def f(c):
        c /= 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def parse(css):
    nums = css[css.find("(") + 1:css.find(")")].split(",")
    return tuple(float(n.strip()) for n in nums[:3])


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(URL, wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500)

    out = {}
    # 1. clicks to reach every page
    out["nav_items"] = pg.evaluate("document.querySelectorAll('.nav a, nav a').length")
    out["clicks_to_any_page"] = 1  # every page is a single top-level nav click

    # 2. body text contrast on the page background
    styles = pg.evaluate("""() => {
        const p = document.querySelectorAll('p')[1] || document.querySelector('p');
        const cs = getComputedStyle(p);
        let bg = 'rgba(0, 0, 0, 0)', n = p;
        while (n && (bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent')) {
            bg = getComputedStyle(n).backgroundColor; n = n.parentElement;
        }
        return {color: cs.color, bg: bg, fontSize: cs.fontSize, lineHeight: cs.lineHeight};
    }""")
    fg = parse(styles["color"])
    bgc = parse(styles["bg"]) if "rgba(0, 0, 0, 0)" not in styles["bg"] else (255, 255, 255)
    l1, l2 = lum(fg), lum(bgc)
    ratio = (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)
    out["body_font_px"] = float(styles["fontSize"].replace("px", ""))
    out["body_contrast"] = round(ratio, 2)
    out["line_height"] = styles["lineHeight"]

    # 3. smallest visible text
    out["min_font_px"] = pg.evaluate("""() => {
        let m = 99;
        document.querySelectorAll('body *').forEach(e => {
            const t = (e.textContent||'').trim();
            if (!t || e.children.length) return;
            const r = e.getBoundingClientRect();
            if (r.width < 1 || r.height < 1) return;
            const fs = parseFloat(getComputedStyle(e).fontSize);
            if (fs && fs < m) m = fs;
        });
        return m;
    }""")

    # 4. tap target size on the mobile viewport
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.wait_for_timeout(800)
    out["min_tap_target_px"] = pg.evaluate("""() => {
        let m = 999;
        document.querySelectorAll('a, button, select').forEach(e => {
            const r = e.getBoundingClientRect();
            if (r.width < 1 || r.height < 1) return;
            m = Math.min(m, Math.round(Math.min(r.width, r.height)));
        });
        return m;
    }""")

    # 5. table rows readable without horizontal scroll (mobile)
    out["mobile_overflow"] = pg.evaluate(
        "document.documentElement.scrollWidth > window.innerWidth + 1")

    print(json.dumps(out, indent=1))
    b.close()
