# Hasil Pelabelan Manusia (set validasi independen)

Label oleh: manusia (Thoriq), dari chip visual; tanpa lihat skor model/MVI/GMW.

- Total titik: 600
- Usable (mangrove/non-mangrove): 495
- Ragu: 92 (dilaporkan, dikeluarkan dari metrik)
- Kosong: 13 (tidak dijawab)

## Distribusi per kecamatan dan stratum

| kecamatan | stratum | n | mangrove | non | ragu | %mangrove(usable) |
|---|---|---|---|---|---|---|
| Kuala_Jambi | S1_candidate | 30 | 18 | 9 | 2 | 67% |
| Kuala_Jambi | S2_edge | 30 | 13 | 10 | 6 | 57% |
| Kuala_Jambi | S3_pond_crop | 30 | 5 | 23 | 1 | 18% |
| Kuala_Jambi | S4_other_coastal | 30 | 13 | 12 | 4 | 52% |
| Kuala_Jambi | S5_other | 30 | 4 | 14 | 11 | 22% |
| Mendahara | S1_candidate | 30 | 18 | 6 | 4 | 75% |
| Mendahara | S2_edge | 30 | 17 | 10 | 3 | 63% |
| Mendahara | S3_pond_crop | 30 | 8 | 17 | 4 | 32% |
| Mendahara | S4_other_coastal | 30 | 10 | 13 | 7 | 43% |
| Mendahara | S5_other | 30 | 10 | 11 | 8 | 48% |
| Muara_Sabak_Timur | S1_candidate | 30 | 24 | 5 | 1 | 83% |
| Muara_Sabak_Timur | S2_edge | 30 | 17 | 11 | 2 | 61% |
| Muara_Sabak_Timur | S3_pond_crop | 30 | 6 | 19 | 5 | 24% |
| Muara_Sabak_Timur | S4_other_coastal | 30 | 12 | 17 | 0 | 41% |
| Muara_Sabak_Timur | S5_other | 30 | 8 | 8 | 14 | 50% |
| Nipah_Panjang | S1_candidate | 30 | 21 | 7 | 1 | 75% |
| Nipah_Panjang | S2_edge | 30 | 9 | 19 | 2 | 32% |
| Nipah_Panjang | S3_pond_crop | 30 | 2 | 26 | 0 | 7% |
| Nipah_Panjang | S4_other_coastal | 30 | 9 | 17 | 4 | 35% |
| Nipah_Panjang | S5_other | 30 | 6 | 11 | 13 | 35% |

## QA: mangrove-manusia di piksel WorldCover air (70/80) - posisi meragukan

- Kuala_Jambi: 0 []
- Mendahara: 1 ['MEND_S5_00248_00806']
- Muara_Sabak_Timur: 0 []
- Nipah_Panjang: 3 ['NIPA_S1_00208_00042', 'NIPA_S2_00433_00679', 'NIPA_S2_00280_00896']

## Cross-check WorldCover 2021 (produk ketiga, independen)

| kecamatan | human=mangrove vs WC95 | human=non vs WC95 | WC95 pada human-mangrove |
|---|---|---|---|
| Kuala_Jambi | 27/53 | 14/68 | [('mangrove', 27), ('tree', 21), ('crop', 5)] |
| Mendahara | 28/63 | 15/57 | [('mangrove', 28), ('tree', 24), ('crop', 7)] |
| Muara_Sabak_Timur | 28/67 | 22/60 | [('tree', 31), ('mangrove', 28), ('crop', 5)] |
| Nipah_Panjang | 24/47 | 17/80 | [('mangrove', 24), ('tree', 13), ('grass', 4)] |

## GMW 2020 vs human-mangrove (gap 2020->2025)

- Kuala_Jambi: 12/53 human-mangrove di dalam GMW 2020 (23%)
- Mendahara: 11/63 human-mangrove di dalam GMW 2020 (17%)
- Muara_Sabak_Timur: 5/67 human-mangrove di dalam GMW 2020 (7%)
- Nipah_Panjang: 13/47 human-mangrove di dalam GMW 2020 (28%)

Catatan: label manusia bukan ground truth lapangan; akurasi chip-scale (1 piksel 20 m, konteks +/-2 piksel). Angka di file ini adalah referensi evaluasi independen untuk Tahap D.
