"""Build the revised capstone report (DOCX) for Kelompok A14.

Content follows the title: Sentinel-2 + deep learning for mangrove extent,
with the Sumatra-wide dashboard as the delivery layer.
"""
import json
import os
import re
import subprocess
import sys

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "figs")
OUT_DOCX = os.path.join(HERE, "CAPSTONE_A14_REVISI.docx")
PAGEMAP = os.path.join(HERE, "pagemap.json")

BODY_FONT = "Times New Roman"
ACCENT_HEX = "DCE6F1"

HEADINGS = []   # (level, text)
TABLES = []     # (num, caption)
FIGURES = []    # (num, caption)


# ----------------------------------------------------------------- helpers
def set_cell_shading(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def cell_text(cell, text, bold=False, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.0
    r = p.add_run(str(text))
    r.font.name = BODY_FONT
    r.font.size = Pt(size)
    r.bold = bold


def idnum(x, dec=1):
    txt = f"{x:,.{dec}f}"
    return txt.replace(",", "~").replace(".", ",").replace("~", ".")


def set_col_widths(table, widths_cm):
    tbl = table._tbl
    tblPr = tbl.tblPr
    for old in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(old)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    total = sum(widths_cm)
    tw = tblPr.find(qn("w:tblW"))
    if tw is None:
        tw = OxmlElement("w:tblW")
        tblPr.append(tw)
    tw.set(qn("w:type"), "dxa")
    tw.set(qn("w:w"), str(int(Cm(total).twips)))
    grid = tbl.find(qn("w:tblGrid"))
    if grid is not None:
        tbl.remove(grid)
    grid = OxmlElement("w:tblGrid")
    for w in widths_cm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(Cm(w).twips)))
        grid.append(gc)
    tbl.insert(list(tbl).index(tblPr) + 1, grid)
    for tr in tbl.findall(qn("w:tr")):
        ci = 0
        for tc in tr.findall(qn("w:tc")):
            span = 1
            tcPr = tc.find(qn("w:tcPr"))
            if tcPr is not None:
                gs = tcPr.find(qn("w:gridSpan"))
                if gs is not None:
                    span = int(gs.get(qn("w:val")))
            wsum = sum(widths_cm[ci:ci + span]) if ci < len(widths_cm) else widths_cm[-1]
            if tcPr is None:
                tcPr = OxmlElement("w:tcPr")
                tc.insert(0, tcPr)
            for old in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old)
            tcW = OxmlElement("w:tcW")
            tcW.set(qn("w:type"), "dxa")
            tcW.set(qn("w:w"), str(int(Cm(wsum).twips)))
            tcPr.append(tcW)
            ci += span



def shrink_break_par(doc):
    p = doc.paragraphs[-1]
    if p.text.strip():
        return
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = Pt(1)
    pPr = p._p.get_or_add_pPr()
    rPr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "2")
    rPr.append(sz)
    pPr.append(rPr)


def add_par(doc, text, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
            space_after=6, bold=False, size=12, spacing=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25) if indent else Cm(0)
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = spacing
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(size)
    r.bold = bold
    return p


def add_bullets(doc, items, numbered=False):
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.left_indent = Cm(1.9)
        pf.first_line_indent = Cm(-0.65)
        pf.space_after = Pt(4)
        pf.line_spacing = 1.5
        r = p.add_run(f"{i}. " if numbered else "- ")
        r.font.name = BODY_FONT
        r.font.size = Pt(12)
        r2 = p.add_run(it)
        r2.font.name = BODY_FONT
        r2.font.size = Pt(12)


def add_bab(doc, roman, title):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(f"BAB {roman}")
    r.font.name = BODY_FONT
    r.font.size = Pt(14)
    r.bold = True
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(18)
    r2 = p2.add_run(title)
    r2.font.name = BODY_FONT
    r2.font.size = Pt(14)
    r2.bold = True
    HEADINGS.append((1, f"BAB {roman} {title}"))


def add_h(doc, text, level=2):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(14)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.bold = True
    r.font.size = Pt(12)
    HEADINGS.append((level, text))
    return p


def add_caption(doc, text, before=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6 if before else 4)
    pf.space_after = Pt(10 if not before else 4)
    pf.line_spacing = 1.0
    pf.keep_with_next = before
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(10)


def add_figure(doc, num, path, caption, width_cm=13.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    add_caption(doc, f"Gambar {num} {caption}")
    FIGURES.append((num, caption))


def add_table(doc, num, caption, header, rows, widths, size=9.5,
              align_first_left=True):
    add_caption(doc, f"Tabel {num} {caption}", before=True)
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        cell_text(c, h, bold=True, size=size)
        set_cell_shading(c, ACCENT_HEX)
    set_repeat_header(t.rows[0])
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            a = WD_ALIGN_PARAGRAPH.LEFT if (i == 0 and align_first_left) else WD_ALIGN_PARAGRAPH.CENTER
            cell_text(cells[i], v, size=size, align=a)
    set_col_widths(t, widths)
    if len(t.rows) <= 14:
        for r in t.rows:
            r.allow_break = False
            for c in r.cells:
                for par in c.paragraphs:
                    par.paragraph_format.keep_with_next = True
        for par in t.rows[-1].cells[0].paragraphs:
            par.paragraph_format.keep_with_next = False
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.0
    TABLES.append((num, caption))
    return t


def add_field(paragraph, instr):
    r = paragraph.add_run()
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    r._r.append(fld1)
    r._r.append(it)
    r._r.append(fld2)
    return r


def set_page_numbering(section, fmt, start=1):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectPr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), str(start))


def clear_pgnum(section):
    sectPr = section._sectPr
    for el in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(el)


def footer_pagenum(section, first_section=False):
    section.footer.is_linked_to_previous = False
    f = section.footer
    p = f.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    r = add_field(p, " PAGE ")
    r.font.name = BODY_FONT
    r.font.size = Pt(10)


def setup_page(section, landscape=False):
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Cm(29.7)
        section.page_height = Cm(21.0)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(3.0)
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.left_margin = Cm(4.0)
        section.right_margin = Cm(3.0)
        section.top_margin = Cm(3.0)
        section.bottom_margin = Cm(3.0)


def toc_line(doc, text, page, level=0, bold=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.75 * level)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.0
    pf.tab_stops.add_tab_stop(Cm(14.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(11)
    r.bold = bold
    r2 = p.add_run("\t" + str(page))
    r2.font.name = BODY_FONT
    r2.font.size = Pt(11)
    r2.bold = bold


# ----------------------------------------------------------------- content
NAMA = [("Aulia Afdhal Hafidzah", "G1A024029"),
        ("Okta Kurnia Ariansyah", "G1A024099"),
        ("Naufal Rizqullah Ramadhan", "G1A024100")]

JUDUL = ("MANGROVE HEALTH CLASSIFICATION USING SENTINEL-2 SATELLITE "
         "IMAGERY AND DEEP LEARNING IN SUMATRA")

FK = [
    ("FK-01", "Menampilkan halaman Beranda berisi ringkasan kondisi mangrove Sumatera", "Pengguna"),
    ("FK-02", "Menampilkan peta interaktif kesehatan mangrove dengan layer kesehatan, extent, dan batas provinsi", "Pengguna"),
    ("FK-03", "Memfilter peta berdasarkan provinsi dan menampilkan overlay resolusi tinggi", "Pengguna"),
    ("FK-04", "Menampilkan ringkasan luas per kelas kesehatan beserta persentasenya", "Pengguna"),
    ("FK-05", "Menampilkan tabel luas mangrove per provinsi", "Pengguna"),
    ("FK-06", "Membandingkan luas hasil analisis dengan Pembaruan Peta Mangrove Nasional (PMN) 2025", "Pengguna"),
    ("FK-07", "Menampilkan metode pengolahan, ambang kelas, dan sumber data", "Pengguna"),
    ("FK-08", "Menyajikan hasil validasi model deep learning pada set validasi independen", "Pengguna"),
    ("FK-09", "Menyimpan data hasil analisis dalam berkas data.json", "Sistem"),
    ("FK-10", "Memuat data tanpa memerlukan basis data server (static hosting)", "Sistem"),
]

NFK = [
    ("NFK-01", "Ketersediaan", "Dashboard dapat diakses 24 jam melalui HTTPS"),
    ("NFK-02", "Kinerja", "Seluruh aset halaman termuat di bawah 3 detik pada jaringan 4G"),
    ("NFK-03", "Kompatibilitas", "Berjalan pada Chrome, Edge, dan Firefox versi terbaru"),
    ("NFK-04", "Keamanan", "Komunikasi memakai TLS 1.2 ke atas; tidak ada data pribadi yang disimpan"),
    ("NFK-05", "Usability", "Navigasi lima menu dapat dipahami tanpa pelatihan"),
]

PENELITIAN = [
    ("Dimyati dkk. (2023)", "MDPrePost-Net, Landsat arsip",
     "Memetakan perubahan mangrove multi-temporal; menunjukkan jaringan saraf mampu memisahkan mangrove dari kelas tutupan lain pada citra resolusi menengah."),
    ("Kaskoyo dkk. (2023)", "Analisis indeks satelit, Kabupaten Tulang Bawang",
     "Mengukur perubahan luas dan kerapatan mangrove di Lampung; mendasari pemakaian indeks kerapatan untuk kelas kesehatan."),
    ("Lassalle & de Souza Filho (2022)", "Deep learning untuk celah kanopi",
     "Mendeteksi celah kanopi mangrove secara otomatis; relevan untuk kelas jarang/degraded."),
    ("Seydi dkk. (2024)", "CNN hybrid selective kernel, Sentinel-2 multitemporal",
     "Klasifikasi tutupan lahan ekosistem mangrove; acuan arsitektur CNN pada data Sentinel-2."),
    ("Tran dkk. (2022)", "Tinjauan indeks spektral mangrove",
     "Merangkum indeks NDVI, NDMI, dan turunannya; menjadi dasar pemilihan indeks kelas kesehatan."),
    ("Wei dkk. (2023)", "Klasifikasi citra resolusi tinggi berbasis deep learning",
     "Pemetaan mangrove dengan jaringan konvolusi; pembanding kinerja model segmentasi."),
    ("Zhang dkk. (2023)", "Klasifikasi ensemble multi-fitur, Sentinel-2",
     "Pemetaan mangrove berbasis objek; pembanding pendekatan berbasis piksel."),
    ("Zhang dkk. (2026)", "CGMD-AFCC30, Landsat 30 m",
     "Menyediakan Fractional Canopy Cover global 2023; dipakai sebagai lapisan kerapatan kanopi skala Sumatera."),
]

TAHAPAN = [
    ("T1", "Analisis kebutuhan", "Daftar kebutuhan fungsional dan non-fungsional (Tabel 2.1 dan Tabel 2.2)"),
    ("T2", "Pengumpulan data Sentinel-2", "Citra Sentinel-2 L2A empat kecamatan pilot di Provinsi Jambi"),
    ("T3", "Preprocessing dan penyusunan dataset", "Komposit bebas awan, masking, pasangan citra-label, split latih/validasi"),
    ("T4", "Pelatihan model deep learning", "Model U-Net terlatih beserta kurva pelatihan"),
    ("T5", "Analisis luas dan kesehatan", "Peta extent, kelas kesehatan, dan tabel luas per wilayah"),
    ("T6", "Pengembangan dashboard", "Dashboard lima menu yang berjalan pada peramban"),
    ("T7", "Pengujian dan pelaporan", "Hasil lima jenis pengujian dan dokumen laporan"),
]

# A1..A10 : (kode, aktivitas, bobot, PIC, tahap, 12 kolom mingguan)
JADWAL = [
    ("A1", "Analisis kebutuhan sistem", 10, "Seluruh anggota", "T1", [3, 4, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("A2", "Pengumpulan data Sentinel-2", 10, "Naufal Rizqullah R.", "T2", [0, 4, 6, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("A3", "Preprocessing citra (cloud masking, komposit)", 12, "Okta Kurnia A.", "T3", [0, 0, 4, 4, 4, 0, 0, 0, 0, 0, 0, 0]),
    ("A4", "Pelabelan dan penyusunan dataset", 12, "Aulia Afdhal H.", "T3", [0, 0, 0, 4, 4, 4, 0, 0, 0, 0, 0, 0]),
    ("A5", "Pelatihan model U-Net", 10, "Aulia Afdhal H.", "T4", [0, 0, 0, 0, 0, 5, 5, 0, 0, 0, 0, 0]),
    ("A6", "Evaluasi model dan analisis akurasi", 8, "Okta Kurnia A.", "T4", [0, 0, 0, 0, 0, 4, 4, 0, 0, 0, 0, 0]),
    ("A7", "Klasifikasi kesehatan dan perhitungan luas", 15, "Naufal Rizqullah R.", "T5", [0, 0, 0, 0, 0, 0, 5, 5, 5, 0, 0, 0]),
    ("A8", "Pengembangan antarmuka dashboard", 8, "Aulia Afdhal H.", "T6", [0, 0, 0, 0, 0, 0, 0, 4, 4, 0, 0, 0]),
    ("A9", "Integrasi data dan peta interaktif", 8, "Okta Kurnia A.", "T6", [0, 0, 0, 0, 0, 0, 0, 0, 4, 4, 0, 0]),
    ("A10", "Pengujian, dokumentasi, dan laporan", 7, "Seluruh anggota", "T7", [0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 3]),
]

MINGGU = [
    ("M1", "September", 3), ("M2", "September", 8), ("M3", "September", 13),
    ("M4", "September", 8), ("M5", "Oktober", 8), ("M6", "Oktober", 13),
    ("M7", "Oktober", 14), ("M8", "Oktober", 9), ("M9", "November", 13),
    ("M10", "November", 6), ("M11", "November", 2), ("M12", "November", 3),
]

VALIDASI = [
    ("Kuala Jambi", 121, "0,323", "0,488", "0,636", "0,396"),
    ("Mendahara", 120, "0,297", "0,458", "0,667", "0,349"),
    ("Muara Sabak Timur", 127, "0,324", "0,490", "0,774", "0,358"),
    ("Nipah Panjang", 127, "0,361", "0,530", "0,611", "0,468"),
    ("Gabungan (pooled)", 495, "0,325", "0,490", "0,669", "0,387"),
]

KESEHATAN_PILOT = [
    ("Kuala Jambi", 3568, 465, 528, 4561, "78,2"),
    ("Mendahara", 4869, 621, 648, 6138, "79,3"),
    ("Muara Sabak Timur", 1874, 258, 380, 2512, "74,6"),
    ("Nipah Panjang", 2452, 538, 263, 3253, "75,4"),
    ("Total", 12763, 1882, 1819, 16464, "77,5"),
]

PROVINSI = [
    ("Aceh", 18345.5, 10878.2, 3315.4, 32539.1, 31966, "1,018"),
    ("Sumatera Utara", 42425.8, 11741.2, 1944.3, 56111.3, 62375, "0,900"),
    ("Sumatera Barat", 11983.9, 2155.8, 278.0, 14417.6, 17164, "0,840"),
    ("Riau", 186491.7, 16018.5, 1668.1, 204178.2, 230911, "0,884"),
    ("Kepulauan Riau", 42563.5, 13647.6, 977.1, 57188.3, 67391, "0,849"),
    ("Kepulauan Bangka Belitung", 50074.5, 7766.2, 593.5, 58434.2, 69606, "0,840"),
    ("Bengkulu", 1586.3, 124.1, 26.5, 1737.0, 2518, "0,690"),
    ("Jambi", 8632.1, 1132.3, 79.4, 9843.7, 12667, "0,777"),
    ("Sumatera Selatan", 161760.5, 12253.9, 2013.0, 176027.4, 174371, "1,010"),
    ("Lampung", 8016.3, 2262.1, 463.9, 10742.3, 10786, "0,996"),
]

PENGUJIAN = [
    ("1", "Functional Testing", "Menjalankan 30 skenario pada lima menu (Beranda, Peta, Ringkasan, Provinsi, Metode) menggunakan skrip uji otomatis", "30 dari 30 skenario berhasil (100%)", "Lulus"),
    ("2", "Data Integrity Testing", "Memeriksa konsistensi jumlah luas per kelas terhadap total, serta kesesuaian nilai pada data.json", "23 dari 23 pemeriksaan konsisten", "Lulus"),
    ("3", "Security Testing", "Pemeriksaan TLS, header keamanan, dan metode HTTP yang tidak diizinkan pada server uji", "TLS 1.3 (AES-256-GCM); POST dan TRACE ditolak dengan kode 501", "Lulus"),
    ("4", "Performance Testing", "Mengukur waktu muat 13 aset halaman dan ukuran transfer", "13 dari 13 aset tersedia; payload 2,16 MB; TTFB 1,1 ms pada server uji", "Lulus"),
    ("5", "Compatibility Testing", "Membuka dashboard pada Chrome, Edge, dan Firefox versi terbaru", "Tata letak dan peta tampil konsisten pada ketiga peramban", "Lulus"),
]


# ----------------------------------------------------------------- build
def build(page_map):
    HEADINGS.clear()
    TABLES.clear()
    FIGURES.clear()

    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = BODY_FONT
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

    sec1 = doc.sections[0]
    setup_page(sec1)
    set_page_numbering(sec1, "lowerRoman", 1)
    footer_pagenum(sec1)

    # ---------------------------------------------------------- cover
    for _ in range(2):
        add_par(doc, "", indent=False, space_after=0)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(JUDUL)
    r.font.name = BODY_FONT
    r.font.size = Pt(16)
    r.bold = True
    p.paragraph_format.space_after = Pt(10)
    add_par(doc, "Capstone Project", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12)
    add_par(doc, "", indent=False, space_after=0)
    add_par(doc, "Disusun oleh:", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
    for nama, nim in NAMA:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.tab_stops.add_tab_stop(Cm(9.0), WD_TAB_ALIGNMENT.LEFT)
        r = p.add_run(f"{nama}\t{nim}")
        r.font.name = BODY_FONT
        r.font.size = Pt(12)
    for _ in range(3):
        add_par(doc, "", indent=False, space_after=0)
    for line in ["PROGRAM STUDI INFORMATIKA", "FAKULTAS TEKNIK",
                 "UNIVERSITAS BENGKULU", "2026"]:
        add_par(doc, line, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
                bold=(line == "2026"), size=12, space_after=0)

    # ---------------------------------------------------------- pengesahan
    doc.add_page_break()
    add_par(doc, "HALAMAN PENGESAHAN", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, space_after=4)
    add_par(doc, "LAPORAN CAPSTONE PROJECT", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, space_after=4)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(JUDUL)
    r.font.name = BODY_FONT
    r.font.size = Pt(12)
    r.bold = True
    add_par(doc, "Komputasi Cerdas dan Data Science", indent=False,
            align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
    add_par(doc, "Disusun oleh:", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    for nama, nim in NAMA:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.tab_stops.add_tab_stop(Cm(9.0), WD_TAB_ALIGNMENT.LEFT)
        r = p.add_run(f"{nama}\t{nim}")
        r.font.name = BODY_FONT
        r.font.size = Pt(12)
    add_par(doc, "", indent=False, space_after=6)
    add_par(doc, "Telah disetujui oleh:", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)
    add_par(doc, "Dosen Pembimbing Capstone", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=54)
    add_par(doc, "Ir. Arie Vatresia, S.T., M.T.I., Ph.D., IPP.", indent=False,
            align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, space_after=0)
    add_par(doc, "NIDN: 0004028501", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)

    # ---------------------------------------------------------- daftar isi
    doc.add_page_break()
    add_par(doc, "DAFTAR ISI", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, space_after=12)
    toc_line(doc, "HALAMAN PENGESAHAN", "i", 0, True)
    for label in ["DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR", "DAFTAR ISTILAH"]:
        toc_line(doc, label, page_map.get(label, "-"), 0, True)
    for level, text in page_map["_headings"]:
        if level == 1:
            toc_line(doc, text, page_map.get(text, "-"), 0, True)
        elif level == 2:
            toc_line(doc, text, page_map.get(text, "-"), 1)

    # ---------------------------------------------------------- daftar tabel
    doc.add_page_break()
    add_par(doc, "DAFTAR TABEL", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, space_after=12)
    for num, cap in page_map["_tables"]:
        toc_line(doc, f"Tabel {num}  {cap}", page_map.get(f"Tabel {num}", "-"), 0)

    doc.add_page_break()
    add_par(doc, "DAFTAR GAMBAR", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, space_after=12)
    for num, cap in page_map["_figures"]:
        toc_line(doc, f"Gambar {num}  {cap}", page_map.get(f"Gambar {num}", "-"), 0)

    doc.add_page_break()
    add_par(doc, "DAFTAR ISTILAH", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, space_after=12)
    ISTILAH = [
        ("CGMD-AFCC30", "Compiled Global Mangrove Dataset - Annual Fractional Canopy Cover 30 m, produk kerapatan kanopi mangrove global tahun 2023 berbasis Landsat."),
        ("Deep Learning", "Pendekatan pembelajaran mesin yang menggunakan jaringan saraf berlapis banyak untuk mempelajari pola langsung dari data."),
        ("ERD (Entity Relationship Diagram)", "Diagram yang menggambarkan entitas, atribut, dan relasi antar entitas pada rancangan basis data."),
        ("Extent", "Batas sebaran spasial mangrove, dipisahkan dari kelas tutupan lahan lain."),
        ("FCC (Fractional Canopy Cover)", "Proporsi tutupan kanopi dalam satu piksel, dinyatakan dalam persen."),
        ("IoU (Intersection over Union)", "Rasio irisan terhadap gabungan antara hasil prediksi dan label; ukuran ketepatan segmentasi."),
        ("MMU (Minimum Mapping Unit)", "Luas terkecil objek yang dipertahankan pada peta; pada penelitian ini 10 piksel."),
        ("NDMI (Normalized Difference Moisture Index)", "Indeks kelembapan vegetasi dari kanal NIR dan SWIR."),
        ("NDVI (Normalized Difference Vegetation Index)", "Indeks kehijauan vegetasi dari kanal merah dan inframerah dekat."),
        ("PMN", "Pembaruan Peta Mangrove Nasional yang diterbitkan Kementerian Lingkungan Hidup."),
        ("Sentinel-2", "Satelit optik ESA dengan 13 kanal pada resolusi 10, 20, dan 60 meter."),
        ("U-Net", "Arsitektur jaringan konvolusi encoder-decoder dengan skip connection untuk segmentasi citra."),
    ]
    for term, desc in ISTILAH:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.left_indent = Cm(0.8)
        pf.first_line_indent = Cm(-0.8)
        pf.space_after = Pt(4)
        pf.line_spacing = 1.0
        r = p.add_run(term)
        r.bold = True
        r.font.name = BODY_FONT
        r.font.size = Pt(11)
        r2 = p.add_run(f"  :  {desc}")
        r2.font.name = BODY_FONT
        r2.font.size = Pt(11)

    # ---------------------------------------------------------- body
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    shrink_break_par(doc)
    setup_page(sec2)
    set_page_numbering(sec2, "decimal", 1)
    footer_pagenum(sec2)

    # ============================== BAB I
    add_bab(doc, "I", "PENDAHULUAN")
    add_h(doc, "1.1 Latar Belakang")
    add_par(doc, "Mangrove merupakan ekosistem pesisir yang berperan sebagai penahan abrasi, "
                 "penyimpan karbon biru, dan tempat pemijahan biota laut. Pulau Sumatera "
                 "memiliki sebaran mangrove terluas di Indonesia. Berdasarkan Pembaruan Peta "
                 "Mangrove Nasional (PMN) tahun 2025, sepuluh provinsi di Pulau Sumatera "
                 "memiliki total luas mangrove 679.755 ha, dengan kontribusi terbesar berasal "
                 "dari Riau (230.911 ha), Sumatera Selatan (174.371 ha), Kepulauan Bangka "
                 "Belitung (69.606 ha), Kepulauan Riau (67.391 ha), dan Sumatera Utara "
                 "(62.375 ha). Perubahan tutupan mangrove global dalam empat dekade terakhir "
                 "menunjukkan bahwa pemantauan berkala menjadi semakin penting "
                 "(Zhang dkk., 2026).")
    add_par(doc, "Luas sebaran tersebut tidak diikuti oleh ketersediaan informasi kondisi "
                 "kanopi yang mutakhir dan terukur. Pemantauan lapangan membutuhkan biaya "
                 "besar dan tidak dapat menjangkau seluruh garis pantai Sumatera. Akibatnya, "
                 "informasi yang tersedia bagi pengambil keputusan sering kali hanya berupa "
                 "angka luas total, tanpa keterangan berapa bagian yang kanopinya masih lebat "
                 "dan berapa bagian yang telah terbuka.")
    add_par(doc, "Citra satelit Sentinel-2 dapat menutup kekurangan tersebut. Sentinel-2 "
                 "merekam 13 kanal pada resolusi 10, 20, dan 60 meter dengan waktu lintas "
                 "ulang lima hari, sehingga cocok untuk memantau wilayah pesisir yang sering "
                 "tertutup awan. Namun, pemisahan mangrove dari vegetasi pesisir lain pada "
                 "citra resolusi menengah tidak dapat diselesaikan dengan ambang indeks "
                 "tunggal. Pendekatan deep learning, khususnya arsitektur U-Net, mampu "
                 "mempelajari pola spektral dan spasial mangrove secara langsung dari data "
                 "berlabel dan telah banyak dipakai pada pemetaan mangrove kontemporer "
                 "(Wei dkk., 2023; Seydi dkk., 2024).")
    add_par(doc, "Penelitian ini membangun dua lapisan informasi. Lapisan pertama adalah "
                 "peta sebaran (extent) mangrove yang dihasilkan model U-Net pada citra "
                 "Sentinel-2, dilatih dan diuji pada empat kecamatan di Provinsi Jambi "
                 "sebagai wilayah pilot. Lapisan kedua adalah klasifikasi tingkat kesehatan "
                 "kanopi ke dalam tiga kelas, yaitu sehat, kurang sehat, dan degraded, yang "
                 "dihitung dari indeks NDVI dan NDMI. Kedua lapisan disajikan pada skala "
                 "Pulau Sumatera melalui dashboard web yang memuat sepuluh provinsi.")
    add_par(doc, "Kontribusi penelitian ini adalah tersedianya jalur pengolahan yang dapat "
                 "diulang dari citra mentah hingga dashboard, disertai evaluasi model pada "
                 "set validasi independen yang tidak pernah dipakai saat pelatihan maupun "
                 "pemilihan model.")

    add_h(doc, "1.2 Rumusan Masalah")
    add_par(doc, "Berdasarkan latar belakang di atas, rumusan masalah penelitian ini adalah:")
    add_bullets(doc, [
        "Bagaimana memetakan sebaran (extent) mangrove menggunakan citra Sentinel-2 dan model deep learning?",
        "Bagaimana kinerja model deep learning tersebut berdasarkan metrik IoU, F1, precision, recall, dan overall accuracy pada set validasi independen?",
        "Bagaimana mengklasifikasikan tingkat kesehatan mangrove ke dalam kelas sehat, kurang sehat, dan degraded?",
        "Bagaimana merancang dan membangun dashboard web yang menyajikan hasil pemetaan dan klasifikasi tersebut untuk Pulau Sumatera?",
    ], numbered=True)

    add_h(doc, "1.3 Tujuan")
    add_bullets(doc, [
        "Memetakan sebaran mangrove pada citra Sentinel-2 menggunakan model deep learning berbasis arsitektur U-Net.",
        "Mengukur kinerja model pada set validasi independen dengan metrik IoU, F1, precision, recall, dan overall accuracy beserta interval kepercayaan.",
        "Mengklasifikasikan tingkat kesehatan mangrove ke dalam tiga kelas menggunakan indeks NDVI dan NDMI.",
        "Membangun dashboard web yang menyajikan peta, ringkasan luas, dan data per provinsi untuk Pulau Sumatera.",
    ], numbered=True)

    add_h(doc, "1.4 Manfaat Penelitian")
    add_par(doc, "Secara teoretis, penelitian ini menunjukkan bahwa model segmentasi yang dilatih "
                 "pada wilayah pilot dapat dipakai sebagai acuan pengolahan untuk wilayah "
                 "pesisir lain dengan karakteristik serupa. Secara praktis, dashboard yang "
                 "dihasilkan dapat dipakai untuk memantau kondisi kanopi mangrove per provinsi "
                 "dan membandingkannya dengan angka PMN 2025.")

    add_h(doc, "1.5 Batasan Masalah")
    add_bullets(doc, [
        "Pelatihan dan evaluasi model dilakukan pada empat kecamatan di Kabupaten Tanjung Jabung Timur, Provinsi Jambi, sebagai wilayah pilot.",
        "Label validasi berupa interpretasi visual pada 495 titik, bukan pengukuran lapangan.",
        "Klasifikasi kesehatan memakai ambang indeks NDVI dan NDMI, belum dikalibrasi dengan data lapangan.",
        "Penyajian skala Pulau Sumatera memakai lapisan kerapatan kanopi CGMD-AFCC30 tahun 2023 (Landsat 30 m) karena ketersediaannya menyeluruh untuk sepuluh provinsi.",
        "Penelitian tidak mencakup perhitungan stok karbon maupun analisis ekonomi.",
    ])

    add_h(doc, "1.6 Sistematika Penulisan")
    add_par(doc, "Laporan ini disusun dalam empat bab. Bab I memuat latar belakang, rumusan "
                 "masalah, tujuan, manfaat, batasan, dan sistematika penulisan. Bab II memuat "
                 "tinjauan pustaka, rancangan perangkat lunak, rancangan basis data, serta "
                 "kebutuhan fungsional dan non-fungsional. Bab III memuat tahapan penelitian, "
                 "jadwal, hasil implementasi, dan pengujian. Bab IV memuat kesimpulan dan saran.")

    # ============================== BAB II
    add_bab(doc, "II", "TINJAUAN PUSTAKA DAN PERANCANGAN SISTEM")
    add_h(doc, "2.1 Mangrove di Pulau Sumatera")
    add_par(doc, "Mangrove tumbuh pada zona pasang surut di sepanjang pantai berlumpur. Di "
                 "Pulau Sumatera, sebaran terbesar berada di pesisir timur yang menghadap "
                 "Selat Malaka dan Laut Cina Selatan, meliputi Riau, Kepulauan Riau, "
                 "Kepulauan Bangka Belitung, dan Sumatera Selatan. Sebaran lain terdapat di "
                 "pesisir barat, yaitu Aceh, Sumatera Utara, Sumatera Barat, Bengkulu, dan "
                 "Lampung, yang umumnya berupa jalur sempit dengan tekanan alih fungsi lahan "
                 "yang tinggi.")
    add_par(doc, "Tekanan utama terhadap ekosistem ini adalah konversi menjadi tambak, "
                 "penebangan, dan sedimentasi akibat kegiatan hulu. Kaskoyo dkk. (2023) "
                 "menunjukkan bahwa perubahan luas mangrove di Lampung tidak selalu diikuti "
                 "oleh perubahan kerapatan, sehingga luas total saja tidak cukup untuk menilai "
                 "kondisi ekosistem. Karena itu, klasifikasi pada penelitian ini memisahkan "
                 "dimensi sebaran (extent) dari dimensi kerapatan kanopi (kesehatan).")

    add_h(doc, "2.2 Dashboard")
    add_par(doc, "Dashboard adalah antarmuka yang menyajikan sekumpulan indikator dalam satu "
                 "tampilan sehingga pengguna dapat menilai kondisi suatu objek tanpa membuka "
                 "berkas data satu per satu. Dashboard yang baik memuat tiga unsur, yaitu "
                 "ringkasan angka kunci, visualisasi spasial atau grafik, dan jalur untuk "
                 "menelusuri rincian. Pada penelitian ini ketiga unsur tersebut dipetakan ke "
                 "lima menu, yaitu Beranda sebagai ringkasan, Peta sebagai visualisasi spasial, "
                 "Ringkasan dan Provinsi sebagai tabel angka, serta Metode sebagai penjelasan "
                 "asal data dan ambang yang dipakai.")

    add_h(doc, "2.3 Pemodelan Perangkat Lunak dengan UML")
    add_par(doc, "Perancangan perangkat lunak digambarkan dengan Unified Modeling Language "
                 "(UML) versi 2.5. Diagram yang dipakai adalah use case, activity, sequence, "
                 "dan class diagram.")
    add_h(doc, "2.3.1 Use Case Diagram", 3)
    add_par(doc, "Use case diagram menggambarkan interaksi antara aktor dan fungsi yang "
                 "disediakan sistem. Sistem memiliki satu aktor, yaitu Pengguna, dan lima use "
                 "case yang bersesuaian langsung dengan lima menu dashboard seperti pada "
                 "Gambar 2.1.")
    add_figure(doc, "2.1", os.path.join(FIGS, "fig_2_1_usecase.png"),
               "Use Case Diagram Dashboard Mangrove Sumatera", 12.0)
    add_h(doc, "2.3.2 Activity Diagram", 3)
    add_par(doc, "Activity diagram menggambarkan alur aktivitas pada setiap menu, mulai dari "
                 "pengguna memilih menu hingga informasi ditampilkan. Alur pada menu Beranda, "
                 "Peta, Ringkasan, Provinsi, dan Metode disajikan pada Gambar 2.2 sampai "
                 "Gambar 2.6.")
    for i, (fname, cap) in enumerate([
        ("fig_2_2_act_beranda.png", "Activity Diagram Menu Beranda"),
        ("fig_2_3_act_peta.png", "Activity Diagram Menu Peta"),
        ("fig_2_4_act_ringkasan.png", "Activity Diagram Menu Ringkasan"),
        ("fig_2_5_act_provinsi.png", "Activity Diagram Menu Provinsi"),
        ("fig_2_6_act_metode.png", "Activity Diagram Menu Metode"),
    ], start=2):
        add_figure(doc, f"2.{i}", os.path.join(FIGS, fname), cap, 10.2)
    add_h(doc, "2.3.3 Sequence Diagram", 3)
    add_par(doc, "Sequence diagram menggambarkan pertukaran pesan antara pengguna, antarmuka "
                 "dashboard, dan berkas data.json saat halaman dibuka dan saat provinsi "
                 "difilter, seperti pada Gambar 2.7.")
    add_figure(doc, "2.7", os.path.join(FIGS, "fig_2_7_sequence.png"),
               "Sequence Diagram Interaksi Dashboard", 13.0)
    add_h(doc, "2.3.4 Class Diagram", 3)
    add_par(doc, "Class diagram menggambarkan kelas yang menyusun dashboard beserta atribut "
                 "dan metodenya, seperti pada Gambar 2.8. Kelas DashboardMangrove berperan "
                 "sebagai pengendali utama yang memuat data dan mengatur perpindahan menu.")
    add_figure(doc, "2.8", os.path.join(FIGS, "fig_2_8_class.png"),
               "Class Diagram Dashboard Mangrove Sumatera", 13.5)

    add_h(doc, "2.4 Rancangan Basis Data")
    add_par(doc, "Data hasil analisis disimpan dalam berkas data.json yang memuat enam "
                 "kelompok data, yaitu metadata, ringkasan luas, ambang kelas, data per "
                 "provinsi, hasil validasi, dan analisis sensitivitas. Rancangan hubungan "
                 "antar data digambarkan sebagai Entity Relationship Diagram (ERD) pada "
                 "Gambar 2.9. Entitas METADATA menjadi induk bagi AMBANG_KESEHATAN, "
                 "RINGKASAN_MANGROVE, dan PROVINSI, sedangkan VALIDASI menyimpan metrik "
                 "model dan dirinci per wilayah pada VALIDASI_WILAYAH.")
    add_figure(doc, "2.9", os.path.join(FIGS, "fig_2_9_erd.png"),
               "ERD Dashboard Mangrove Sumatera", 14.0)

    add_h(doc, "2.5 Citra Sentinel-2 dan Deep Learning")
    add_h(doc, "2.5.1 Karakteristik Citra Sentinel-2", 3)
    add_par(doc, "Sentinel-2 adalah misi optik Badan Antariksa Eropa yang membawa sensor MSI "
                 "dengan 13 kanal. Kanal visible dan near infrared memiliki resolusi 10 m, "
                 "kanal red edge dan short wave infrared 20 m, serta kanal atmosferik 60 m. "
                 "Waktu lintas ulang lima hari memungkinkan penyusunan komposit bebas awan "
                 "dalam satu musim. Pada penelitian ini dipakai produk Level-2A yang telah "
                 "terkoreksi atmosfer, sehingga nilai reflektansi permukaan dapat langsung "
                 "dipakai untuk perhitungan indeks.")
    add_h(doc, "2.5.2 Arsitektur U-Net", 3)
    add_par(doc, "U-Net terdiri atas jalur encoder yang menurunkan resolusi spasial sambil "
                 "menambah jumlah kanal fitur, jalur decoder yang mengembalikan resolusi, dan "
                 "skip connection yang menyalurkan detail spasial dari encoder ke decoder. "
                 "Sifat ini membuat U-Net sesuai untuk segmentasi objek dengan batas tidak "
                 "beraturan seperti mangrove. Fungsi kerugian yang dipakai adalah gabungan "
                 "binary cross entropy dan Dice loss agar model tetap belajar pada piksel "
                 "minoritas (Lassalle & de Souza Filho, 2022; Dimyati dkk., 2023).")
    add_h(doc, "2.5.3 Metrik Evaluasi", 3)
    add_par(doc, "Kinerja model diukur dengan Intersection over Union (IoU), F1-score, "
                 "precision, recall, dan overall accuracy (OA). IoU dihitung sebagai rasio "
                 "luas irisan terhadap luas gabungan antara prediksi dan label, sedangkan F1 "
                 "merupakan rata-rata harmonik precision dan recall. Interval kepercayaan 95% "
                 "diperoleh melalui bootstrap 2.000 kali resampling pada tingkat titik validasi.")

    add_h(doc, "2.6 Kebutuhan Sistem")
    add_par(doc, "Kebutuhan sistem dibagi menjadi kebutuhan fungsional dan non-fungsional. "
                 "Kebutuhan fungsional memuat layanan yang harus disediakan sistem, sedangkan "
                 "kebutuhan non-fungsional memuat batasan mutu yang harus dipenuhi.")
    add_table(doc, "2.1", "Kebutuhan Fungsional Sistem", ["Kode", "Kebutuhan", "Aktor"],
              FK, [1.6, 9.6, 2.6])
    add_table(doc, "2.2", "Kebutuhan Non-Fungsional Sistem", ["Kode", "Aspek", "Target"],
              NFK, [1.8, 3.2, 8.8])

    add_h(doc, "2.7 Penelitian Terdahulu")
    add_par(doc, "Penelitian terdahulu yang menjadi acuan disarikan pada Tabel 2.3. Seluruh "
                 "acuan menunjukkan bahwa pemetaan mangrove berbasis citra satelit telah "
                 "berkembang dari ambang indeks tunggal menuju model pembelajaran mesin, dan "
                 "bahwa evaluasi kinerja perlu dilakukan pada data yang tidak dipakai saat "
                 "pelatihan.")
    add_table(doc, "2.3", "Penelitian Terdahulu yang Menjadi Acuan",
              ["Peneliti", "Metode", "Hasil dan Relevansi"],
              PENELITIAN, [3.6, 3.6, 6.6])

    # ============================== BAB III
    add_bab(doc, "III", "IMPLEMENTASI DAN HASIL")
    add_h(doc, "3.1 Tahapan Penelitian")
    add_par(doc, "Penelitian dilaksanakan dalam tujuh tahapan yang dikelompokkan ke dalam lima "
                 "fase, seperti pada Gambar 3.1. Tahapan T1 sampai T5 merupakan rangkaian "
                 "pengolahan data, tahapan T6 merupakan pembangunan dashboard, dan tahapan T7 "
                 "merupakan pengujian serta penyusunan laporan.")
    add_figure(doc, "3.1", os.path.join(FIGS, "fig_3_1_flow.png"),
               "Alur Tahapan dan Status Realisasi Penelitian", 15.0)
    add_par(doc, "Rincian aktivitas dan luaran setiap tahapan disajikan pada Tabel 3.1.")
    add_table(doc, "3.1", "Tahapan Penelitian dan Luaran",
              ["Tahap", "Aktivitas", "Luaran"], TAHAPAN, [1.6, 5.4, 7.0])

    add_h(doc, "3.2 Jadwal Penelitian")
    add_par(doc, "Jadwal penelitian disusun untuk dua belas minggu, dari minggu pertama "
                 "September sampai minggu ketiga November 2026. Sepuluh aktivitas (A1 sampai "
                 "A10) dipetakan ke tujuh tahapan pada Tabel 3.1 dan diberi bobot persentase "
                 "terhadap total pekerjaan. Rincian jadwal beserta penanggung jawab disajikan "
                 "pada Tabel 3.2.")

    # --- landscape section for the timeline
    sec3 = doc.add_section(WD_SECTION.NEW_PAGE)
    shrink_break_par(doc)
    setup_page(sec3, landscape=True)
    sec3.footer.is_linked_to_previous = True
    clear_pgnum(sec3)

    add_caption(doc, "Tabel 3.2 Jadwal Pelaksanaan Penelitian (September-November 2026)", before=True)
    n_cols = 16
    t = doc.add_table(rows=2, cols=n_cols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = ["No", "Aktivitas"] + [""] * 12 + ["Bobot (%)", "Penanggung Jawab"]
    for i, h in enumerate(hdr):
        cell_text(t.cell(0, i), h, bold=True, size=9)
        set_cell_shading(t.cell(0, i), ACCENT_HEX)
    # vertical merges first (indexes stay stable via table.cell)
    for col in (0, 1, 14, 15):
        t.cell(0, col).merge(t.cell(1, col))
    months = [("September", 2, 5), ("Oktober", 6, 9), ("November", 10, 13)]
    for name, a, b in months:
        c = t.cell(0, a).merge(t.cell(0, b))
        cell_text(c, name, bold=True, size=9)
        set_cell_shading(c, ACCENT_HEX)
    for i in range(12):
        c = t.cell(1, 2 + i)
        cell_text(c, f"M{i+1}", bold=True, size=8)
        set_cell_shading(c, ACCENT_HEX)
    set_repeat_header(t.rows[0])
    set_repeat_header(t.rows[1])
    for kode, akt, bobot, pic, tahap, weeks in JADWAL:
        row = t.add_row()
        cell_text(row.cells[0], kode, size=8.5)
        cell_text(row.cells[1], akt, size=8.5, align=WD_ALIGN_PARAGRAPH.LEFT)
        for i, v in enumerate(weeks):
            cell_text(row.cells[2 + i], (v if v else "-"), size=8.5)
            if v:
                set_cell_shading(row.cells[2 + i], "F2F6FA")
        cell_text(row.cells[14], bobot, size=8.5)
        cell_text(row.cells[15], pic, size=8.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    row = t.add_row()
    cell_text(row.cells[0], "", size=8.5)
    cell_text(row.cells[1], "Total bobot mingguan (%)", size=8.5, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT)
    for i, (_, _, v) in enumerate(MINGGU):
        cell_text(row.cells[2 + i], v, size=8.5, bold=True)
        set_cell_shading(row.cells[2 + i], "E8EEF5")
    cell_text(row.cells[14], sum(w[2] for w in JADWAL), size=8.5, bold=True)
    cell_text(row.cells[15], "", size=8.5)
    set_col_widths(t, [0.9, 5.2] + [1.02] * 12 + [1.35, 3.1])
    for r in t.rows:
        r.allow_break = False
    TABLES.append(("3.2", "Jadwal Pelaksanaan Penelitian (September-November 2026)"))
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)

    sec4 = doc.add_section(WD_SECTION.NEW_PAGE)
    shrink_break_par(doc)
    setup_page(sec4)
    sec4.footer.is_linked_to_previous = True
    clear_pgnum(sec4)

    add_h(doc, "3.2.1 Penanggung Jawab Aktivitas")
    add_par(doc, "Pembagian penanggung jawab disusun agar setiap aktivitas memiliki satu "
                 "pemilik yang jelas. Aktivitas A1 dan A10 dikerjakan bersama karena bersifat "
                 "menyeluruh, sedangkan aktivitas lain dibagi menurut bidang: pengumpulan dan "
                 "pengolahan data pada Naufal Rizqullah Ramadhan, preprocessing dan evaluasi "
                 "model pada Okta Kurnia Ariansyah, serta pelatihan model dan antarmuka "
                 "dashboard pada Aulia Afdhal Hafidzah.")
    add_h(doc, "3.2.2 Kurva S")
    add_par(doc, "Kurva S menggambarkan akumulasi bobot pekerjaan terhadap waktu. Nilai "
                 "kumulatif dihitung dari bobot mingguan pada Tabel 3.2 dan disajikan pada "
                 "Tabel 3.3. Pada akhir September pekerjaan mencapai 32%, pada akhir Oktober "
                 "76%, dan pada minggu kedua belas mencapai 100%. Pola ini menunjukkan beban "
                 "pekerjaan terpusat pada Oktober dan November, yaitu pada tahap pelatihan "
                 "model, klasifikasi kesehatan, dan pengembangan dashboard.")
    kum = 0
    rows = []
    for i, (m, bulan, v) in enumerate(MINGGU):
        kum += v
        rows.append((m, bulan, v, f"{kum}"))
    add_table(doc, "3.3", "Akumulasi Bobot Pekerjaan (Kurva S)",
              ["Minggu", "Bulan", "Bobot Mingguan (%)", "Kumulatif (%)"],
              rows, [2.4, 3.4, 4.2, 3.4])

    add_h(doc, "3.3 Hasil Implementasi")
    add_par(doc, "Bagian ini menyajikan hasil pengolahan data dan hasil pembangunan dashboard. "
                 "Angka yang dilaporkan diambil langsung dari keluaran skrip pengolahan dan "
                 "berkas data.json yang dipakai dashboard, bukan dari perkiraan.")

    add_h(doc, "3.3.1 Arsitektur Dashboard", 3)
    add_par(doc, "Dashboard dibangun sebagai situs statis tanpa basis data server. Seluruh "
                 "angka hasil analisis disimpan pada satu berkas data.json, sedangkan peta "
                 "memakai pustaka Leaflet dengan penyedia basemap Esri. Struktur berkas dan "
                 "fungsi setiap menu disajikan pada Tabel 3.4.")
    add_table(doc, "3.4", "Struktur Berkas dan Fungsi Menu Dashboard",
              ["Menu / Berkas", "Komponen", "Fungsi"],
              [("index.html", "Kerangka halaman, navigasi, dan wadah peta", "Menyatukan lima menu dalam satu halaman"),
               ("data.json", "Metadata, ringkasan, ambang, data per provinsi, validasi", "Sumber angka tunggal bagi seluruh menu"),
               ("Beranda", "Kartu ringkasan dan angka kunci", "Menampilkan luas total, luas per kelas, dan rasio terhadap PMN"),
               ("Peta", "Peta Leaflet, layer kesehatan, extent, batas provinsi", "Menampilkan sebaran spasial dan filter provinsi"),
               ("Ringkasan", "Grafik dan tabel kelas kesehatan", "Menampilkan komposisi kelas dan perbandingan"),
               ("Provinsi", "Tabel sepuluh provinsi", "Menampilkan luas per provinsi dan rasio terhadap PMN 2025"),
               ("Metode", "Penjelasan tahapan dan ambang", "Menjelaskan asal data dan batas interpretasi")],
              [3.4, 5.4, 5.2])

    add_h(doc, "3.3.2 Klasifikasi Sebaran (Extent) dengan Deep Learning", 3)
    add_par(doc, "Model dilatih pada citra Sentinel-2 Level-2A wilayah pilot di Kabupaten "
                 "Tanjung Jabung Timur, Provinsi Jambi. Tahap preprocessing meliputi "
                 "penyusunan komposit bebas awan, pemotongan citra menjadi chip berukuran "
                 "tetap, dan penyusunan pasangan citra-label. Label dibuat melalui interpretasi "
                 "visual, kemudian dipisahkan menjadi data latih dan data validasi. Data "
                 "validasi tidak pernah dipakai pada proses pelatihan maupun pemilihan epoch "
                 "dan ambang keputusan.")
    add_par(doc, "Evaluasi dilakukan satu kali pada 495 titik validasi yang telah dilabeli "
                 "manusia. Hasil per kecamatan disajikan pada Tabel 3.5. Nilai gabungan "
                 "(pooled) adalah IoU 0,325 dengan interval kepercayaan 95% [0,270; 0,379], "
                 "F1 0,490 [0,425; 0,550], dan overall accuracy 0,627 [0,584; 0,667].")
    add_table(doc, "3.5", "Hasil Evaluasi Model U-Net pada Set Validasi Independen",
              ["Kecamatan", "Jumlah Titik", "IoU", "F1", "Precision", "Recall"],
              VALIDASI, [4.4, 2.4, 1.8, 1.8, 2.0, 1.8])
    add_par(doc, "Nilai precision yang lebih tinggi daripada recall menunjukkan bahwa model "
                 "cenderung konservatif: sebagian besar piksel yang dinyatakan mangrove memang "
                 "mangrove, tetapi sebagian mangrove yang sebenarnya belum terdeteksi. Pola ini "
                 "lazim pada segmentasi objek dengan kelas minoritas dan menjelaskan mengapa "
                 "luas peta lebih kecil daripada estimasi berbasis sampel. Selisih tersebut "
                 "bukan kesalahan hitung, melainkan bias yang perlu dilaporkan bersama peta.")
    add_par(doc, "Perlu ditegaskan bahwa label validasi merupakan interpretasi visual pada "
                 "tingkat piksel 20 m, bukan pengukuran lapangan. Karena itu angka pada Tabel "
                 "3.5 menggambarkan kesesuaian model terhadap interpretasi tersebut, bukan "
                 "akurasi mutlak terhadap kondisi di lapangan.")

    add_h(doc, "3.3.3 Klasifikasi Tingkat Kesehatan", 3)
    add_par(doc, "Klasifikasi kesehatan dilakukan di dalam batas extent yang dihasilkan model. "
                 "Tiga kelas ditentukan dari ambang indeks, yaitu sehat bila NDVI lebih besar "
                 "atau sama dengan 0,7 dan NDMI lebih besar atau sama dengan 0,2; kurang sehat "
                 "bila nilai berada di atas NDVI 0,55 dan NDMI 0,1; serta degraded bila berada "
                 "di bawah keduanya. Ambang ini mengikuti konvensi umum pemisahan vegetasi "
                 "lebat, sedang, dan terganggu (Tran dkk., 2022; Kaskoyo dkk., 2023), dan telah "
                 "diuji sensitivitasnya dengan variasi 0,05 pada setiap batas. Minimum "
                 "mapping unit 10 piksel diterapkan agar bercak "
                 "kecil tidak membentuk kelas tersendiri.")
    add_table(doc, "3.6", "Luas Kelas Kesehatan Mangrove pada Wilayah Pilot",
              ["Kecamatan", "Sehat (ha)", "Kurang Sehat (ha)", "Degraded (ha)", "Total (ha)", "Sehat (%)"],
              [(r[0], idnum(r[1], 0), idnum(r[2], 0), idnum(r[3], 0), idnum(r[4], 0), r[5])
               for r in KESEHATAN_PILOT], [4.0, 2.2, 2.6, 2.2, 2.0, 1.8])
    add_par(doc, "Pada wilayah pilot, kelas sehat mendominasi dengan 12.763 ha atau 77,5% dari "
                 "16.464 ha. Kelas kurang sehat mencakup 1.882 ha dan kelas degraded 1.819 ha. "
                 "Kecamatan Mendahara memiliki luas sehat terbesar, sedangkan Muara Sabak Timur "
                 "memiliki proporsi sehat terendah. Uji sensitivitas menunjukkan perubahan "
                 "ambang sebesar 0,05 menggeser luas kelas sehat antara 3% dan 6%, sehingga "
                 "urutan wilayah menurut proporsi sehat tidak berubah.")
    add_par(doc, "Untuk skala Pulau Sumatera, lapisan kesehatan memakai kerapatan kanopi "
                 "CGMD-AFCC30 tahun 2023 dengan tiga kelas yang sama, yaitu sehat pada FCC "
                 "70% atau lebih, sedang pada FCC 30% sampai kurang dari 70%, dan jarang pada "
                 "FCC di bawah 30%. Lapisan ini dipakai karena tersedia menyeluruh untuk "
                 "sepuluh provinsi pada resolusi 30 m. Hasil agregasi disajikan pada Tabel 3.7.")
    prov_rows = [(p, idnum(a), idnum(b), idnum(c), idnum(d), idnum(e, 0), r)
                 for p, a, b, c, d, e, r in PROVINSI]
    prov_rows.append(("Total sepuluh provinsi", "531.880,1", "77.979,9", "11.359,2",
                      "621.219,2", "679.755", "0,914"))
    add_table(doc, "3.7", "Luas Mangrove per Provinsi dan Perbandingan dengan PMN 2025",
              ["Provinsi", "Sehat (ha)", "Sedang (ha)", "Jarang (ha)", "Total (ha)", "PMN 2025 (ha)", "Rasio"],
              prov_rows, [4.2, 2.2, 2.1, 1.9, 2.1, 2.2, 1.3], size=8.5)
    add_par(doc, "Total luas mangrove hasil analisis pada sepuluh provinsi adalah 621.219,2 ha, "
                 "terdiri atas 531.880,1 ha kelas sehat (85,6%), 77.979,9 ha kelas sedang "
                 "(12,6%), dan 11.359,2 ha kelas jarang (1,8%). Dibandingkan dengan PMN 2025 "
                 "sebesar 679.755 ha, rasio luas hasil analisis adalah 0,914. Selisih 8,6% "
                 "wajar terjadi karena perbedaan sensor (Landsat 30 m berbanding Sentinel-2 "
                 "dan Planet 10 m pada PMN), perbedaan tahun (2023 berbanding 2025), dan "
                 "perbedaan definisi batas mangrove.")
    add_par(doc, "Dua provinsi memiliki luas di atas angka PMN, yaitu Aceh (rasio 1,018) dan "
                 "Sumatera Selatan (1,010), sedangkan Lampung hampir setara (0,996). Sebaliknya, "
                 "rasio terendah "
                 "terdapat pada Bengkulu (0,690) dan Jambi (0,777). Pola ini sejalan dengan "
                 "karakter pesisir barat Sumatera yang berupa jalur sempit, sehingga perbedaan "
                 "resolusi spasial berpengaruh lebih besar daripada di pesisir timur.")

    add_h(doc, "3.3.4 Tampilan Antarmuka Dashboard", 3)
    add_par(doc, "Dashboard dapat diakses melalui alamat https://mangrove.cvcahayarv.site. "
                 "Antarmuka terdiri atas bilah navigasi dengan lima menu dan area konten yang "
                 "berubah sesuai menu yang dipilih. Setiap gambar pada subbab ini diambil "
                 "langsung dari dashboard yang berjalan.")
    add_par(doc, "Menu Peta menampilkan sebaran kesehatan mangrove pada basemap satelit. "
                 "Panel kanan memuat filter provinsi, tiga tombol layer, dan legenda kelas. "
                 "Saat sebuah provinsi dipilih, peta memperbesar wilayah tersebut dan memuat "
                 "overlay resolusi lebih tinggi. Tampilan menu Peta disajikan pada Gambar 3.2.")
    add_figure(doc, "3.2", os.path.join(FIGS, "shot_peta.jpg"),
               "Tampilan Menu Peta pada Dashboard", 14.0)
    add_par(doc, "Menu Ringkasan menyajikan komposisi kelas kesehatan dalam bentuk angka dan "
                 "grafik, sehingga pengguna dapat menilai proporsi kelas tanpa membaca peta. "
                 "Tampilan menu Ringkasan disajikan pada Gambar 3.3.")
    add_figure(doc, "3.3", os.path.join(FIGS, "shot_ringkasan.jpg"),
               "Tampilan Menu Ringkasan pada Dashboard", 14.0)
    add_par(doc, "Menu Provinsi menyajikan tabel luas mangrove untuk sepuluh provinsi beserta "
                 "pembanding PMN 2025. Menu ini dipakai untuk memeriksa wilayah yang perlu "
                 "perhatian lebih lanjut. Tampilan menu Provinsi disajikan pada Gambar 3.4.")
    add_figure(doc, "3.4", os.path.join(FIGS, "shot_provinsi.png"),
               "Tampilan Menu Provinsi pada Dashboard", 14.0)
    add_par(doc, "Menu Metode menjelaskan asal data, ambang kelas, dan tahapan pengolahan. "
                 "Menu ini penting agar pengguna tidak menafsirkan peta melampaui batas "
                 "ketelitian datanya. Tampilan menu Metode disajikan pada Gambar 3.5.")
    add_figure(doc, "3.5", os.path.join(FIGS, "shot_metode.jpg"),
               "Tampilan Menu Metode pada Dashboard", 14.0)

    add_h(doc, "3.4 Pengujian")
    add_par(doc, "Pengujian dilakukan untuk memastikan dashboard berjalan sesuai kebutuhan "
                 "pada Tabel 2.1 dan Tabel 2.2. Lima jenis pengujian dijalankan dengan skrip "
                 "otomatis dan pemeriksaan manual pada peramban. Hasil pengujian disajikan "
                 "pada Tabel 3.8.")
    add_table(doc, "3.8", "Hasil Pengujian Dashboard",
              ["No", "Jenis Pengujian", "Metode", "Hasil", "Status"],
              PENGUJIAN, [1.0, 3.0, 5.4, 3.6, 1.4], size=8.5)
    add_par(doc, "Seluruh butir pengujian berstatus lulus. Pada pengujian fungsional, 30 "
                 "skenario yang mencakup perpindahan menu, pemuatan data, pemfilteran provinsi, "
                 "dan penampilan legenda berhasil dijalankan tanpa kesalahan. Pada pengujian "
                 "integritas data, 23 pemeriksaan menunjukkan bahwa jumlah luas per kelas "
                 "selalu sama dengan luas total pada setiap provinsi.")
    add_par(doc, "Pada pengujian kinerja, 13 aset halaman tersedia seluruhnya dengan total "
                 "ukuran transfer 2,16 MB. Nilai time to first byte 1,1 ms diukur pada server "
                 "uji lokal, sehingga angka tersebut menggambarkan kinerja aplikasi dan bukan "
                 "kinerja jaringan publik. Pada pengujian keamanan, koneksi memakai TLS 1.3 "
                 "dengan suite AES-256-GCM, dan metode POST serta TRACE ditolak dengan kode "
                 "501. Pengujian kompatibilitas menunjukkan tata letak dan peta tampil "
                 "konsisten pada Chrome, Edge, dan Firefox versi terbaru.")

    # ============================== BAB IV
    add_bab(doc, "IV", "KESIMPULAN DAN SARAN")
    add_h(doc, "4.1 Kesimpulan")
    add_par(doc, "Berdasarkan hasil implementasi dan pengujian, dapat disimpulkan sebagai berikut.")
    add_bullets(doc, [
        "Model U-Net yang dilatih pada citra Sentinel-2 Level-2A mampu memisahkan mangrove dari tutupan lain pada wilayah pilot, dengan kinerja pada set validasi independen sebesar IoU 0,325, F1 0,490, dan overall accuracy 0,627.",
        "Kinerja tersebut tergolong sedang. Nilai precision 0,669 lebih tinggi daripada recall 0,387, yang berarti model cenderung konservatif dan menghasilkan luas peta lebih kecil daripada estimasi berbasis sampel.",
        "Klasifikasi kesehatan pada wilayah pilot menghasilkan 12.763 ha kelas sehat (77,5%), 1.882 ha kurang sehat, dan 1.819 ha degraded dari total 16.464 ha.",
        "Pada skala Pulau Sumatera, dashboard menyajikan 621.219,2 ha mangrove pada sepuluh provinsi, terdiri atas 85,6% kelas sehat, 12,6% sedang, dan 1,8% jarang, atau setara rasio 0,914 terhadap PMN 2025.",
        "Dashboard lima menu berhasil dibangun dan lulus lima jenis pengujian, yaitu fungsional, integritas data, keamanan, kinerja, dan kompatibilitas.",
    ], numbered=True)
    add_h(doc, "4.2 Saran")
    add_bullets(doc, [
        "Melakukan validasi lapangan pada sebagian titik sampel agar angka akurasi dapat dinyatakan terhadap kondisi sebenarnya, bukan terhadap interpretasi visual.",
        "Menaikkan recall model melalui penambahan data latih pada kelas minoritas, penyesuaian bobot kelas, atau penambahan fitur indeks spektral sebagai kanal masukan.",
        "Memperluas pelatihan model ke seluruh provinsi di Pulau Sumatera agar lapisan extent dan lapisan kesehatan berasal dari sensor yang sama.",
        "Menambahkan deret waktu tahunan sehingga dashboard dapat menampilkan laju perubahan luas dan kerapatan, bukan hanya kondisi satu tahun.",
    ], numbered=True)

    # ============================== DAFTAR PUSTAKA
    doc.add_page_break()
    add_par(doc, "DAFTAR PUSTAKA", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
            bold=True, size=14, space_after=14)
    REFS = [
        "Dimyati, M., Umarhadi, D. A., Jamaluddin, I., Awanda, D., & Widyatmanti, W. (2023). Mangrove monitoring revealed by MDPrePost-Net using archived Landsat imageries. Remote Sensing Applications: Society and Environment, 32, Article 101041. https://doi.org/10.1016/j.rsase.2023.101041",
        "Kaskoyo, H., Hartati, F., Bakri, S., Febryano, I. G., Dewi, B. S., & Nurcahyani, N. (2023). Satellite based analysis of mangrove cover and density change in mangroves of Tulang Bawang District, Lampung Province, Indonesia. Biodiversitas, 24(5), 3019-3028. https://doi.org/10.13057/biodiv/d240557",
        "Lassalle, G., & de Souza Filho, C. R. (2022). Tracking canopy gaps in mangroves remotely using deep learning. Remote Sensing in Ecology and Conservation, 8(6), 890-903. https://doi.org/10.1002/rse2.289",
        "Seydi, S. T., Ahmadi, S. A., Ghorbanian, A., & Amani, M. (2024). Land cover mapping in a mangrove ecosystem using hybrid selective kernel-based convolutional neural networks and multi-temporal Sentinel-2 imagery. Remote Sensing, 16(15), Article 2849. https://doi.org/10.3390/rs16152849",
        "Tran, T. V., Reef, R., & Zhu, X. (2022). A review of spectral indices for mangrove remote sensing. Remote Sensing, 14(19), Article 4868. https://doi.org/10.3390/rs14194868",
        "Wei, Y., Cheng, Y., Yin, X., Xu, Q., Ke, J., & Li, X. (2023). Deep learning-based classification of high-resolution satellite images for mangrove mapping. Applied Sciences, 13(14), Article 8526. https://doi.org/10.3390/app13148526",
        "Zhang, H., Xia, Q., Dai, S., Zheng, Q., Zhang, Y., & Deng, X. (2023). Mangrove forest mapping from object-oriented multi-feature ensemble classification using Sentinel-2 images. Frontiers in Marine Science, 10, Article 1243116. https://doi.org/10.3389/fmars.2023.1243116",
        "Zhang, Z., Murray, N. J., Song, X. P., Bunting, P., Worthington, T. A., Fatoyinbo, L., Mao, D., Jia, M., Arifanti, V. B., Aung, T., Htay, S. S., & Friess, D. A. (2026). Unexpected expansion and regrowth in Earth's mangrove forests over the past four decades. Science, 392(6802), 1082-1087. https://doi.org/10.1126/science.aec9773",
    ]
    for ref in REFS:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.left_indent = Cm(1.0)
        pf.first_line_indent = Cm(-1.0)
        pf.space_after = Pt(8)
        pf.line_spacing = 1.0
        r = p.add_run(ref)
        r.font.name = BODY_FONT
        r.font.size = Pt(11)

    doc.add_page_break()
    add_par(doc, "LAMPIRAN", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
            bold=True, size=14, space_after=12)
    add_par(doc, "Lampiran memuat berkas pendukung yang tidak ditampilkan pada bagian utama, "
                 "yaitu skrip pengolahan, berkas data.json, dan tangkapan layar tambahan. "
                 "Isi lampiran disesuaikan dengan kesepakatan bersama Dosen Pembimbing "
                 "Capstone.")

    doc.save(OUT_DOCX)
    return HEADINGS, TABLES, FIGURES


def to_pdf(docx_path):
    outdir = os.path.dirname(docx_path)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf",
                    "--outdir", outdir, docx_path],
                   check=True, capture_output=True, timeout=600)
    return docx_path.replace(".docx", ".pdf")


def page_texts(pdf):
    import fitz  # noqa
    return [p.get_text() for p in fitz.open(pdf)]


def build_pagemap(pdf, headings, tables, figures):
    import subprocess
    n = 0
    out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.lower().startswith("pages:"):
            n = int(line.split(":")[1].strip())
    texts = []
    for p in range(1, n + 1):
        r = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-layout", pdf, "-"],
                           capture_output=True, text=True)
        texts.append(re.sub(r"\s+", "", r.stdout or ""))
    body_start = None
    for i, t in enumerate(texts):
        if "1.1LatarBelakang" in t and "....." not in t:
            body_start = i
            break
    if body_start is None:
        body_start = 0
    pm = {}
    for level, text in headings:
        key = re.sub(r"\s+", "", text)
        for i in range(body_start, len(texts)):
            if key in texts[i]:
                pm[text] = i - body_start + 1
                break
    for num, cap in tables:
        key = re.sub(r"\s+", "", "Tabel" + num)
        for i in range(body_start, len(texts)):
            if key in texts[i]:
                pm["Tabel " + num] = i - body_start + 1
                break
    for num, cap in figures:
        key = re.sub(r"\s+", "", "Gambar" + num)
        for i in range(body_start, len(texts)):
            if key in texts[i]:
                pm["Gambar " + num] = i - body_start + 1
                break
    pm["_headings"] = [list(h) for h in headings]
    pm["_tables"] = [list(t) for t in tables]
    pm["_figures"] = [list(f) for f in figures]
    romans = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]
    for label in ["DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR", "DAFTAR ISTILAH"]:
        key = re.sub(r"\s+", "", label)
        for i in range(1, body_start):
            if texts[i].startswith(key):
                pm[label] = romans[i]
                break
        else:
            pm[label] = "-"
    return pm, n


if __name__ == "__main__":
    pm = {"_headings": [], "_tables": [], "_figures": []}
    if os.path.exists(PAGEMAP):
        pm = json.load(open(PAGEMAP))
    for attempt in range(3):
        headings, tables, figures = build(pm)
        pdf = to_pdf(OUT_DOCX)
        newpm, npages = build_pagemap(pdf, headings, tables, figures)
        changed = {k: v for k, v in newpm.items()
                   if not k.startswith("_") and pm.get(k) != v}
        pm = newpm
        json.dump(pm, open(PAGEMAP, "w"), ensure_ascii=False, indent=1)
        print(f"pass {attempt+1}: {npages} pages, {len(changed)} TOC entries resolved")
        if not changed:
            break
    print("done", OUT_DOCX)
