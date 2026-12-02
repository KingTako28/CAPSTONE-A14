#!/usr/bin/env python3
"""Tahap E - mangrove health classification inside the v2b extent mask.

Classes (per pixel, inside mask only):
  1 = degraded       (NDVI < 0.55 or  NDMI < 0.10)
  2 = less healthy   (else, if NDVI < 0.70 or  NDMI < 0.20)
  3 = healthy        (NDVI >= 0.70 and NDMI >= 0.20)

NDVI = (B8-B4)/(B8+B4);  NDMI = (B8-B11)/(B8+B11)  [B11 as SWIR1 proxy]

MMU 10 px applied per class after classification.
Sensitivity table with thresholds +/-0.05.

Outputs (v2/labels/, v2/audit_v2/):
  health_v3_<stem>.tif   uint8 0=outside mask,1=degraded,2=less,3=healthy
  E1_health_summary.md   area table + sensitivity
"""
import csv
from pathlib import Path

import numpy as np
import rasterio
from scipy import ndimage

BASE = Path('/home/ubuntu/mangrove_tjt')
RDIR = BASE / 'shared/rasters/v2/merged'
PRED2B = BASE / 'v2/predictions_v2b'
V2L = BASE / 'v2/labels'
OUT = BASE / 'v2/audit_v2'
KECS = ['Kuala_Jambi', 'Mendahara', 'Muara_Sabak_Timur', 'Nipah_Panjang']
MMU = 10

TH = dict(ndvi_hi=0.70, ndvi_lo=0.55, ndmi_hi=0.20, ndmi_lo=0.10)


def mmu(mask, min_px=MMU):
    lab, n = ndimage.label(mask)
    if not n:
        return mask
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    return np.isin(lab, np.where(sizes >= min_px)[0] + 1)


def classify(ndvi, ndmi, mask, th):
    h = mask & (ndvi >= th['ndvi_hi']) & (ndmi >= th['ndmi_hi'])
    d = mask & (ndvi < th['ndvi_lo']) | mask & (ndmi < th['ndmi_lo'])
    d = mask & ((ndvi < th['ndvi_lo']) | (ndmi < th['ndmi_lo']))
    l = mask & ~h & ~d
    return d.astype('uint8'), l.astype('uint8'), h.astype('uint8')


report = ['# E1 — Klasifikasi Kesehatan Mangrove di dalam extent v2b\n',
          'Ambang (sitasi: Pujiono dkk. 2013; Baloloy dkk. 2020; Xue & Su 2017 —\n'
          'nilai final diturunkan dari konvensi umum NDVI vegetasi lebat/sedang/terganggu):',
          f"```\nsehat        : NDVI >= {TH['ndvi_hi']} dan NDMI >= {TH['ndmi_hi']}",
          f"kurang sehat: sisanya di atas NDVI >= {TH['ndvi_lo']} / NDMI >= {TH['ndmi_lo']}",
          f"degraded     : NDVI < {TH['ndvi_lo']} atau  NDMI < {TH['ndmi_lo']}\n```",
          'MMU 10 px diterapkan per kelas.\n',
          '| kecamatan | sehat (ha) | kurang sehat (ha) | degraded (ha) | total (ha) |',
          '|---|---|---|---|---|']
rows_sens = {}

for kec in KECS:
    stem = kec + '_2025_20m'
    mask = (rasterio.open(PRED2B / f'{stem}_mangrove_v2b.tif').read(1) == 1)
    with rasterio.open(RDIR / f'{stem}.tif') as s:
        tr = s.transform
        px_ha = abs(tr.a * tr.e) / 1e4
        b4 = s.read(3).astype('float32')
        b8 = s.read(7).astype('float32')
        b11 = s.read(9).astype('float32')
    with np.errstate(divide='ignore', invalid='ignore'):
        ndvi = (b8 - b4) / (b8 + b4)
        ndmi = (b8 - b11) / (b8 + b11)
    ndvi = np.nan_to_num(ndvi, nan=0.0, posinf=0.0, neginf=0.0)
    ndmi = np.nan_to_num(ndmi, nan=0.0, posinf=0.0, neginf=0.0)

    d, l, h = classify(ndvi, ndmi, mask, TH)
    # per-class MMU, reassign dropped px to 'less healthy' (conservative)
    d2, l2, h2 = mmu(d), mmu(l), mmu(h)
    dropped = mask.sum() - (d2.sum() + l2.sum() + h2.sum())
    health = np.zeros(mask.shape, dtype='uint8')
    health[d2 == 1] = 1
    health[l2 == 1] = 2
    health[h2 == 1] = 3
    # dropped small patches -> class 2
    health[(mask == 1) & (health == 0)] = 2

    prof = rasterio.open(PRED2B / f'{stem}_mangrove_v2b.tif').profile
    with rasterio.open(V2L / f'health_v3_{stem}.tif', 'w', **prof) as o:
        o.write(health, 1)

    a_h, a_l, a_d = h2.sum() * px_ha, health[health == 2].size * px_ha, d2.sum() * px_ha
    report.append(f'| {kec} | {a_h:.0f} | {a_l:.0f} | {a_d:.0f} | {mask.sum()*px_ha:.0f} |')
    print(f'{kec}: sehat {a_h:.0f} | kurang {a_l:.0f} | degraded {a_d:.0f} ha '
          f'(mmu-reassigned {dropped} px)')

    # sensitivity: +-0.05 on ndvi thresholds
    for tag, th2 in (('hi+0.05', {**TH, 'ndvi_hi': TH['ndvi_hi']+0.05}),
                     ('hi-0.05', {**TH, 'ndvi_hi': TH['ndvi_hi']-0.05}),
                     ('lo+0.05', {**TH, 'ndvi_lo': TH['ndvi_lo']+0.05}),
                     ('lo-0.05', {**TH, 'ndvi_lo': TH['ndvi_lo']-0.05})):
        dd, ll, hh = classify(ndvi, ndmi, mask, th2)
        rows_sens.setdefault(kec, []).append(
            (tag, hh.sum()*px_ha, (mask.sum()-dd.sum()-hh.sum()-ll.sum()*0)*0 + ll.sum()*px_ha, dd.sum()*px_ha))

report.append('\n## Sensitivitas ambang (luas kelas, ha)\n')
report.append('| kecamatan | variasi | sehat | kurang | degraded |')
report.append('|---|---|---|---|---|')
for kec, lst in rows_sens.items():
    for tag, ah, al, ad in lst:
        report.append(f'| {kec} | {tag} | {ah:.0f} | {al:.0f} | {ad:.0f} |')

report.append("""
## Catatan metodologis (WAJIB di paper)

- Kelas kesehatan berbasis AMBANG INDEKS, bukan kalibrasi lapangan.
- Validasi independen (495 titik) hanya untuk EXTENT, bukan kelas kesehatan.
- NDMI memakai B11 sebagai proxy SWIR1.
- Piksel kecil (<10 px) di-reassign ke 'kurang sehat' (konservatif).
- Label 2025 bukan ground truth lapangan.
""")
(OUT / 'E1_health_summary.md').write_text('\n'.join(report) + '\n')
print('\nwritten: health_v3_*.tif + E1_health_summary.md')
