# E1 — Klasifikasi Kesehatan Mangrove di dalam extent v2b

Ambang (sitasi: Pujiono dkk. 2013; Baloloy dkk. 2020; Xue & Su 2017 —
nilai final diturunkan dari konvensi umum NDVI vegetasi lebat/sedang/terganggu):
```
sehat        : NDVI >= 0.7 dan NDMI >= 0.2
kurang sehat: sisanya di atas NDVI >= 0.55 / NDMI >= 0.1
degraded     : NDVI < 0.55 atau  NDMI < 0.1
```
MMU 10 px diterapkan per kelas.

| kecamatan | sehat (ha) | kurang sehat (ha) | degraded (ha) | total (ha) |
|---|---|---|---|---|
| Kuala_Jambi | 3568 | 465 | 528 | 4561 |
| Mendahara | 4869 | 621 | 648 | 6138 |
| Muara_Sabak_Timur | 1874 | 258 | 380 | 2512 |
| Nipah_Panjang | 2452 | 538 | 263 | 3253 |

## Sensitivitas ambang (luas kelas, ha)

| kecamatan | variasi | sehat | kurang | degraded |
|---|---|---|---|---|
| Kuala_Jambi | hi+0.05 | 3573 | 370 | 619 |
| Kuala_Jambi | hi-0.05 | 3786 | 157 | 619 |
| Kuala_Jambi | lo+0.05 | 3701 | 187 | 674 |
| Kuala_Jambi | lo-0.05 | 3701 | 286 | 575 |
| Mendahara | hi+0.05 | 4831 | 533 | 774 |
| Mendahara | hi-0.05 | 5151 | 212 | 774 |
| Mendahara | lo+0.05 | 5026 | 256 | 857 |
| Mendahara | lo-0.05 | 5026 | 400 | 712 |
| Muara_Sabak_Timur | hi+0.05 | 1910 | 175 | 427 |
| Muara_Sabak_Timur | hi-0.05 | 2013 | 72 | 427 |
| Muara_Sabak_Timur | lo+0.05 | 1976 | 85 | 450 |
| Muara_Sabak_Timur | lo-0.05 | 1976 | 127 | 409 |
| Nipah_Panjang | hi+0.05 | 2444 | 429 | 380 |
| Nipah_Panjang | hi-0.05 | 2708 | 165 | 380 |
| Nipah_Panjang | lo+0.05 | 2595 | 221 | 437 |
| Nipah_Panjang | lo-0.05 | 2595 | 323 | 335 |

## Catatan metodologis (WAJIB di paper)

- Kelas kesehatan berbasis AMBANG INDEKS, bukan kalibrasi lapangan.
- Validasi independen (495 titik) hanya untuk EXTENT, bukan kelas kesehatan.
- NDMI memakai B11 sebagai proxy SWIR1.
- Piksel kecil (<10 px) di-reassign ke 'kurang sehat' (konservatif).
- Label 2025 bukan ground truth lapangan.

