# D1 — Evaluasi Final di Set Validasi Independen

Label kebenaran: 495 titik dilabeli manusia (dari 600; ragu/kosong dikeluarkan).
Model v2 dievaluasi SEKALI, tanpa tuning apa pun terhadap set ini.
Peta v2 diberi filter MMU 10 piksel (identik dengan label training).

## Metrik per kecamatan (kolom: IoU | F1 | precision | recall)

| kecamatan | n | v2 IoU | F1 | prec | rec | old IoU | F1 | prec | rec | GMW IoU | F1 | prec | rec | MVI IoU | F1 | prec | rec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Kuala_Jambi | 121 |  0.323 | 0.488 | 0.636 | 0.396 |  0.271 | 0.427 | 0.727 | 0.302 |  0.211 | 0.348 | 0.750 | 0.226 |  0.271 | 0.427 | 0.727 | 0.302 |
| Mendahara | 120 |  0.297 | 0.458 | 0.667 | 0.349 |  0.273 | 0.429 | 0.857 | 0.286 |  0.167 | 0.286 | 0.786 | 0.175 |  0.273 | 0.429 | 0.857 | 0.286 |
| Muara_Sabak_Timur | 127 |  0.324 | 0.490 | 0.774 | 0.358 |  0.338 | 0.505 | 0.857 | 0.358 |  0.072 | 0.135 | 0.714 | 0.075 |  0.366 | 0.536 | 0.867 | 0.388 |
| Nipah_Panjang | 127 |  0.361 | 0.530 | 0.611 | 0.468 |  0.308 | 0.471 | 0.762 | 0.340 |  0.265 | 0.419 | 0.867 | 0.277 |  0.278 | 0.435 | 0.682 | 0.319 |
| **POOL** | 495 |  0.325 | 0.490 | 0.669 | 0.387 |  0.298 | 0.460 | 0.804 | 0.322 |  0.170 | 0.291 | 0.788 | 0.178 |  0.300 | 0.462 | 0.789 | 0.326 |

## Bootstrap 95% CI (pooled, 2000 resample, seed 20250922)

```
v2 model : IoU  0.325  CI [0.270, 0.379]
           F1   0.490  CI [0.425, 0.550]
           OA   0.627  CI [0.584, 0.667]
```

## Estimasi luas Olofsson (stratified, strata sampling = strata validasi)

| kecamatan | luas peta (ha) | estimasi Olofsson (ha) | proporsi mangrove (est) |
|---|---|---|---|
| Kuala_Jambi | 4452 | 20089 ± 3911 | 43.1% |
| Mendahara | 6037 | 26936 ± 4514 | 52.2% |
| Muara_Sabak_Timur | 2423 | 23008 ± 3771 | 51.8% |
| Nipah_Panjang | 3164 | 13591 ± 2921 | 36.8% |

Catatan: estimasi Olofsson mengoreksi bias sampel; selisih vs luas peta
menunjukkan seberapa jauh peta meleset dari kenyataan versi sampel.

## Catatan metodologis

- Label manusia BUKAN ground truth lapangan; akurasi chip-scale (piksel 20 m).
- Set validasi tidak pernah menyentuh training/pemilihan epoch/ambang.
- Peta kelas kesehatan (berbasis ambang indeks) dievaluasi terpisah dan
  TIDAK dijangkau validasi extent ini.
