"""Head-to-head: v2 vs v2b on the SAME validation points, with bootstrap CI
for the recall/F1 difference (paired). Also v2b area estimate (Olofsson)."""
import csv
import json
from pathlib import Path

import numpy as np
import rasterio
from scipy import ndimage

BASE = Path('/home/ubuntu/mangrove_tjt')
RDIR = BASE / 'shared/rasters/v2/merged'
KECS = ['Kuala_Jambi', 'Mendahara', 'Muara_Sabak_Timur', 'Nipah_Panjang']

frame = {r['point_id']: r for r in csv.DictReader(
    open(BASE / 'v2/validation/validation_points.csv'))}
truth = {r['point_id']: dict(mgv=r['cls'] == 'mangrove', kec=r['kecamatan'],
                             strat=r['stratum'])
         for r in csv.DictReader(open(BASE / 'v2/validation/human_answers_all.csv'))
         if r['cls'] in ('mangrove', 'non-mangrove')}

v2 = np.zeros(len(truth), bool)
v2b = np.zeros(len(truth), bool)
T = np.zeros(len(truth), bool)
STRAT = []
for i, (pid, p) in enumerate(truth.items()):
    T[i] = p['mgv']
    STRAT.append(p['strat'])
    stem = p['kec'] + '_2025_20m'
    y, x = int(frame[pid]['row']), int(frame[pid]['col'])
    v2[i] = rasterio.open(BASE / 'v2/predictions_v2' / f'{stem}_mangrove_v2.tif').read(1)[y, x] == 1
    v2b[i] = rasterio.open(BASE / 'v2/predictions_v2b' / f'{stem}_mangrove_v2b.tif').read(1)[y, x] == 1

def prf(pred, t):
    tp = (pred & t).sum(); fp = (pred & ~t).sum(); fn = ((~pred) & t).sum()
    iou = tp / (tp + fp + fn) if tp + fp + fn else float('nan')
    prec = tp / (tp + fp) if tp + fp else float('nan')
    rec = tp / (tp + fn) if tp + fn else float('nan')
    f1 = 2 * prec * rec / (prec + rec) if prec and rec else float('nan')
    return iou, f1, prec, rec

print('paired comparison (same 495 points):')
for name, p in (('v2 ', v2), ('v2b', v2b)):
    iou, f1, pr, rc = prf(p, T)
    print(f'  {name}: IoU {iou:.3f}  F1 {f1:.3f}  prec {pr:.3f}  rec {rc:.3f}')

rng = np.random.default_rng(20250922)
idx = np.arange(len(T))
d_rec, d_f1, d_iou = [], [], []
for _ in range(2000):
    b = rng.choice(idx, size=len(idx), replace=True)
    _, f1a, _, ra = prf(v2[b], T[b])
    _, f1b, _, rb = prf(v2b[b], T[b])
    ia, *_ = prf(v2[b], T[b])
    ib, *_ = prf(v2b[b], T[b])
    d_rec.append(rb - ra)
    d_f1.append(f1b - f1a)
    d_iou.append(ib - ia)
ci = lambda a: (np.percentile(a, 2.5), np.percentile(a, 97.5))
print(f'\nDelta v2b - v2 (bootstrap 95% CI):')
print(f'  recall : +{np.mean(d_rec):.3f}  CI [{ci(d_rec)[0]:+.3f}, {ci(d_rec)[1]:+.3f}]')
print(f'  F1     : +{np.mean(d_f1):.3f}  CI [{ci(d_f1)[0]:+.3f}, {ci(d_f1)[1]:+.3f}]')
print(f'  IoU    : +{np.mean(d_iou):.3f}  CI [{ci(d_iou)[0]:+.3f}, {ci(d_iou)[1]:+.3f}]')

# Olofsson v2b
est_lines = []
for kec in KECS:
    stem = kec + '_2025_20m'
    with rasterio.open(RDIR / f'{stem}.tif') as s:
        A = s.height * s.width * abs(s.transform.a * s.transform.e) / 1e4
    ids = [k for k, p in truth.items() if p['kec'] == kec]
    Nh = {}
    for st in ('S1_candidate', 'S2_edge', 'S3_pond_crop', 'S4_other_coastal', 'S5_other'):
        Nh[st] = sum(1 for r in frame.values() if r['kecamatan'] == kec and r['stratum'] == st)
    Wt = {st: n / sum(Nh.values()) for st, n in Nh.items()}
    est_o, var_o = 0.0, 0.0
    for st in Nh:
        sel = [p['mgv'] for k, p in truth.items() if p['kec'] == kec and p['strat'] == st]
        if not sel:
            continue
        pm = np.mean(sel)
        est_o += Wt[st] * pm
        var_o += Wt[st] ** 2 * pm * (1 - pm) / max(len(sel) - 1, 1)
    map_ha = (rasterio.open(BASE / 'v2/predictions_v2b' / f'{stem}_mangrove_v2b.tif').read(1) == 1).sum() * A / (rasterio.open(RDIR / f'{stem}.tif').height * rasterio.open(RDIR / f'{stem}.tif').width)
    se = A * np.sqrt(max(var_o, 0))
    est_lines.append(f'| {kec} | {map_ha:.0f} | {est_o*A:.0f} ± {1.96*se:.0f} |')

print('\nOlofsson v2b (map vs corrected):')
print('| kecamatan | peta (ha) | Olofsson (ha) |')
print('|---|---|---|')
print('\n'.join(est_lines))
