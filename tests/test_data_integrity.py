"""Data integrity test suite for the Sumatra mangrove dashboard.

Runs pure-python checks against data.json and the raw source JSON.
No network access; every assertion is deterministic.
"""
import json
import math
import sys

BASE = "/home/ubuntu/mangrove_v2/dashboard"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


d = json.load(open(f"{BASE}/data.json"))
t = d["total"]
prov = d["perProvinsi"]

# 1. every province row: sehat + sedang + jarang == total_ha
bad = []
for r in prov:
    s = r["sehat_ha"] + r["sedang_ha"] + r["jarang_ha"]
    if abs(s - r["total_ha"]) > 0.5:
        bad.append((r["provinsi"], round(s, 2), r["total_ha"]))
check("sum of health classes equals per-province total", not bad, str(bad))

# 2. sum of province totals equals national total
s = sum(r["total_ha"] for r in prov)
check("sum of province totals equals national extent",
      abs(s - t["extent_ha"]) < 1.0, f"{s:.1f} vs {t['extent_ha']}")

# 3. class sums equal national class totals
for key, total_key in (("sehat_ha", "sehat_ha"), ("sedang_ha", "sedang_ha"), ("jarang_ha", "jarang_ha")):
    s = sum(r[key] for r in prov)
    check(f"sum of {key} equals national {total_key}",
          abs(s - t[total_key]) < 1.0, f"{s:.1f} vs {t[total_key]}")

# 4. percentages recompute within 0.1 pp
bad = []
for r in prov:
    for k in ("sehat", "sedang", "jarang"):
        pct = 100.0 * r[f"{k}_ha"] / r["total_ha"]
        if abs(pct - r[f"{k}_pct"]) > 0.1:
            bad.append((r["provinsi"], k, round(pct, 2), r[f"{k}_pct"]))
check("per-province percentages recompute", not bad, str(bad[:5]))

# 5. national percentages recompute
for k in ("sehat", "sedang", "jarang"):
    pct = 100.0 * t[f"{k}_ha"] / t["extent_ha"]
    check(f"national {k} percentage recomputes",
          abs(pct - t[f"{k}_pct"]) <= 0.1, f"{pct:.2f} vs {t[f'{k}_pct']}")

# 6. PMN ratio recomputes
ratio = t["extent_ha"] / t["pmn2025_ha"]
check("PMN 2025 ratio recomputes", abs(ratio - t["pmn_ratio"]) < 0.001,
      f"{ratio:.4f} vs {t['pmn_ratio']}")

# 7. province count
check("ten Sumatra provinces present", len(prov) == 10, str(len(prov)))

# 8. no negative or null areas
bad = [r["provinsi"] for r in prov
       if any(r[k] is None or r[k] < 0 for k in ("sehat_ha", "sedang_ha", "jarang_ha", "total_ha"))]
check("no negative or null areas", not bad, str(bad))

# 9. cross-file consistency with the raw CGMD export
raw = json.load(open(f"{BASE}/data/sumatra_fcc2023_health.json"))["provinces"]
mismatch = []
for r in prov:
    src = raw.get(r["provinsi"])
    if src is None:
        mismatch.append((r["provinsi"], "missing"))
        continue
    for k in ("sehat_ha", "sedang_ha", "jarang_ha", "total_ha"):
        if abs(src[k] - r[k]) > 0.05:
            mismatch.append((r["provinsi"], k, src[k], r[k]))
check("dashboard values match the raw CGMD export", not mismatch, str(mismatch[:5]))

# 10. every province has a PMN 2025 comparator
bad = [r["provinsi"] for r in prov if not r.get("pmn2025_ha")]
check("every province has PMN 2025 comparator", not bad, str(bad))

# 11. metadata completeness
for k in ("title", "crs", "sensor", "year", "bounds", "grid", "sources"):
    check(f"metadata field '{k}' present", k in d["meta"])
check("grid dimensions match declared bounds",
      d["meta"]["grid"]["width"] == 1688 and d["meta"]["grid"]["height"] == 1875,
      str(d["meta"]["grid"]))

# 12. bounds sanity (Sumatra window)
(b_s, b_w), (b_n, b_e) = d["meta"]["bounds"]
check("bounds cover Sumatra", b_s <= -5 and b_n >= 5 and b_w <= 95 and b_e >= 105,
      str(d["meta"]["bounds"]))

passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
print(f"\n=== {passed}/{total} passed ===")
for name, ok, detail in results:
    if not ok:
        print(f"FAIL  {name}  {detail}")
sys.exit(0 if passed == total else 1)
