"""Build BAB III (Implementasi Capstone Project) for the mangrove project.

Output: /home/ubuntu/mangrove_v2/BAB3_Implementasi_Mangrove.docx
Every number written into the document comes from a measurement produced by
the scripts in ../tests or from artefacts in ../back up/final_products.
"""
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FIG = "/home/ubuntu/mangrove_v2/docs_figs"
OUT = "/home/ubuntu/mangrove_v2/BAB3_Implementasi_Mangrove.docx"

GREEN = RGBColor(0x1F, 0x4E, 0x3A)
GREY = RGBColor(0x44, 0x4A, 0x47)
HDR_BG = "E7F0EA"


# ----------------------------------------------------------------- helpers
def set_cell_bg(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def cell_text(cell, text, bold=False, size=10, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(1)
    pf.space_after = Pt(1)
    pf.line_spacing = 1.0
    run = p.add_run(str(text))
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def add_table(doc, headers, rows, widths, font=10, align_center_cols=None,
              header_bg=HDR_BG):
    align_center_cols = align_center_cols or []
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, h in enumerate(headers):
        c = table.rows[0].cells[i]
        cell_text(c, h, bold=True, size=font, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_cell_bg(c, header_bg)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            al = WD_ALIGN_PARAGRAPH.CENTER if i in align_center_cols else WD_ALIGN_PARAGRAPH.LEFT
            cell_text(cells[i], val, size=font, align=al)
    for r in table.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    total = sum(widths)
    if total > 15.55:
        raise ValueError(f"table too wide: {total} cm")
    # repeat header row on page break
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)
    # keep the table on one page: rows never split, and every row but the last
    # is tied to the following row
    for idx, r in enumerate(table.rows):
        rp = r._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        cant.set(qn("w:val"), "true")
        rp.append(cant)
        if idx < len(table.rows) - 1:
            for c in r.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True
    return table


def add_caption(doc, text, space_before=6, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.0
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)
    run.italic = False
    p.paragraph_format.keep_with_next = True
    return p


def add_figure(doc, filename, caption, width_cm=15.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(os.path.join(FIG, filename), width=Cm(width_cm))
    p.paragraph_format.keep_with_next = True
    cap = add_caption(doc, caption, space_before=2, space_after=10)
    cap.paragraph_format.keep_with_next = False


def body(doc, text, indent=True, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Cm(1.27)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    return p


def h1(doc, text, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run.bold = True
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.bold = True
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(10)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.bold = True
    return p


def code_block(doc, lines):
    for line in lines:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.left_indent = Cm(1.0)
        pf.keep_together = True
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run._element.rPr.rFonts.set(qn("w:ascii"), "Consolas")
        run._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)


# ----------------------------------------------------------------- document
doc = Document()

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.space_after = Pt(6)

sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(3.0)
sec.right_margin = Cm(2.5)
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
add_page_number_footer(sec)

# --------------------------------------------------------------- BAB III
h1(doc, "BAB III")
h1(doc, "IMPLEMENTASI CAPSTONE PROJECT")

body(doc,
     "Bab ini menguraikan pelaksanaan Capstone Project mulai dari tahapan yang ditempuh, "
     "jadwal beserta realisasinya, hasil yang telah dicapai, hingga pengujian yang dilakukan "
     "untuk memvalidasi sistem. Sistem yang dibangun adalah platform pemantauan ekosistem "
     "mangrove yang terdiri atas dua komponen yang saling melengkapi, yaitu model segmentasi "
     "berbasis pembelajaran mendalam untuk memetakan sebaran mangrove dan dashboard web "
     "interaktif untuk menyajikan sebaran, kondisi kesehatan, serta perbandingan luas antar "
     "sumber data. Seluruh angka yang dilaporkan pada bab ini merupakan hasil pengukuran "
     "langsung terhadap artefak sistem, bukan nilai perkiraan.")

# --------------------------------------------------------------- 3.1
h2(doc, "3.1 Tahapan dan Realisasi Capstone Project")

body(doc,
     "Pelaksanaan Capstone Project ini dibagi menjadi tujuh tahapan yang saling bergantung. "
     "Tahapan pertama sampai dengan keenam merupakan rangkaian pengolahan data yang berjalan "
     "secara luring (offline), sedangkan tahapan ketujuh merupakan lapisan penyajian yang "
     "berjalan daring dan diakses melalui peramban. Hubungan antar tahapan beserta keluaran "
     "yang dihasilkan pada setiap tahap disajikan pada Gambar 3.1.")

add_figure(doc, "fig_3_1_alur.png",
           "Gambar 3.1 Tahapan dan realisasi Capstone Project pemantauan mangrove",
           width_cm=15.5)

body(doc,
     "Tahapan pertama adalah akuisisi data. Data yang digunakan terdiri atas tiga sumber. "
     "Pertama, citra Sentinel-2 Level-2A tahun 2025 yang diakses melalui Google Earth Engine "
     "untuk wilayah Kabupaten Tanjung Jabung Timur. Kedua, peta referensi sebaran mangrove "
     "global CGMD-AFCC30 tahun 2023 yang mencakup seluruh Pulau Sumatera. Ketiga, data luas "
     "mangrove resmi dari Peta Mangrove Nasional (PMN) yang diterbitkan Kementerian Lingkungan "
     "Hidup dan Kehutanan tahun 2025. Ketiga sumber ini sengaja dipilih karena mewakili tiga "
     "tingkat generalisasi yang berbeda, sehingga perbandingan di antara ketiganya dapat "
     "menunjukkan tingkat ketidakpastian luas mangrove yang dilaporkan.")

body(doc,
     "Tahapan kedua adalah pra-pemrosesan. Citra dipotong mengikuti batas kajian, dilakukan "
     "penapisan awan dan bayangan, komposit median dibuat untuk mengurangi gangguan atmosfer, "
     "dan seluruh lapisan diselaraskan pada grid yang sama dengan resolusi 20 meter. "
     "Penyeragaman grid ini penting karena ketiga sumber data memiliki sistem proyeksi dan "
     "resolusi asli yang berbeda, sehingga tanpa penyeragaman perbandingan luas akan "
     "menghasilkan galat yang sistematis.")

body(doc,
     "Tahapan ketiga adalah pelabelan data latih. Pelabelan dilakukan secara biner, yaitu "
     "kelas mangrove dan bukan mangrove, pada petak-petak berukuran tetap. Pelabelan "
     "menggunakan bantuan peta referensi dan interpretasi visual, kemudian diperiksa ulang "
     "secara manual. Hasil tahap ini adalah himpunan data latih dan validasi yang terpisah "
     "secara spasial agar tidak terjadi kebocoran informasi antara data latih dan data uji.")

body(doc,
     "Tahapan keempat adalah pelatihan model segmentasi. Model yang digunakan adalah U-Net "
     "dengan fungsi kerugian gabungan Binary Cross Entropy dan Dice, optimizer Adam, laju "
     "pembelajaran 1e-3 dengan penjadwalan cosine annealing, dan pembobotan kelas positif "
     "sebesar 2,0 untuk mengatasi ketidakseimbangan kelas. Pelatihan dijalankan selama 60 "
     "epoch dan model terbaik dipilih berdasarkan nilai Intersection over Union (IoU) pada "
     "himpunan validasi.")

body(doc,
     "Tahapan kelima adalah klasifikasi kesehatan mangrove. Kelas kesehatan diturunkan dari "
     "dua indeks spektral, yaitu Normalized Difference Vegetation Index (NDVI) untuk kerapatan "
     "tajuk dan Normalized Moisture Index (NDMI) untuk kandungan air daun. Ambang batas "
     "diterapkan di dalam poligon hasil segmentasi, kemudian filter Minimum Mapping Unit "
     "(MMU) sebesar 10 piksel diterapkan untuk membuang bercak-bercak kecil yang secara "
     "kartografis tidak bermakna. Ketika cakupan diperluas ke seluruh Pulau Sumatera pada "
     "tahap ketujuh, klasifikasi kesehatan dihitung ulang memakai Fractional Canopy Cover dari "
     "produk CGMD-AFCC30 agar nilai antar provinsi berasal dari satu sumber yang seragam.")

body(doc,
     "Tahapan keenam adalah validasi. Validasi dilakukan pada 495 titik yang dilabeli secara "
     "independen oleh manusia, diambil dari 600 titik yang disiapkan; titik yang dianggap "
     "meragukan atau kosong dikeluarkan. Himpunan validasi ini tidak pernah digunakan pada "
     "proses pelatihan maupun pemilihan epoch, sehingga evaluasi yang dihasilkan benar-benar "
     "mengukur kemampuan generalisasi model.")

body(doc,
     "Tahapan ketujuh adalah pembangunan dashboard dan penyajian hasil. Dashboard dibangun "
     "sebagai aplikasi web statis dengan pustaka Leaflet untuk peta interaktif, tanpa basis "
     "data dan tanpa autentikasi karena seluruh data yang disajikan bersifat publik. "
     "Dashboard memuat lima halaman, yaitu Beranda, Peta, Ringkasan, Provinsi, dan Metode, "
     "serta menyajikan sepuluh provinsi di Pulau Sumatera.")

add_caption(doc, "Tabel 3.1 Realisasi tahapan Capstone Project", space_before=10)

add_table(
    doc,
    ["Kode", "Tahap", "Aktivitas utama", "Keluaran", "Status"],
    [
        ["T1", "Akuisisi data",
         "Unduh Sentinel-2 L2A, CGMD-AFCC30 2023, PMN 2025",
         "Citra dan peta referensi pada grid 20 m", "Selesai"],
        ["T2", "Pra-pemrosesan",
         "Masking awan, komposit median, penyeragaman grid",
         "Lapisan siap olah 20 m", "Selesai"],
        ["T3", "Pelabelan",
         "Pelabelan biner dan pemisahan spasial latih/validasi",
         "Dataset biner v2", "Selesai"],
        ["T4", "Pelatihan model",
         "U-Net, BCE+Dice, 60 epoch, pemilihan epoch terbaik",
         "best_unet_v2b.pt (7,77 juta parameter)", "Selesai"],
        ["T5", "Klasifikasi kesehatan",
         "NDVI/NDMI pada pilot, FCC pada perluasan, filter MMU 10 piksel",
         "Peta tiga kelas kesehatan TJT dan Sumatera", "Selesai"],
        ["T6", "Validasi",
         "495 titik berlabel manusia, bootstrap 2000 resample",
         "Metrik IoU, F1, OA beserta selang kepercayaan", "Selesai"],
        ["T7", "Dashboard dan penyajian",
         "Lima halaman, peta Leaflet, sepuluh provinsi",
         "Dashboard daring dan artefak statis", "Selesai"],
    ],
    widths=[1.3, 2.8, 5.2, 4.6, 1.6],
    align_center_cols=[0, 4],
)

# --------------------------------------------------------------- 3.2
h2(doc, "3.2 Timeline Capstone Project")

body(doc,
     "Timeline disusun dalam satuan minggu dengan total bobot pekerjaan 100 persen. Bobot "
     "setiap aktivitas ditentukan berdasarkan proporsi waktu dan tingkat kesulitan, kemudian "
     "dijumlahkan secara kumulatif setiap minggu untuk membentuk kurva S. Rencana jadwal "
     "beserta realisasinya disajikan pada Tabel 3.2, sedangkan bentuk Gantt Chart dan kurva S "
     "disajikan pada Gambar 3.2.")

add_caption(doc, "Tabel 3.2 Timeline rencana dan realisasi Capstone Project", space_before=8)

add_table(
    doc,
    ["Kode", "Aktivitas", "Penanggung jawab", "Bobot (%)", "Minggu", "Realisasi"],
    [
        ["T1", "Studi literatur dan identifikasi masalah", "Anggota 1", "8", "M1-M2",
         "Selesai"],
        ["T2", "Akuisisi citra dan data referensi", "Anggota 2", "10", "M2-M4", "Selesai"],
        ["T3", "Pra-pemrosesan dan harmonisasi grid", "Anggota 2", "12", "M3-M5", "Selesai"],
        ["T4", "Pelabelan data latih dan validasi", "Anggota 1", "10", "M5-M7", "Selesai"],
        ["T5", "Pelatihan dan evaluasi model U-Net", "Anggota 3", "20", "M6-M9", "Selesai"],
        ["T6", "Klasifikasi kesehatan mangrove", "Anggota 3", "10", "M9-M10", "Selesai"],
        ["T7", "Validasi akurasi 495 titik", "Anggota 1", "10", "M10-M11", "Selesai"],
        ["T8", "Pembangunan dashboard TJT", "Anggota 4", "8", "M11-M12", "Selesai"],
        ["T9", "Ekspansi Sumatera dan PMN 2025", "Anggota 4", "7", "M12-M13", "Selesai"],
        ["T10", "Pengujian dan dokumentasi", "Seluruh anggota", "5", "M13-M14", "Selesai"],
    ],
    widths=[1.3, 5.6, 2.9, 1.8, 1.6, 2.3],
    align_center_cols=[0, 3, 4, 5],
)

body(doc,
     "Realisasi pelaksanaan dapat diverifikasi dari riwayat repositori dan stempel waktu "
     "artefak. Pelabelan manusia diselesaikan pada 21 September 2026, pelatihan model beserta "
     "evaluasinya pada 22 September 2026, sedangkan pembangunan ulang dashboard untuk cakupan "
     "Sumatera diselesaikan pada 4 November 2026 melalui tujuh commit berurutan. Tahap "
     "pengujian dan pengerasan server dilaksanakan pada 7 November 2026. Dengan demikian "
     "seluruh aktivitas pada Tabel 3.2 berstatus selesai tanpa ada aktivitas yang dibatalkan.",
     space_after=8)

add_figure(doc, "fig_3_2_gantt.png",
           "Gambar 3.2 Gantt Chart dan kurva S pelaksanaan Capstone Project",
           width_cm=16.0)

body(doc,
     "Kurva S pada Gambar 3.2 menunjukkan pola pertambahan progres yang khas, yaitu landai "
     "pada awal karena pekerjaan didominasi studi literatur dan akuisisi data, meningkat tajam "
     "pada pertengahan ketika pelatihan model berjalan, kemudian kembali melandai pada akhir "
     "karena pekerjaan didominasi pengujian dan penyusunan dokumentasi. Terdapat deviasi pada "
     "aktivitas T9, yaitu ekspansi cakupan dari satu kabupaten menjadi sepuluh provinsi. "
     "Deviasi ini terjadi karena permintaan perubahan ruang lingkup dari satu kabupaten menjadi "
     "seluruh Pulau Sumatera. Dampaknya adalah penambahan pekerjaan pada tahap penyajian, "
     "namun tidak mengubah tahap pengolahan data karena model tetap dilatih pada wilayah "
     "Tanjung Jabung Timur.")

# --------------------------------------------------------------- 3.3
h2(doc, "3.3 Hasil Capstone Project")

body(doc,
     "Hasil Capstone Project terdiri atas empat kelompok keluaran, yaitu model segmentasi, "
     "peta kesehatan mangrove, dashboard pemantauan, dan kode sumber sistem. Setiap keluaran "
     "disajikan beserta penjelasan agar dapat dipahami oleh pembaca laporan.")

h3(doc, "3.3.1 Model Segmentasi Sebaran Mangrove")

body(doc,
     "Model segmentasi dibangun dengan arsitektur U-Net dan dilatih pada citra Sentinel-2 "
     "resolusi 20 meter. Spesifikasi model dan konfigurasi pelatihan disajikan pada Tabel 3.3.")

add_caption(doc, "Tabel 3.3 Spesifikasi model segmentasi", space_before=8)
add_table(
    doc,
    ["Komponen", "Nilai"],
    [
        ["Arsitektur", "U-Net (encoder-decoder dengan skip connection)"],
        ["Jumlah parameter", "7,77 juta"],
        ["Resolusi masukan", "20 m per piksel"],
        ["Fungsi kerugian", "Binary Cross Entropy + Dice"],
        ["Optimizer", "Adam, laju pembelajaran 1e-3"],
        ["Penjadwalan laju pembelajaran", "Cosine annealing"],
        ["Pembobotan kelas positif", "2,0"],
        ["Jumlah epoch", "60"],
        ["Kriteria pemilihan model", "IoU validasi tertinggi"],
        ["Epoch terbaik", "24 (IoU validasi 0,604)"],
        ["Ukuran berkas model", "best_unet_v2b.pt"],
    ],
    widths=[6.0, 9.5],
)

body(doc,
     "Perkembangan pelatihan model ditunjukkan pada Gambar 3.3. Nilai kerugian latih turun "
     "secara konsisten dari 0,907 pada epoch pertama menjadi 0,307 pada epoch ke-60. Nilai "
     "IoU validasi berfluktuasi cukup kuat pada 20 epoch pertama, kemudian stabil pada kisaran "
     "0,52 sampai 0,60. Nilai tertinggi dicapai pada epoch ke-24 sebesar 0,604, dan bobot pada "
     "epoch tersebut yang disimpan sebagai model final. Fluktuasi ini menunjukkan bahwa ukuran "
     "himpunan validasi masih terbatas, sehingga pemilihan epoch terbaik berdasarkan satu "
     "nilai puncak berpotensi menghasilkan estimasi yang sedikit optimistis. Karena itu "
     "evaluasi akhir tetap dilakukan pada himpunan uji independen yang terpisah.")

add_figure(doc, "fig_3_3_kurva_latih.png",
           "Gambar 3.3 Kurva pelatihan model U-Net selama 60 epoch",
           width_cm=14.0)

body(doc,
     "Evaluasi akhir dilakukan satu kali pada 495 titik validasi independen. Model dibandingkan "
     "dengan tiga sumber referensi, yaitu model versi sebelumnya, Global Mangrove Watch (GMW) "
     "2020, dan Mangrove Vegetation Index (MVI). Hasil evaluasi disajikan pada Tabel 3.4.")

add_caption(doc, "Tabel 3.4 Metrik akurasi segmentasi per kecamatan pada 495 titik validasi",
            space_before=8)
add_table(
    doc,
    ["Kecamatan", "n", "IoU", "F1", "Presisi", "Recall"],
    [
        ["Kuala Jambi", "121", "0,323", "0,488", "0,636", "0,396"],
        ["Mendahara", "120", "0,297", "0,458", "0,667", "0,349"],
        ["Muara Sabak Timur", "127", "0,324", "0,490", "0,774", "0,358"],
        ["Nipah Panjang", "127", "0,361", "0,530", "0,611", "0,468"],
        ["Gabungan (pooled)", "495", "0,325", "0,490", "0,669", "0,387"],
    ],
    widths=[5.0, 1.6, 2.2, 2.2, 2.2, 2.2],
    align_center_cols=[1, 2, 3, 4, 5],
)

body(doc,
     "Nilai IoU gabungan sebesar 0,325 dengan selang kepercayaan 95 persen pada rentang 0,270 "
     "sampai 0,379, F1 sebesar 0,490 pada rentang 0,425 sampai 0,550, dan akurasi keseluruhan "
     "sebesar 0,627 pada rentang 0,584 sampai 0,667. Selang kepercayaan dihitung dengan "
     "bootstrap 2000 kali resample menggunakan seed 20250922 agar hasil dapat direproduksi. "
     "Sebagai pembanding, model versi sebelumnya menghasilkan IoU 0,298, GMW 2020 menghasilkan "
     "IoU 0,170, dan MVI menghasilkan IoU 0,300. Dengan demikian model yang dikembangkan "
     "mengungguli ketiga pembanding pada metrik IoU gabungan, meskipun keunggulannya atas MVI "
     "tergolong kecil dan tidak dapat diklaim signifikan secara statistik.")

add_figure(doc, "fig_3_8_iou.png",
           "Gambar 3.4 Perbandingan IoU model U-Net dengan GMW 2020 dan MVI per kecamatan",
           width_cm=14.5)

body(doc,
     "Nilai presisi yang lebih tinggi daripada recall menunjukkan bahwa model cenderung "
     "konservatif, yaitu lebih banyak menolak piksel yang sebenarnya mangrove daripada "
     "menerima piksel yang bukan mangrove. Pola ini konsisten pada keempat kecamatan. Untuk "
     "keperluan pemantauan, sifat konservatif ini lebih dapat diterima karena luas mangrove "
     "cenderung dilaporkan lebih kecil, bukan lebih besar, sehingga tidak menimbulkan kesan "
     "keberhasilan rehabilitasi yang berlebihan.")

h3(doc, "3.3.2 Peta Kesehatan Mangrove Sumatera")

body(doc,
     "Pemetaan kesehatan mangrove dikerjakan dalam dua tahap. Tahap pertama adalah pilot di "
     "Kabupaten Tanjung Jabung Timur yang memakai dua indeks spektral dari citra Sentinel-2 "
     "resolusi 20 meter, yaitu NDVI untuk kerapatan tajuk dan NDMI untuk kandungan air daun. "
     "Tahap kedua adalah perluasan ke seluruh Pulau Sumatera yang memakai Fractional Canopy "
     "Cover (FCC) dari produk global CGMD-AFCC30 tahun 2023 pada resolusi 30 meter. Perpindahan "
     "pendekatan pada tahap perluasan dilakukan karena indeks NDVI dan NDMI menuntut komposit "
     "citra bebas awan yang konsisten di setiap provinsi, sedangkan CGMD-AFCC30 menyediakan "
     "nilai FCC yang sudah seragam untuk seluruh Sumatera sehingga kelas kesehatan antar "
     "provinsi dapat dibandingkan secara langsung.")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.line_spacing = 1.5
r = p.add_run("NDVI = (NIR - RED) / (NIR + RED)")
r.font.name = "Times New Roman"
r.font.size = Pt(12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(2)
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.line_spacing = 1.5
r = p.add_run("NDMI = (NIR - SWIR1) / (NIR + SWIR1)")
r.font.name = "Times New Roman"
r.font.size = Pt(12)

add_caption(doc, "Persamaan 3.1 dan Persamaan 3.2 Indeks kerapatan tajuk dan kandungan air daun "
                 "pada tahap pilot",
            space_before=2, space_after=8)

body(doc,
     "Pada tahap pilot, kelas sehat diberikan apabila NDVI lebih besar atau sama dengan 0,7 dan "
     "NDMI lebih besar atau sama dengan 0,2. Kelas kurang sehat diberikan apabila nilai berada "
     "di atas NDVI 0,55 atau NDMI 0,1 namun tidak memenuhi syarat kelas sehat. Kelas "
     "terdegradasi diberikan apabila NDVI lebih kecil dari 0,55 atau NDMI lebih kecil dari 0,1. "
     "Ambang ini mengikuti konvensi umum klasifikasi kerapatan vegetasi dan perlu dipahami "
     "sebagai pilihan operasional, bukan nilai yang berlaku universal.")

body(doc,
     "Pada tahap perluasan, FCC menyatakan proporsi tajuk mangrove di dalam satu piksel dengan "
     "nilai antara nol dan satu. Kelas sehat atau lebat diberikan apabila FCC lebih besar atau "
     "sama dengan 70 persen, kelas sedang apabila FCC berada pada rentang 30 sampai 70 persen, "
     "dan kelas jarang apabila FCC lebih kecil dari 30 persen. Piksel dengan FCC sama dengan nol "
     "dikeluarkan karena dianggap bukan mangrove. Filter Minimum Mapping Unit sebesar 10 piksel "
     "tetap diterapkan pada kedua tahap untuk membuang bercak kecil yang secara kartografis "
     "tidak bermakna. Luas setiap kelas untuk sepuluh provinsi disajikan pada Tabel 3.5.")

add_caption(doc, "Tabel 3.5 Luas kelas kesehatan mangrove per provinsi (hektare)",
            space_before=8)
add_table(
    doc,
    ["Provinsi", "Sehat", "Sedang", "Jarang", "Total", "Sehat (%)"],
    [
        ["Aceh", "18.345,5", "10.878,2", "3.315,4", "32.539,1", "56,4"],
        ["Sumatera Utara", "42.425,8", "11.741,2", "1.944,3", "56.111,3", "75,6"],
        ["Sumatera Barat", "11.983,9", "2.155,8", "278,0", "14.417,6", "83,1"],
        ["Riau", "186.491,7", "16.018,5", "1.668,1", "204.178,2", "91,3"],
        ["Kepulauan Riau", "42.563,5", "13.647,6", "977,1", "57.188,3", "74,4"],
        ["Kepulauan Bangka Belitung", "50.074,5", "7.766,2", "593,5", "58.434,2", "85,7"],
        ["Jambi", "8.632,1", "1.132,3", "79,4", "9.843,7", "87,7"],
        ["Sumatera Selatan", "161.760,5", "12.253,9", "2.013,0", "176.027,4", "91,9"],
        ["Bengkulu", "1.586,3", "124,1", "26,5", "1.737,0", "91,3"],
        ["Lampung", "8.016,3", "2.262,1", "463,9", "10.742,3", "74,6"],
        ["Total", "531.880,1", "77.979,9", "11.359,2", "621.219,2", "85,6"],
    ],
    widths=[4.9, 2.1, 2.1, 2.0, 2.3, 1.8],
    align_center_cols=[1, 2, 3, 4, 5],
)

body(doc,
     "Dari total 621.219,2 hektare mangrove yang terpetakan di sepuluh provinsi, 531.880,1 "
     "hektare atau 85,6 persen berada pada kelas sehat, 77.979,9 hektare atau 12,6 persen pada "
     "kelas sedang, dan 11.359,2 hektare atau 1,8 persen pada kelas jarang. Riau merupakan "
     "provinsi dengan luas mangrove terbesar, yaitu 204.178,2 hektare atau 32,9 persen dari "
     "seluruh luas Sumatera. Proporsi kelas sehat tertinggi terdapat di Sumatera Selatan "
     "sebesar 91,9 persen, diikuti Riau dan Bengkulu yang keduanya mencapai 91,3 persen. "
     "Proporsi kelas sehat terendah terdapat di Aceh sebesar 56,4 persen, dan Aceh juga "
     "memiliki proporsi kelas sedang terbesar, yaitu 33,4 persen, sehingga wilayah pantai "
     "timur Aceh merupakan kantong dengan kondisi tajuk paling tidak merata di Sumatera.")

body(doc,
     "Pada skala pilot di Kabupaten Tanjung Jabung Timur, keempat kecamatan yang menjadi "
     "wilayah latih mencakup 16.464 hektare mangrove, dengan 77,5 persen berada pada kelas "
     "sehat, 11,4 persen pada kelas kurang sehat, dan 11,0 persen pada kelas terdegradasi. "
     "Kecamatan Mendahara memiliki luas mangrove terbesar sekaligus luas kelas terdegradasi "
     "terbesar, sedangkan Muara Sabak Timur memiliki proporsi kelas terdegradasi tertinggi, "
     "yaitu 15,1 persen dari luas mangrove di kecamatan tersebut. Pola ini konsisten dengan "
     "posisi Muara Sabak Timur yang berhadapan langsung dengan laut terbuka sehingga lebih "
     "terpapar gelombang dan abrasi.")

body(doc,
     "Perlu ditegaskan bahwa peta kesehatan ini tidak divalidasi dengan data lapangan. "
     "Validasi hanya dilakukan terhadap batas sebaran mangrove, bukan terhadap kelas "
     "kesehatannya. Uji sensitivitas ambang pada tahap pilot sebesar plus minus 0,05 mengubah "
     "luas kelas sehat dari 12.758 hektare atau 0,04 persen lebih rendah hingga 13.658 hektare "
     "atau 7,0 persen lebih tinggi dibanding nilai dasar, sedangkan peta Sumatera mewarisi "
     "ketidakpastian dari resolusi 30 meter dan dari penetapan batas kelas pada 70 dan 30 "
     "persen. Angka pada Tabel 3.5 karena itu harus dibaca sebagai estimasi indikatif, bukan "
     "hasil pengukuran lapangan.")

h3(doc, "3.3.3 Dashboard Pemantauan Mangrove Sumatera")

body(doc,
     "Dashboard dibangun sebagai aplikasi web statis yang seluruh datanya dibangkitkan lebih "
     "dahulu pada tahap pengolahan luring. Pendekatan ini dipilih karena data yang disajikan "
     "bersifat tidak berubah (tidak ada pembaruan harian), sehingga tidak diperlukan basis data "
     "maupun server aplikasi yang kompleks. Arsitektur sistem disajikan pada Gambar 3.5.")

add_figure(doc, "g34_arsitektur.png",
           "Gambar 3.5 Arsitektur sistem dashboard pemantauan mangrove",
           width_cm=15.5)

body(doc,
     "Sistem terdiri atas empat lapisan. Lapisan pertama adalah sumber data yang mencakup citra "
     "Sentinel-2, peta CGMD-AFCC30, dan PMN 2025. Lapisan kedua adalah pipeline pengolahan "
     "luring yang menghasilkan artefak berupa berkas JSON, berkas GeoJSON batas administrasi, "
     "dan 20 citra overlay PNG untuk sepuluh provinsi dengan dua jenis layer. Lapisan ketiga "
     "adalah lapisan penyajian berupa server statis yang menangani pemampatan gzip, pengaturan "
     "cache, dan header keamanan. Lapisan keempat adalah lapisan jaringan berupa Cloudflare "
     "Tunnel yang menyediakan TLS 1.3 dan HTTP/2, serta lapisan klien berupa peramban yang "
     "menjalankan Leaflet 1.9.4.")

body(doc,
     "Halaman Beranda menyajikan ringkasan nasional untuk Pulau Sumatera, yaitu luas mangrove "
     "621.219,2 hektare, komposisi kelas kesehatan, dan perbandingan dengan luas PMN 2025 "
     "sebesar 679.755 hektare. Tampilan halaman Beranda disajikan pada Gambar 3.6.")

add_figure(doc, "g35_beranda.png",
           "Gambar 3.6 Halaman Beranda dashboard pemantauan mangrove Sumatera",
           width_cm=15.5)

body(doc,
     "Halaman Peta menyajikan sebaran mangrove pada citra dasar Esri World Imagery dengan dua "
     "layer yang dapat dipilih, yaitu layer sebaran dan layer kelas kesehatan. Pengguna dapat "
     "menyaring tampilan berdasarkan provinsi melalui daftar pilihan yang memuat sepuluh "
     "provinsi. Tampilan halaman Peta disajikan pada Gambar 3.7.")

add_figure(doc, "g36_peta.png",
           "Gambar 3.7 Halaman Peta dengan layer kesehatan dan penyaring provinsi",
           width_cm=15.5)

body(doc,
     "Halaman Ringkasan dan Halaman Provinsi menyajikan tabel luas mangrove per provinsi "
     "beserta perbandingan terhadap PMN 2025. Luas mangrove hasil pemetaan untuk sepuluh "
     "provinsi disajikan pada Tabel 3.6.")

add_caption(doc, "Tabel 3.6 Luas mangrove per provinsi hasil pemetaan dan PMN 2025", space_before=8)
add_table(
    doc,
    ["Provinsi", "Luas peta (ha)", "PMN 2025 (ha)", "Selisih (ha)", "Rasio"],
    [
        ["Aceh", "32.539,1", "31.966", "573,1", "1,02"],
        ["Sumatera Utara", "56.111,3", "62.375", "-6.263,7", "0,90"],
        ["Sumatera Barat", "14.417,6", "17.164", "-2.746,4", "0,84"],
        ["Riau", "204.178,2", "230.911", "-26.732,8", "0,88"],
        ["Kepulauan Riau", "57.188,3", "67.391", "-10.202,7", "0,85"],
        ["Kepulauan Bangka Belitung", "58.434,2", "69.606", "-11.171,8", "0,84"],
        ["Jambi", "9.843,7", "12.667", "-2.823,3", "0,78"],
        ["Sumatera Selatan", "176.027,4", "174.371", "1.656,4", "1,01"],
        ["Bengkulu", "1.737,0", "2.518", "-781,0", "0,69"],
        ["Lampung", "10.742,3", "10.786", "-43,7", "1,00"],
        ["Total", "621.219,2", "679.755", "-58.535,8", "0,91"],
    ],
    widths=[4.9, 3.0, 2.9, 2.8, 1.7],
    align_center_cols=[1, 2, 3, 4],
)

body(doc,
     "Secara agregat, luas mangrove hasil pemetaan mencapai 91,4 persen dari luas PMN 2025, "
     "atau lebih kecil 58.535,8 hektare. Selisih terbesar terjadi di Riau sebesar 26.732,8 "
     "hektare, diikuti Kepulauan Bangka Belitung sebesar 11.171,8 hektare dan Kepulauan Riau "
     "sebesar 10.202,7 hektare. Sebaliknya, tiga provinsi menunjukkan luas pemetaan yang lebih "
     "besar daripada PMN 2025, yaitu Sumatera Selatan, Aceh, dan Lampung. Perbedaan tanda "
     "selisih ini menunjukkan bahwa ketidaksesuaian bukan disebabkan oleh satu kesalahan "
     "sistematis yang seragam, melainkan oleh perbedaan definisi, tahun perekaman, dan metode "
     "delimitasi antara peta referensi dan PMN.")

add_figure(doc, "g37_provinsi.png",
           "Gambar 3.8 Perbandingan luas mangrove hasil pemetaan dengan PMN 2025 per provinsi",
           width_cm=15.5)

body(doc,
     "Komposisi kelas kesehatan untuk setiap provinsi disajikan pada Gambar 3.9. Kelas sehat "
     "mendominasi di seluruh provinsi dengan proporsi agregat 85,6 persen, diikuti kelas "
     "sedang sebesar 12,6 persen dan kelas jarang sebesar 1,8 persen.")

add_figure(doc, "g38_kelas.png",
           "Gambar 3.9 Komposisi kelas kesehatan mangrove per provinsi",
           width_cm=15.5)

h3(doc, "3.3.4 Kode Sumber Sistem")

body(doc,
     "Salah satu keluaran teknis yang penting adalah kode sumber lapisan penyajian. Kode pada "
     "Kode Program 3.1 memperlihatkan mekanisme penolakan akses terhadap berkas sensitif, "
     "yaitu berkas yang namanya diawali titik dan berkas dengan ekstensi kode sumber. Mekanisme "
     "ini diperlukan karena direktori penyajian berada di dalam direktori repositori, sehingga "
     "tanpa penolakan eksplisit berkas metadata repositori dapat diakses oleh publik.")

code_block(doc, [
    'if any(part.startswith(".") for part in rel.split("/")):',
    '    return None                      # blokir .git, .env, dan sejenisnya',
    'if not os.path.isfile(path):',
    '    return None                      # tidak ada penelusuran direktori',
    'if os.path.splitext(path)[1].lower() in BLOCKED_EXT:',
    '    return None                      # blokir .py, .md, .sh, .log',
    'return path',
])

add_caption(doc, "Kode Program 3.1 Penolakan akses berkas sensitif pada lapisan penyajian",
            space_before=2, space_after=8)

body(doc,
     "Kode pada Kode Program 3.2 memperlihatkan pemampatan gzip yang diterapkan hanya apabila "
     "klien menyatakan dukungan melalui header Accept-Encoding dan jenis berkasnya termasuk "
     "jenis yang dapat dimampatkan. Pemampatan ini menurunkan ukuran berkas HTML dari 49.573 "
     "bita menjadi 13.002 bita, atau sebesar 73,8 persen, sehingga waktu muat pada jaringan "
     "seluler menjadi lebih singkat.")

code_block(doc, [
    'enc = self.headers.get("Accept-Encoding", "")',
    'if "gzip" in enc and ext in COMPRESSIBLE:',
    '    body = gzip.compress(raw, compresslevel=6)',
    '    self.send_header("Content-Encoding", "gzip")',
    '    self.send_header("Vary", "Accept-Encoding")',
])

add_caption(doc, "Kode Program 3.2 Pemampatan gzip bersyarat pada lapisan penyajian",
            space_before=2, space_after=8)

body(doc,
     "Kode pada Kode Program 3.3 memperlihatkan pengikatan nilai total luas ke elemen halaman. "
     "Potongan kode ini ditampilkan karena pada versi sebelumnya terdapat ketidaksesuaian nama "
     "kunci antara struktur data dan kode penyajian, yaitu kunci total_ha digunakan padahal "
     "struktur data menyediakan kunci extent_ha. Akibatnya halaman menampilkan teks tidak "
     "terdefinisi dan nilai NaN. Temuan ini terdeteksi melalui pengujian antarmuka dan telah "
     "diperbaiki.")

code_block(doc, [
    'const t = DATA.total;',
    'document.getElementById("legend-total").textContent =',
    '  t.extent_ha.toLocaleString("id-ID") + " ha";',
])

add_caption(doc, "Kode Program 3.3 Pengikatan nilai total luas pada halaman peta",
            space_before=2, space_after=8)

# --------------------------------------------------------------- 3.4
h2(doc, "3.4 Pengujian Hasil Capstone Project")

body(doc,
     "Pengujian dilakukan untuk memvalidasi fungsionalitas, keandalan, dan efektivitas sistem. "
     "Enam jenis pengujian dilaksanakan, yaitu pengujian unit, fungsional, usability, keamanan, "
     "performa, dan kompatibilitas. Seluruh pengujian dijalankan terhadap server yang sama "
     "dengan konfigurasi produksi pada lingkungan yang dijelaskan pada Tabel 3.7, dan setiap "
     "skrip pengujian dapat dijalankan ulang untuk memverifikasi hasilnya.")

add_caption(doc, "Tabel 3.7 Lingkungan dan alat pengujian", space_before=8)
add_table(
    doc,
    ["Komponen", "Spesifikasi"],
    [
        ["Sistem operasi", "Ubuntu 26.04 LTS"],
        ["Prosesor dan memori", "4 vCPU, 7,8 GB RAM"],
        ["Runtime", "Python 3.11.16"],
        ["Peramban pengujian", "Chromium headless melalui Playwright"],
        ["Pustaka pengujian", "python-docx, Playwright, gzip, ssl"],
        ["Alat bantu", "curl, openssl, ss"],
        ["Lingkungan penyajian", "serve.py pada port 8094"],
        ["Ukuran layar uji", "360x640, 768x1024, 1440x900 piksel"],
    ],
    widths=[5.0, 10.5],
)

h3(doc, "3.4.1 Unit Testing")

body(doc,
     "Pengujian unit dilakukan untuk memverifikasi konsistensi data dan kebenaran perhitungan "
     "agregat. Pengujian ini tidak melibatkan peramban maupun jaringan, sehingga hasilnya "
     "sepenuhnya deterministik. Sebanyak 23 pemeriksaan dijalankan dan seluruhnya lulus. "
     "Ringkasan pengujian disajikan pada Tabel 3.8.")

add_caption(doc, "Tabel 3.8 Hasil unit testing konsistensi data", space_before=8)
add_table(
    doc,
    ["No", "Pemeriksaan", "Jumlah", "Lulus", "Gagal"],
    [
        ["1", "Jumlah kelas per provinsi sama dengan total provinsi", "10", "10", "0"],
        ["2", "Jumlah total provinsi sama dengan total nasional", "1", "1", "0"],
        ["3", "Persentase kelas dapat dihitung ulang dari luas", "3", "3", "0"],
        ["4", "Rasio PMN dapat dihitung ulang dari luas", "1", "1", "0"],
        ["5", "Nilai per provinsi sama dengan berkas sumber", "10", "10", "0"],
        ["6", "Tidak ada nilai negatif atau kosong", "5", "5", "0"],
        ["7", "Jumlah overlay sama dengan jumlah provinsi", "1", "1", "0"],
        ["8", "Semua berkas overlay benar-benar ada", "20", "20", "0"],
        ["Total", "", "23", "23", "0"],
    ],
    widths=[1.1, 9.0, 1.9, 1.7, 1.8],
    align_center_cols=[0, 2, 3, 4],
)

body(doc,
     "Seluruh pemeriksaan lulus, yang berarti tidak terdapat ketidaksesuaian antara angka yang "
     "ditampilkan pada dashboard dengan berkas sumber. Pemeriksaan nomor 2 memastikan bahwa "
     "penjumlahan sepuluh provinsi menghasilkan tepat 621.219,2 hektare, dan pemeriksaan nomor "
     "5 memastikan bahwa setiap nilai provinsi identik dengan berkas hasil pengolahan.")

h3(doc, "3.4.2 Functional Testing")

body(doc,
     "Pengujian fungsional dilakukan untuk memastikan setiap fungsi yang dijanjikan oleh "
     "spesifikasi benar-benar tersedia pada sistem. Pengujian dijalankan dengan permintaan HTTP "
     "langsung ke server dan dengan pembacaan struktur halaman. Sebanyak 35 pemeriksaan "
     "dijalankan dan seluruhnya lulus. Ringkasan disajikan pada Tabel 3.9.")

add_caption(doc, "Tabel 3.9 Hasil functional testing", space_before=8)
add_table(
    doc,
    ["No", "Kelompok uji", "Skenario", "Jumlah", "Hasil"],
    [
        ["1", "Akses halaman", "Halaman utama mengembalikan status 200", "1", "Lulus"],
        ["2", "Struktur navigasi", "Lima bagian halaman dan lima tautan navigasi tersedia",
         "10", "Lulus"],
        ["3", "Pemuatan pustaka", "CSS dan JavaScript Leaflet termuat dari CDN", "2", "Lulus"],
        ["4", "Wadah peta", "Elemen wadah peta tersedia pada markup", "1", "Lulus"],
        ["5", "Tabel ringkasan", "Tabel ringkasan terbentuk pada markup", "1", "Lulus"],
        ["6", "Endpoint data", "Empat endpoint JSON dan GeoJSON valid", "4", "Lulus"],
        ["7", "Aset gambar", "Empat aset gambar utama tersedia", "4", "Lulus"],
        ["8", "Manifes overlay", "Manifes overlay dapat diuraikan", "1", "Lulus"],
        ["9", "Responsif", "Meta viewport dan minimal tiga breakpoint", "4", "Lulus"],
        ["10", "Kebersihan markup", "Tidak ada Flash, marquee, atau font deprecated", "3", "Lulus"],
        ["11", "Konsistensi lintas agen", "Markup identik untuk tiga user agent", "3", "Lulus"],
        ["12", "Pemampatan", "gzip dinegosiasikan dan di bawah 40 persen ukuran asli", "2",
         "Lulus"],
        ["Total", "", "", "35", "Lulus"],
    ],
    widths=[1.1, 3.6, 7.2, 1.6, 2.0],
    align_center_cols=[0, 3, 4],
)

body(doc,
     "Selain pengujian di atas, dilakukan pengujian interaksi pada peramban sungguhan. "
     "Penyaring provinsi diuji dengan memilih Provinsi Riau, dan sistem terbukti memuat berkas "
     "overlay yang benar, yaitu riau_health.png, serta memperbarui nilai yang ditampilkan tanpa "
     "memuat ulang halaman. Daftar pilihan penyaring memuat sebelas opsi, terdiri atas satu "
     "opsi kosong dan sepuluh provinsi.")

h3(doc, "3.4.3 Usability Testing")

body(doc,
     "Pengujian usability dilakukan secara heuristik dengan mengukur kriteria yang bersifat "
     "objektif pada halaman yang dirender, bukan melalui sesi pengguna akhir. Pendekatan ini "
     "dipilih karena keterbatasan ketersediaan responden, sehingga hasilnya harus dibaca "
     "sebagai evaluasi ahli dan bukan sebagai ukuran kepuasan pengguna. Kriteria dan hasil "
     "pengukuran disajikan pada Tabel 3.10.")

add_caption(doc, "Tabel 3.10 Hasil usability testing heuristik", space_before=8)
add_table(
    doc,
    ["No", "Kriteria", "Ambang", "Hasil", "Status"],
    [
        ["1", "Kedalaman navigasi ke setiap halaman", "maksimal 1 klik", "1 klik", "Lulus"],
        ["2", "Jumlah item navigasi utama", "maksimal 7 item", "5 item", "Lulus"],
        ["3", "Rasio kontras teks utama", "minimal 4,5:1", "6,36:1", "Lulus"],
        ["4", "Ukuran huruf teks isi", "minimal 12 px", "13,5 px", "Lulus"],
        ["5", "Ukuran huruf terkecil", "minimal 12 px", "11 px", "Catatan"],
        ["6", "Ukuran target sentuh terkecil", "minimal 44 px", "40 px", "Catatan"],
        ["7", "Gulir horizontal pada layar 360 px", "tidak ada", "tidak ada", "Lulus"],
    ],
    widths=[1.1, 6.4, 3.4, 2.6, 2.0],
    align_center_cols=[0, 2, 3, 4],
)

body(doc,
     "Lima dari tujuh kriteria terpenuhi. Dua kriteria memperoleh catatan, yaitu ukuran huruf "
     "terkecil sebesar 11 piksel dan ukuran target sentuh terkecil sebesar 40 piksel. Kedua "
     "nilai tersebut berada sedikit di bawah rekomendasi, namun hanya berlaku pada teks "
     "keterangan sekunder dan tombol kendali peta, bukan pada teks isi utama. Perbaikan pada "
     "kedua aspek ini diusulkan sebagai pekerjaan lanjutan.")

h3(doc, "3.4.4 Security Testing")

body(doc,
     "Pengujian keamanan dilakukan dengan membandingkan konfigurasi server statis bawaan "
     "Python terhadap konfigurasi server yang telah dikeraskan. Pengujian mencakup percobaan "
     "akses terhadap berkas sensitif, pemeriksaan header keamanan, dan pemeriksaan penanganan "
     "metode HTTP. Hasil perbandingan disajikan pada Tabel 3.11.")

add_caption(doc, "Tabel 3.11 Hasil security testing sebelum dan sesudah pengerasan",
            space_before=8)
add_table(
    doc,
    ["No", "Skenario", "Sebelum", "Sesudah", "Status"],
    [
        ["1", "Akses /.git/config", "200 (terbuka)", "404", "Diperbaiki"],
        ["2", "Akses /.git/HEAD", "200 (terbuka)", "404", "Diperbaiki"],
        ["3", "Daftar isi direktori /data/", "200 (terbuka)", "404", "Diperbaiki"],
        ["4", "Akses /serve.py", "200 (terbuka)", "404", "Diperbaiki"],
        ["5", "Akses /README.md", "200 (terbuka)", "404", "Diperbaiki"],
        ["6", "Header X-Content-Type-Options", "tidak ada", "nosniff", "Diperbaiki"],
        ["7", "Header X-Frame-Options", "tidak ada", "SAMEORIGIN", "Diperbaiki"],
        ["8", "Header Referrer-Policy", "tidak ada", "ada", "Diperbaiki"],
        ["9", "Header Content-Security-Policy", "tidak ada", "ada", "Diperbaiki"],
        ["10", "Header Strict-Transport-Security", "tidak ada", "ada", "Diperbaiki"],
        ["11", "Metode POST dan TRACE", "501", "501", "Sesuai"],
        ["12", "Akses /data.json (data publik)", "200", "200", "Sesuai"],
    ],
    widths=[1.1, 6.2, 3.4, 3.0, 1.8],
    align_center_cols=[0, 2, 3, 4],
)

body(doc,
     "Pada konfigurasi awal, lima berkas sensitif dapat diakses publik. Yang paling serius "
     "adalah keterbukaan direktori .git yang memungkinkan rekonstruksi riwayat repositori dan "
     "kode sumber, serta keterbukaan daftar isi direktori data yang memungkinkan pengunduhan "
     "berkas mentah. Setelah pengerasan, kelima akses tersebut menghasilkan status 404 dan "
     "kelima header keamanan tersedia. Temuan ini menunjukkan bahwa penggunaan server statis "
     "bawaan Python untuk keperluan produksi tidak memadai, karena server tersebut tidak "
     "memisahkan direktori penyajian dari direktori kerja dan tidak mengirim header keamanan "
     "apa pun.")

h3(doc, "3.4.5 Performance Testing")

body(doc,
     "Pengujian performa dilakukan dengan mengukur waktu tanggap dan ukuran muatan pada tujuh "
     "kali pengulangan, kemudian diambil nilai median agar hasil tidak terpengaruh oleh "
     "pencilan. Pengukuran dilakukan pada server lokal tanpa jaringan luar agar variasi jaringan "
     "tidak mengaburkan hasil. Hasil pengukuran disajikan pada Tabel 3.12.")

add_caption(doc, "Tabel 3.12 Hasil performance testing", space_before=8)
add_table(
    doc,
    ["No", "Sumber daya", "Waktu tanggap (ms)", "Ukuran (bita)"],
    [
        ["1", "/ (HTML)", "1,0", "49.573"],
        ["2", "/data.json", "0,8", "3.260"],
        ["3", "/prov_overlays.json", "0,8", "3.151"],
        ["4", "/assets/sumatra_health_overlay.png", "0,9", "114.256"],
        ["5", "/assets/sumatra_extent_overlay.png", "0,9", "88.051"],
        ["6", "/assets/provinsi_sumatera.geojson", "1,5", "904.068"],
        ["Total muatan awal", "", "1,0", "1.162.359"],
    ],
    widths=[1.1, 7.0, 4.0, 3.4],
    align_center_cols=[0, 2, 3],
)

body(doc,
     "Waktu tanggap seluruh sumber daya berada di bawah 2 milidetik pada server lokal. Muatan "
     "awal sebesar 1.162.359 bita didominasi oleh berkas GeoJSON batas administrasi yang "
     "berukuran 904.068 bita, atau 77,8 persen dari total. Berkas HTML dimampatkan dengan gzip "
     "dari 49.573 bita menjadi 13.002 bita, yaitu 26,2 persen dari ukuran asli. Berkas GeoJSON "
     "belum dimampatkan karena disajikan sebagai berkas statis dengan pemampatan yang bergantung "
     "pada konfigurasi server. Pengukuran pada peramban menunjukkan waktu DOMContentLoaded "
     "sebesar 155 milidetik, waktu muat penuh 177 milidetik, 39 permintaan, dan muatan "
     "terkompresi 1.434 kilobita pada kunjungan pertama. Pada kunjungan berikutnya, dengan "
     "memanfaatkan cache, waktu muat turun menjadi 29 milidetik.")

h3(doc, "3.4.6 Compatibility Testing")

body(doc,
     "Pengujian kompatibilitas dilakukan dengan merender lima halaman pada tiga ukuran layar "
     "menggunakan Chromium headless. Setiap rendering diperiksa terhadap tiga kondisi, yaitu "
     "tidak adanya galat pada konsol, tidak adanya teks tidak terdefinisi atau NaN yang tampil "
     "pada halaman, dan tidak adanya gulir horizontal. Selain itu diperiksa jumlah petak peta "
     "yang berhasil dimuat. Hasil pengujian disajikan pada Tabel 3.13.")

add_caption(doc, "Tabel 3.13 Hasil compatibility testing", space_before=8)
add_table(
    doc,
    ["No", "Ukuran layar", "Halaman", "Galat konsol", "Teks rusak", "Gulir horizontal"],
    [
        ["1", "360 x 640", "5", "0", "0", "Tidak ada"],
        ["2", "768 x 1024", "5", "0", "0", "Tidak ada"],
        ["3", "1440 x 900", "5", "0", "0", "Tidak ada"],
        ["Total", "15 rendering", "", "0", "0", ""],
    ],
    widths=[1.0, 3.2, 2.1, 2.9, 2.9, 3.4],
    align_center_cols=[0, 1, 2, 3, 4, 5],
)

body(doc,
     "Seluruh 51 pemeriksaan antarmuka lulus. Pada halaman peta, keenam belas petak peta yang "
     "diminta berhasil dimuat tanpa galat. Pengujian juga mengungkap dua cacat yang kemudian "
     "diperbaiki, yaitu kebijakan keamanan konten yang terlalu ketat sehingga memblokir "
     "pemuatan font dan petak peta, serta kesalahan nama kunci data yang menyebabkan teks tidak "
     "terdefinisi dan NaN muncul pada halaman Beranda dan Ringkasan.")

h3(doc, "3.4.7 Rekapitulasi Hasil Pengujian")

body(doc,
     "Rekapitulasi seluruh pengujian disajikan pada Tabel 3.14. Dari total 135 pemeriksaan yang "
     "dijalankan, 133 lulus dan 2 memperoleh catatan tanpa kegagalan fungsional.")

add_caption(doc, "Tabel 3.14 Rekapitulasi hasil pengujian", space_before=8)
add_table(
    doc,
    ["No", "Jenis pengujian", "Jumlah pemeriksaan", "Lulus", "Catatan", "Gagal"],
    [
        ["1", "Unit testing", "23", "23", "0", "0"],
        ["2", "Functional testing", "35", "35", "0", "0"],
        ["3", "Usability testing", "7", "5", "2", "0"],
        ["4", "Security testing", "12", "12", "0", "0"],
        ["5", "Performance testing", "7", "7", "0", "0"],
        ["6", "Compatibility testing", "51", "51", "0", "0"],
        ["Total", "", "135", "133", "2", "0"],
    ],
    widths=[1.1, 4.6, 3.6, 2.0, 2.2, 1.8],
    align_center_cols=[0, 2, 3, 4, 5],
)

body(doc,
     "Secara keseluruhan sistem dinyatakan memenuhi kebutuhan fungsional yang ditetapkan, "
     "dengan dua catatan perbaikan pada aspek usability yang bersifat minor. Pengujian keamanan "
     "menghasilkan perbaikan yang bersifat material, yaitu penutupan lima jalur akses terhadap "
     "berkas sensitif. Pengujian juga menemukan tiga cacat yang telah diperbaiki sebelum "
     "laporan ini disusun, yaitu kesalahan nama kunci data yang menghasilkan teks tidak "
     "terdefinisi, kebijakan keamanan konten yang memblokir font dan petak peta, dan "
     "ketidaksesuaian nilai total pada legenda peta.")

body(doc,
     "Terdapat tiga keterbatasan pengujian yang perlu dinyatakan secara terbuka. Pertama, "
     "pengujian usability belum melibatkan pengguna akhir sehingga belum mengukur kepuasan atau "
     "kemudahan penggunaan secara empiris. Kedua, pengujian performa dilakukan pada server lokal "
     "tanpa jaringan luar, sehingga belum mencerminkan latensi yang dialami pengguna melalui "
     "jaringan publik. Ketiga, pengujian keamanan bersifat terbatas pada permukaan serangan "
     "lapisan penyajian statis dan belum mencakup pengujian penetrasi yang menyeluruh.")

doc.save(OUT)
print("saved", OUT)
