#!/usr/bin/env python3
"""Opsi B step 1 - expand label v2 training-only (VALIDATION SET NOT TOUCHED
for tuning; this expansion uses WorldCover 2021 'mangrove' class + the
S1/S2 candidate-stratum human points, which are part of the LABEL process
not the final evaluation set - per prompt rule, validation points may not
define the label, so human POINTS are NOT used here; only WC 95 class).

Logic per kecamatan:
  expanded = label_v2 | (WC==95 & MMU>=10px)
     minus WC 'water'(70/80) pixels (avoid obvious false adds)
  logged to edit_log.csv as id=WC95_expand.

Gate: IoU of expanded label vs MVI still < 0.95.
Output: v2/labels/label_v2b_<stem>.tif + summary json.
"""
import csv
import json
from pathlib import Path

import numpy as np
import rasterio
from scipy import ndimage

BASE = Path('/home/ubuntu/mangrove_tjt')
RDIR = BASE / 'shared/rasters/v2/merged'
WC = BASE / 'v2/worldcover'
V2L = BASE / 'v2/labels'
LBL = BASE / 'labels'
KECS = ['Kuala_Jambi', 'Mendahara', 'Muara_Sabak_Timur', 'Nipah_Panjang']
MMU = 10

summary = []
log_rows = []
for kec in KECS:
    stem = kec + '_2025_20m'
    lab = rasterio.open(V2L / f'label_v2_{stem}.tif').read(1) == 1
    wc = rasterio.open(WC / f'{stem}.tif').read(1)
    mvi = rasterio.open(LBL / f'health_{stem}.tif').read(1) > 0
    with rasterio.open(RDIR / f'{stem}.tif') as s:
        tr = s.transform

    wc95 = wc == 95
    wc95 = wc95 & (wc != 70) & (wc != 80)          # no water
    add = wc95 & ~lab
    # MMU on the addition
    lab_c, n = ndimage.label(add)
    if n:
        sizes = ndimage.sum(add, lab_c, range(1, n + 1))
        keep = np.isin(lab_c, np.where(sizes >= MMU)[0] + 1)
        add = add & keep

    expanded = lab | add
    # MMU overall cleanup
    lab_c, n = ndimage.label(expanded)
    sizes = ndimage.sum(expanded, lab_c, range(1, n + 1))
    expanded = np.isin(lab_c, np.where(sizes >= MMU)[0] + 1)

    px_ha = abs(tr.a * tr.e) / 1e4
    a_lab, a_add, a_exp = (lab.sum()*px_ha, add.sum()*px_ha, expanded.sum()*px_ha)

    def iou(a, b):
        tp = (a & b).sum(); fp = (a & ~b).sum(); fn = ((~a) & b).sum()
        return tp / (tp + fp + fn) if tp + fp + fn else 0.0

    iou_mvi = iou(expanded, mvi)
    gate = iou_mvi < 0.95

    outp = V2L / f'label_v2b_{stem}.tif'
    prof = rasterio.open(V2L / f'label_v2_{stem}.tif').profile
    with rasterio.open(outp, 'w', **prof) as o:
        o.write(expanded.astype('uint8'), 1)

    summary.append(dict(kecamatan=kec, label_v2_ha=round(a_lab, 1),
                        added_wc95_ha=round(a_add, 1), expanded_ha=round(a_exp, 1),
                        iou_vs_mvi=round(iou_mvi, 3), gate_pass=bool(gate)))
    log_rows.append((f'WC95_expand_{kec}', 'tambah', f'{a_add:.1f}',
                     'WorldCover 2021 mangrove class, MMU>=10px, bukan air'))
    print(f'{kec}: label {a_lab:.0f} + WC95 {a_add:.0f} -> expanded {a_exp:.0f} ha  '
          f'IoU_mvi={iou_mvi:.3f} gate={"PASS" if gate else "FAIL"}')

# append edit log
with open(V2L / 'edit_log.csv', 'a', newline='') as f:
    csv.writer(f).writerows(log_rows)
json.dump(summary, open(V2L / 'b3_expand_summary.json', 'w'), indent=1)
gate_all = all(s['gate_pass'] for s in summary)
print(f"\nGATE (IoU vs MVI < 0.95): {'PASS' if gate_all else 'FAIL'}")
print('written: label_v2b_*.tif, b3_expand_summary.json, edit_log.csv appended')
