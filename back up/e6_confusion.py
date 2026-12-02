"""Confusion matrix + overall accuracy for v2b extent at usable human points."""
import csv
from pathlib import Path

import numpy as np
import rasterio
from rasterio.warp import transform as warp_transform

BASE = Path('/home/ubuntu/mangrove_tjt')
PRED = BASE / 'v2/predictions_v2b'
KECS = {'Kuala_Jambi': 'Kuala_Jambi_2025_20m',
        'Mendahara': 'Mendahara_2025_20m',
        'Muara_Sabak_Timur': 'Muara_Sabak_Timur_2025_20m',
        'Nipah_Panjang': 'Nipah_Panjang_2025_20m'}

srcs = {k: rasterio.open(PRED / f'{v}_mangrove_v2b.tif') for k, v in KECS.items()}

pts = list(csv.DictReader(open(BASE / 'v2/validation/human_answers_all.csv')))
y_true, y_pred = [], []
skipped = 0
for p in pts:
    cls = (p['cls'] or '').strip().lower()
    if cls not in ('mangrove', 'non-mangrove'):
        skipped += 1
        continue
    kec = p['kecamatan']
    src = srcs.get(kec)
    if src is None:
        skipped += 1
        continue
    xs, ys = warp_transform('EPSG:4326', src.crs, [float(p['lon'])], [float(p['lat'])])
    row, col = src.index(xs[0], ys[0])
    if not (0 <= row < src.height and 0 <= col < src.width):
        skipped += 1
        continue
    val = int(src.read(1)[row, col])
    y_true.append(1 if cls == 'mangrove' else 0)
    y_pred.append(val)

y_true = np.array(y_true)
y_pred = np.array(y_pred)
tp = int(((y_true == 1) & (y_pred == 1)).sum())
tn = int(((y_true == 0) & (y_pred == 0)).sum())
fp = int(((y_true == 0) & (y_pred == 1)).sum())
fn = int(((y_true == 1) & (y_pred == 0)).sum())
n = tp + tn + fp + fn
oa = (tp + tn) / n
pe = ((tp + fp) * (tp + fn) + (tn + fn) * (tn + fp)) / n**2
kappa = (oa - pe) / (1 - pe)
print(f'skipped (ragu/kosong/out): {skipped}')
print(f'n = {n}')
print(f'confusion: TP={tp} FP={fp} FN={fn} TN={tn}')
print(f'Overall Accuracy = {oa:.3f} ({100*oa:.1f}%)')
print(f"Kappa = {kappa:.3f}")
print(f'Precision = {tp/(tp+fp):.3f}  Recall = {tp/(tp+fn):.3f}')
