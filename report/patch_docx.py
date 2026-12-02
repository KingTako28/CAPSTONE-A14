"""Patch CAPSTONE A14 NEW.docx in place: keep original formatting, fix content.

Output: CAPSTONE_A14_REVISI.docx
"""
import copy
import re
import os

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image

SRC = "/home/ubuntu/.hermes/cache/documents/doc_4ed48767b854_CAPSTONE A14 NEW.docx"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "CAPSTONE_A14_REVISI.docx")
FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")

d = docx.Document(SRC)
P = list(d.paragraphs)
body = d.element.body


# ----------------------------------------------------------------- helpers
def set_text(par, s):
    runs = par.runs
    if not runs:
        par.add_run(s)
        return
    runs[0].text = s
    for r in runs[1:]:
        r.text = ""


def set_clean(par, s):
    p = par._p
    for child in list(p):
        if child.tag != qn("w:pPr"):
            p.remove(child)
    par.add_run(s)


def delete_par(par):
    el = par._p
    el.getparent().remove(el)


def sub(par, old, new):
    t = par.text
    if old in t:
        set_text(par, t.replace(old, new))
        return True
    return False


def clone_par(src_par, text):
    """Insert a copy of src_par (same formatting) right after it, with new text."""
    new_p = copy.deepcopy(src_par._p)
    src_par._p.addnext(new_p)
    par = docx.text.paragraph.Paragraph(new_p, src_par._parent)
    set_clean(par, text)
    return par


# ------------------------------------------------------- 1. global wording
GLOBAL = [
    ("Website Mangrove TJT", "Website Mangrove Sumatera"),
    ("website Mangrove TJT", "website Mangrove Sumatera"),
    ("Mangrove TJT", "Mangrove Sumatera"),
    ("NIDN: NIDN:", "NIDN:"),
    ("WebsiteMangroveTJT", "WebsiteMangroveSumatera"),
    ("jarang (30%-10%)", "jarang (<30%)"),
    ("jarang dengan nilai 30%-10%", "jarang dengan nilai <30%"),
    ("(Gambar 3.X)", "(Gambar 3.4)"),
]
for par in P:
    for old, new in GLOBAL:
        sub(par, old, new)
for tbl_ in d.tables:
    for row in tbl_.rows:
        for cell in row.cells:
            for par in cell.paragraphs:
                for old, new in GLOBAL:
                    sub(par, old, new)

# normalise "Gambar 2. 1" -> "Gambar 2.1" / "Tabel 2. 3" -> "Tabel 2.3"
import re as _re
for par in d.paragraphs:
    t = par.text
    n = _re.sub(r"\b(Gambar|Tabel)\s+(\d)\.\s*(\d+)", r"\1 \2.\3", t)
    if n != t:
        set_text(par, n)

# ------------------------------------------------------- 2. targeted text
# 143 - use case: five menus, not six
sub(P[143], "enam fungsi utama", "lima fungsi utama")

set_text(P[146],
         "Berdasarkan Gambar 2.1, aktor User memiliki lima interaksi utama dengan "
         "website Mangrove Sumatera. Interaksi tersebut meliputi melihat beranda untuk "
         "memperoleh pengenalan mengenai sistem, melihat peta kesehatan mangrove untuk "
         "mengetahui persebaran dan kondisi kesehatan mangrove secara spasial, melihat "
         "ringkasan data untuk memperoleh informasi statistik mengenai estimasi luas dan "
         "kondisi kesehatan mangrove, melihat data per provinsi untuk mengetahui luas dan "
         "komposisi kelas kesehatan pada sepuluh provinsi di Sumatera, serta melihat "
         "metode pengolahan data untuk memahami sumber data dan tahapan analisis yang "
         "digunakan.")

# 180 - class diagram (7 classes, Sumatra scope)
set_text(P[180],
         "Berdasarkan Class Diagram yang dirancang, website Mangrove Sumatera terdiri "
         "atas tujuh kelas konseptual, yaitu DashboardMangrove, PetaKesehatan, "
         "RingkasanData, Provinsi, HasilValidasi, MetodePengolahan, dan "
         "AmbangKesehatan. Kelas DashboardMangrove berperan sebagai komponen utama "
         "website yang menyediakan fungsi untuk memuat data, menampilkan menu, dan "
         "menyaring wilayah. Kelas tersebut berhubungan dengan kelas PetaKesehatan, "
         "RingkasanData, Provinsi, HasilValidasi, dan MetodePengolahan yang "
         "masing-masing menggambarkan fungsi penyajian informasi pada website. Kelas "
         "PetaKesehatan memiliki hubungan dengan kelas Provinsi untuk menggambarkan "
         "penyajian informasi spasial berdasarkan wilayah provinsi yang menjadi cakupan "
         "penelitian. Kelas RingkasanData dan kelas Provinsi berhubungan dengan data "
         "mangrove yang disajikan, sedangkan kelas HasilValidasi menggambarkan informasi "
         "evaluasi model segmentasi mangrove. Kelas MetodePengolahan menggambarkan "
         "informasi mengenai sumber citra, tahun data, resolusi, metode klasifikasi, dan "
         "nilai Minimum Mapping Unit (MMU), serta berhubungan dengan kelas "
         "AmbangKesehatan yang menyimpan batas kelas kesehatan mangrove. Setiap kelas "
         "dilengkapi atribut dan metode yang menggambarkan fungsi penyajian informasi "
         "tersebut.")

# 185 - ERD entities
set_text(P[185],
         "Berdasarkan ERD yang dirancang, struktur data website Mangrove Sumatera "
         "terdiri atas tujuh entitas yang saling berhubungan, yaitu METADATA, "
         "RINGKASAN_MANGROVE, PROVINSI, AMBANG_KESEHATAN, VALIDASI, VALIDASI_WILAYAH, "
         "dan ANALISIS_SENSITIVITAS. Entitas METADATA berfungsi sebagai entitas utama "
         "yang merepresentasikan informasi umum mengenai data analisis, seperti judul, "
         "sensor, tahun data, resolusi, dan ukuran grid. Entitas ini berhubungan dengan "
         "RINGKASAN_MANGROVE yang merepresentasikan total luas mangrove, luas berdasarkan "
         "kategori kesehatan, serta persentase masing-masing kategori, dan dengan "
         "AMBANG_KESEHATAN yang merepresentasikan nilai batas kelas kesehatan beserta "
         "Minimum Mapping Unit (MMU). Entitas PROVINSI merepresentasikan informasi luas "
         "dan kondisi mangrove pada sepuluh provinsi di Sumatera, dengan atribut berupa "
         "nama provinsi, luas total, luas setiap kategori kesehatan, serta luas "
         "pembanding dari Peta Mangrove Nasional (PMN) tahun 2025. Entitas VALIDASI "
         "merepresentasikan informasi evaluasi model segmentasi, yang mencakup jumlah "
         "titik validasi, nilai Intersection over Union (IoU), F1-score, precision, "
         "recall, dan Overall Accuracy, sedangkan VALIDASI_WILAYAH merinci hasil "
         "validasi menurut provinsi melalui Foreign Key. Entitas ANALISIS_SENSITIVITAS "
         "merepresentasikan hasil analisis sensitivitas terhadap variasi ambang, yang "
         "mencakup nilai variasi serta luas mangrove pada setiap kategori kesehatan. "
         "Hubungan antarentitas digambarkan menggunakan relasi dan kardinalitas, dan "
         "setiap entitas dilengkapi Primary Key sebagai identitas utama serta Foreign "
         "Key sebagai penghubung dengan entitas lain.")

# 211 - dangling "Tabel"
set_text(P[211],
         "Seluruh tahapan pembangunan solusi yang telah dilakukan dirangkum dalam "
         "Tabel 3.1.")

# 215 - tahapan vs aktivitas
sub(P[215], "sepuluh tahapan kegiatan", "sepuluh aktivitas kegiatan")

# 216 - no S-curve figure exists in this document
set_text(P[216],
         "Setiap tahapan memiliki jadwal dan penanggung jawab masing-masing. "
         "Perkembangan proyek digambarkan melalui bobot pekerjaan setiap minggu, "
         "sehingga progres rencana dapat dihitung secara kumulatif hingga mencapai 100% "
         "pada akhir November. Jadwal, pembagian tanggung jawab, dan bobot pekerjaan "
         "disajikan pada Tabel 3.2.")

# 222 - wrong cross-reference + wrong month index
sub(P[222], "Berdasarkan Tabel 3.2 dan Gambar 3.2,", "Berdasarkan Tabel 3.2,")
sub(P[222], "76% pada akhir Oktober (M4)", "76% pada akhir Oktober (M8)")
sub(P[222], "100% pada akhir November (M4)", "100% pada akhir November (M12)")

# 224 - align with the activity weights actually used in Tabel 3.2
set_text(P[224],
         "Aktivitas dengan bobot terbesar adalah A7 (klasifikasi kesehatan dan "
         "perhitungan luas) sebesar 15%, diikuti A3 (preprocessing citra) dan A4 "
         "(pelabelan dan penyusunan dataset) masing-masing sebesar 12%. Hal ini "
         "menunjukkan bahwa pengolahan data citra dan penurunan kelas kesehatan "
         "merupakan bagian terbesar dalam pelaksanaan proyek monitoring kesehatan "
         "mangrove.")

# 232 - refers to the wrong table
sub(P[232], "disajikan pada Tabel 3.2.", "disajikan pada Tabel 3.3.")

# 239 - missing resolution, wrong figure number, wrong threshold
set_text(P[239],
         "Tab Peta merupakan halaman yang menampilkan persebaran kondisi kesehatan "
         "mangrove di seluruh wilayah Sumatera secara spasial (Gambar 3.2). Peta ini "
         "menggunakan data Fractional Canopy Cover (FCC) tahun 2023 dari dataset "
         "CGMD-AFCC30 dengan resolusi spasial 30 meter. Pengguna dapat memilih provinsi "
         "tertentu melalui fitur filter untuk memperbesar tampilan wilayah dan "
         "menampilkan detail peta. Selain itu, tersedia fitur layer peta yang terdiri "
         "dari kesehatan mangrove, extent mangrove, dan batas administrasi provinsi "
         "yang dapat diaktifkan atau dinonaktifkan sesuai kebutuhan. Legenda peta "
         "menampilkan tiga kategori kondisi kesehatan mangrove, yaitu sehat (≥70%), "
         "sedang (30–70%), dan jarang (<30%).")

# 252 / 253 - broken sentences in 3.3.4
set_text(P[252],
         "Pada Gambar 3.4, informasi disajikan dalam bentuk tabel yang memudahkan "
         "pengguna untuk melihat dan membandingkan kondisi mangrove antarprovinsi. "
         "Selain itu, terdapat data pembanding dari Peta Mangrove Nasional (PMN) tahun "
         "2025 yang digunakan untuk melihat perbedaan hasil perhitungan luas mangrove "
         "antara data FCC 2023 dan data PMN 2025.")
set_text(P[253],
         "Melalui Tab Provinsi, pengguna dapat mengetahui provinsi yang memiliki luas "
         "mangrove paling besar hingga paling kecil, serta melihat komposisi kondisi "
         "kesehatan mangrove pada setiap wilayah. Dengan adanya halaman ini, hasil "
         "analisis dapat disajikan secara lebih terperinci sehingga lebih mudah dipahami "
         "dan digunakan untuk membandingkan kondisi serta persebaran mangrove pada "
         "sepuluh provinsi di Sumatera.")

# 258 - duplicated "Pada"
set_text(P[258],
         "Pada Gambar 3.5, Tab Metode menampilkan beberapa tahapan pengolahan data. "
         "Tahap pertama adalah pengambilan data Fractional Canopy Cover (FCC) tahun "
         "2023 dari dataset CGMD-AFCC30 yang bersumber dari citra satelit Landsat dengan "
         "resolusi spasial 30 meter. Tahap kedua adalah pemilihan tile data berukuran "
         "1° × 1° yang mencakup wilayah sepuluh provinsi pesisir Sumatera, kemudian "
         "dilakukan pemotongan data menggunakan batas administrasi wilayah.")

# 259 - threshold
sub(P[259], "jarang dengan nilai 30%-10%", "jarang dengan nilai <30%")

# 264 - five test types, not four
sub(P[264],
    "meliputi functional testing, performance testing, compatibility testing, dan security testing.",
    "meliputi functional testing, usability testing, security testing, performance testing, dan compatibility testing.")

# ------------------------------------------------------- 3. captions
CAPTIONS = {
    145: "Gambar 2.1 Use Case Diagram Website Mangrove Sumatera",
    171: "Gambar 2.5 Activity Diagram Melihat Metode Pengolahan Data",
    175: "Gambar 2.6 Sequence Diagram",
    179: "Gambar 2.7 Class Diagram Website Mangrove Sumatera",
    184: "Gambar 2.8 ERD Mangrove Sumatera",
    241: "Gambar 3.2 Tampilan Tab Peta Kesehatan Mangrove Sumatera",
    247: "Gambar 3.3 Tampilan Tab Ringkasan Kesehatan Mangrove Sumatera",
    251: "Gambar 3.4 Tab Provinsi Kesehatan Mangrove Sumatera",
    257: "Gambar 3.5 Tab Metode Kesehatan Mangrove Sumatera",
}
for idx, text in CAPTIONS.items():
    set_text(P[idx], text)

# in-text figure reference after deleting two activity diagrams
sub(P[172], "Berdasarkan Gambar 2.7,", "Berdasarkan Gambar 2.5,")

# ------------------------------------------------------- 4. images
IMG = {
    144: "fig_2_1_usecase.png",
    150: "fig_2_2_act_beranda.png",
    154: "fig_2_3_act_peta.png",
    158: "fig_2_4_act_ringkasan.png",
    170: "fig_2_6_act_metode.png",
    174: "fig_2_7_sequence.png",
    178: "fig_2_8_class.png",
    183: "fig_2_9_erd.png",
    194: "fig_3_1_flow.png",
    240: "shot_peta.png",
    246: "shot_ringkasan.png",
    250: "shot_provinsi.png",
    256: "shot_metode.png",
}
RID_AT = {}
for _i, _p in enumerate(P):
    _b = _p._p.findall(".//" + qn("a:blip"))
    if _b:
        RID_AT[_i] = _b[0].get(qn("r:embed"))

for idx, fname in IMG.items():
    par = P[idx]
    path = os.path.join(FIGS, fname)
    if not os.path.exists(path):
        print("MISSING", path)
        continue
    blips = par._p.findall(".//" + qn("a:blip"))
    if not blips:
        want = RID_AT.get(idx)
        for q in P:
            bb = q._p.findall(".//" + qn("a:blip"))
            if bb and want and bb[0].get(qn("r:embed")) == want:
                par, blips = q, bb
                break
    if not blips:
        # the drawing was dropped by an earlier edit: re-insert it here
        for child in list(par._p):
            if child.tag != qn("w:pPr"):
                par._p.remove(child)
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.add_run().add_picture(path, width=Cm(9.8))
        print("re-inserted image at", idx)
        continue
    rid = blips[0].get(qn("r:embed"))
    part = d.part.related_parts[rid]
    part._blob = open(path, "rb").read()
    iw, ih = Image.open(path).size
    orig = list(par._p.iter(qn("wp:extent")))[0]
    ocx, ocy = int(orig.get("cx")), int(orig.get("cy"))
    if ih / iw > 1.0:
        tw = 10.5
        th = tw * ih / iw
        if th > 15.0:
            th = 15.0
            tw = th * iw / ih
        ncx, ncy = int(tw * 360000), int(th * 360000)
    else:
        # landscape artwork (dashboard screenshots): cap the height so the
        # caption still fits on the same page as the surrounding text
        th = 7.5
        tw = th * iw / ih
        if tw > 15.5:
            tw = 15.5
            th = tw * ih / iw
        ncx, ncy = int(tw * 360000), int(th * 360000)
    for ext in list(par._p.iter(qn("wp:extent"))) + list(par._p.iter(qn("a:ext"))):
        if ext.get("cx") is None:
            continue
        ext.set("cx", str(ncx))
        ext.set("cy", str(ncy))

# ------------------------------------------------------- 5. drop two activity diagrams
for idx in range(161, 169):
    delete_par(P[idx])

# ------------------------------------------------------- 6. timeline: real table, landscape
caption = P[217]          # "Tabel 3.2 Timeline, penanggung jawab, dan progres Capstone Project"
emf_par = P[218]          # paragraph holding image13.emf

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
MINGGU = [3, 8, 13, 8, 8, 13, 14, 9, 13, 6, 2, 3]

delete_par(emf_par)


def sectpr_for(anchor_el, landscape=False):
    """Copy the sectPr that governs content at anchor_el."""
    seen = False
    tmpl = None
    for node in body.iter():
        if node is anchor_el:
            seen = True
            continue
        if seen and node.tag == qn("w:sectPr"):
            tmpl = node
            break
    if tmpl is None:
        tmpl = body.find(qn("w:sectPr"))
    sp = copy.deepcopy(tmpl)
    for e in sp.findall(qn("w:pgNumType")):
        sp.remove(e)
    if landscape:
        pg = sp.find(qn("w:pgSz"))
        w, h = pg.get(qn("w:w")), pg.get(qn("w:h"))
        pg.set(qn("w:w"), h)
        pg.set(qn("w:h"), w)
        pg.set(qn("w:orient"), "landscape")
    return sp


def break_par(sectpr, before_el):
    p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    spacing = OxmlElement("w:spacing")
    spacing.set(qn("w:before"), "0")
    spacing.set(qn("w:after"), "0")
    spacing.set(qn("w:line"), "20")
    spacing.set(qn("w:lineRule"), "exact")
    pPr.append(spacing)
    rPr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "2")
    rPr.append(sz)
    pPr.append(rPr)
    pPr.append(sectpr)
    p.append(pPr)
    before_el.addprevious(p)
    return p


# open landscape section right before the caption
break_par(sectpr_for(caption._p, landscape=False), caption._p)

n_cols = 16
tbl = d.add_table(rows=1, cols=n_cols)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl.autofit = False


def cell_text(cell, s, bold=False, size=8, align=WD_ALIGN_PARAGRAPH.CENTER):
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    r = p.add_run(str(s))
    r.bold = bold
    r.font.size = Pt(size)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def month_of(i):
    return "Sep" if i < 3 else ("Okt" if i < 9 else "Nov")


hdr = (["No", "Aktivitas"]
       + [f"{month_of(i)}\nM{i + 1}" for i in range(12)]
       + ["Bobot\n(%)", "Penanggung\nJawab"])
for i, h in enumerate(hdr):
    cell_text(tbl.cell(0, i), h, bold=True, size=7.5)
    shade(tbl.cell(0, i), "DCE6F1")

for kode, akt, bobot, pic, tahap, weeks in JADWAL:
    row = tbl.add_row()
    cell_text(row.cells[0], kode)
    cell_text(row.cells[1], akt, align=WD_ALIGN_PARAGRAPH.LEFT)
    for i, v in enumerate(weeks):
        cell_text(row.cells[2 + i], v if v else "-")
    cell_text(row.cells[14], bobot)
    cell_text(row.cells[15], pic, align=WD_ALIGN_PARAGRAPH.LEFT)

row = tbl.add_row()
cell_text(row.cells[0], "")
cell_text(row.cells[1], "Total bobot mingguan (%)", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT)
for i, v in enumerate(MINGGU):
    cell_text(row.cells[2 + i], v, bold=True)
cell_text(row.cells[14], sum(a[2] for a in JADWAL), bold=True)
cell_text(row.cells[15], "")

widths = [0.8, 4.2] + [1.12] * 12 + [1.5, 3.0]
tbl.autofit = False  # sets w:tblLayout type="fixed" in the correct schema position
tblPr = tbl._tbl.tblPr
_tw = tblPr.find(qn("w:tblW"))
_tw.set(qn("w:type"), "dxa")
_tw.set(qn("w:w"), str(int(sum(widths) * 567)))
# tight cell margins so narrow columns do not break words
mar = OxmlElement("w:tblCellMar")
for side in ("left", "right"):
    e = OxmlElement("w:" + side)
    e.set(qn("w:w"), "0")
    e.set(qn("w:type"), "dxa")
    mar.append(e)
look = tblPr.find(qn("w:tblLook"))
if look is not None:
    look.addprevious(mar)
else:
    tblPr.append(mar)
grid = tbl._tbl.find(qn("w:tblGrid"))
for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
    gc.set(qn("w:w"), str(int(w * 567)))

# merged cells: tcW must equal the sum of the spanned grid columns
tw = [int(w * 567) for w in widths]
for tr in tbl._tbl.findall(qn("w:tr")):
    idx = 0
    for tc in tr.findall(qn("w:tc")):
        tcPr = tc.find(qn("w:tcPr"))
        if tcPr is None:
            tcPr = OxmlElement("w:tcPr")
            tc.insert(0, tcPr)
        gs = tcPr.find(qn("w:gridSpan"))
        span = int(gs.get(qn("w:val"))) if gs is not None else 1
        w = sum(tw[idx:idx + span])
        tcW = tcPr.find(qn("w:tcW"))
        if tcW is None:
            tcW = OxmlElement("w:tcW")
            tcPr.insert(0, tcW)
        tcW.set(qn("w:w"), str(w))
        tcW.set(qn("w:type"), "dxa")
        # cell-level margins override the TableGrid style (LibreOffice honours these)
        for old in tcPr.findall(qn("w:tcMar")):
            tcPr.remove(old)
        tcMar = OxmlElement("w:tcMar")
        for side in ("top", "left", "bottom", "right"):
            e = OxmlElement("w:" + side)
            e.set(qn("w:w"), "0")
            e.set(qn("w:type"), "dxa")
            tcMar.append(e)
        anchor_el = tcPr.find(qn("w:shd"))
        if anchor_el is None:
            anchor_el = tcW
        anchor_el.addnext(tcMar)
        idx += span

# pengesahan signature table: give the name column room
try:
    for t0 in [t_ for t_ in d.tables[:2] if len(t_.columns) == 2]:
        _w = [6.4, 3.2]
        _g = t0._tbl.find(qn("w:tblGrid"))
        for gc, w in zip(_g.findall(qn("w:gridCol")), _w):
            gc.set(qn("w:w"), str(int(w * 567)))
        for r in t0.rows:
            for i, w in enumerate(_w):
                tc = r.cells[i]._tc
                tcPr = tc.get_or_add_tcPr()
                tcW = tcPr.find(qn("w:tcW"))
                if tcW is None:
                    tcW = OxmlElement("w:tcW")
                    tcPr.insert(0, tcW)
                tcW.set(qn("w:w"), str(int(w * 567)))
                tcW.set(qn("w:type"), "dxa")
except Exception as exc:
    print("pengesahan table skip:", exc)

# NIDN was duplicated as "NIDN:  NIDN: 0004028501"
for par in d.paragraphs:
    if "NIDN" in par.text:
        new_txt = re.sub(r"NIDN:\s*NIDN:\s*", "NIDN: ", par.text)
        if new_txt != par.text:
            set_text(par, new_txt)
for t_ in d.tables:
    for row in t_.rows:
        for cell in row.cells:
            for par in cell.paragraphs:
                if "NIDN" in par.text:
                    new_txt = re.sub(r"NIDN:\s*NIDN:\s*", "NIDN: ", par.text)
                    if new_txt != par.text:
                        set_text(par, new_txt)

caption._p.addnext(tbl._tbl)

# ---- post-pass: paragraphs whose index shifted after deletions -------------
SEQ_TEXT = (
    "Berdasarkan Sequence Diagram yang dirancang, interaksi antara pengguna dan sistem pada "
    "website Mangrove Sumatera mencakup lima fungsi utama, yaitu melihat beranda, melihat peta "
    "kesehatan mangrove, melihat ringkasan data mangrove, melihat data per provinsi, dan melihat "
    "metode pengolahan data. Proses dimulai ketika pengguna mengakses masing-masing fungsi melalui "
    "website. Pada fungsi melihat beranda, sistem menyiapkan dan menampilkan informasi awal "
    "mengenai website Mangrove Sumatera. Selanjutnya, ketika pengguna memilih menu peta, sistem "
    "mengambil dan menampilkan sebaran kesehatan mangrove pada basemap satelit. Pada menu "
    "ringkasan, sistem menampilkan informasi statistik mengenai luas dan kondisi kesehatan "
    "mangrove. Ketika pengguna memilih menu Provinsi, sistem menyajikan luas mangrove setiap "
    "provinsi di Sumatera beserta perbandingannya terhadap Peta Mangrove Nasional (PMN) tahun "
    "2025. Sementara itu, pada menu Metode, sistem menyajikan informasi mengenai sumber citra "
    "satelit serta tahapan pengolahan dan analisis yang digunakan dalam proyek. Setelah informasi "
    "dari masing-masing fungsi ditampilkan, pengguna dapat melihat dan memperoleh informasi sesuai "
    "dengan menu yang dipilih. Dengan demikian, Sequence Diagram menggambarkan urutan komunikasi "
    "dan pertukaran informasi antara pengguna dan komponen sistem dalam menyediakan lima fungsi "
    "utama website Mangrove Sumatera."
)

for par in d.paragraphs:
    t = par.text
    if t.startswith("Berdasarkan Sequence Diagram"):
        set_text(par, SEQ_TEXT)
    elif t.startswith("Entity Relationship Diagram (ERD) merupakan"):
        set_text(par, t.replace("data kecamatan", "data provinsi"))

# ---- page numbering: one continuous sequence, footer on every section -------
sects = list(d.element.body.iter(qn("w:sectPr")))
body_footer = None
for s in sects[5:]:
    ref = s.find(qn("w:footerReference"))
    if ref is not None:
        body_footer = ref.get(qn("r:id"))
        break

for i, s in enumerate(sects):
    pg = s.find(qn("w:pgNumType"))
    if i < 5:  # front matter: roman numerals i, ii, iii ...
        if i >= 1:
            for fr in s.findall(qn("w:footerReference")):
                s.remove(fr)
            fr = OxmlElement("w:footerReference")
            fr.set(qn("w:type"), "default")
            fr.set(qn("r:id"), "rId13")
            s.insert(0, fr)
            for tp in s.findall(qn("w:titlePg")):
                s.remove(tp)
        if pg is None:
            pg = OxmlElement("w:pgNumType")
            s.insert(0, pg)
        pg.set(qn("w:fmt"), "lowerRoman")
        if i == 0:
            pg.set(qn("w:start"), "0")  # cover is page 0 -> pengesahan = i
            for fr in s.findall(qn("w:footerReference")):
                s.remove(fr)
        elif pg.get(qn("w:start")) is not None:
            del pg.attrib[qn("w:start")]
    else:  # main body: arabic, continuous from BAB I
        if pg is not None:
            for attr in ("w:start", "w:fmt"):
                if pg.get(qn(attr)) is not None:
                    del pg.attrib[qn(attr)]
        if i == 5:  # BAB I starts at page 1
            if pg is None:
                pg = OxmlElement("w:pgNumType")
                s.insert(0, pg)
            pg.set(qn("w:start"), "1")
        if body_footer and s.find(qn("w:footerReference")) is None:
            fr = OxmlElement("w:footerReference")
            fr.set(qn("w:type"), "default")
            fr.set(qn("r:id"), body_footer)
            s.insert(0, fr)
        # "different first page" would leave the first page of a section blank
        for tp in s.findall(qn("w:titlePg")):
            s.remove(tp)

# closing break: insert after the table element
close_p = OxmlElement("w:p")
close_pPr = OxmlElement("w:pPr")
_cs = OxmlElement("w:spacing")
_cs.set(qn("w:before"), "0")
_cs.set(qn("w:after"), "0")
_cs.set(qn("w:line"), "20")
_cs.set(qn("w:lineRule"), "exact")
close_pPr.append(_cs)
_crPr = OxmlElement("w:rPr")
_csz = OxmlElement("w:sz")
_csz.set(qn("w:val"), "2")
_crPr.append(_csz)
close_pPr.append(_crPr)
close_pPr.append(sectpr_for(tbl._tbl, landscape=True))
close_p.append(close_pPr)
tbl._tbl.addnext(close_p)

# ------------------------------------------------------- 7. Tabel 3.4 cleanup
t34 = None
for t in d.tables:
    head = " ".join(c.text for c in t.rows[0].cells)
    if "Prngujian" in head or "Compatibility" in head:
        t34 = t
        break
if t34 is None:
    raise SystemExit("Tabel 3.4 not found")
for r in t34.rows[1:]:
    v = r.cells[0].text.strip()
    if v and v[0].isdigit() and v == v[0] * len(v):
        set_text(r.cells[0].paragraphs[0], v[0])
hdr_cells = t34.rows[0].cells
set_text(hdr_cells[0].paragraphs[0], "No")
set_text(hdr_cells[2].paragraphs[0], "Hasil Pengujian")
for row in t34.rows:
    for c in row.cells:
        sub(c.paragraphs[0], "Waktu waktu loading", "Waktu loading")

# ------------------------------------------------------- 8. 3.3.6 evaluation subsection
anchor = P[262]  # empty paragraph right before heading "Pengujian Hasil Capstone Project"
h316 = clone_par(P[231], "3.3.6 Evaluasi Model Deep Learning")
p1 = clone_par(P[232],
               "Model segmentasi mangrove dievaluasi pada 495 titik validasi yang tidak "
               "digunakan pada saat pelatihan. Kinerja model diukur menggunakan "
               "Intersection over Union (IoU), F1-score, dan Overall Accuracy (OA), "
               "dengan interval kepercayaan 95% yang diperoleh melalui bootstrap 2.000 "
               "kali resampling pada tingkat titik validasi. Hasil evaluasi disajikan "
               "pada Tabel 3.5.")
cap35 = clone_par(P[235], "Tabel 3.5 Hasil Evaluasi Model Segmentasi Mangrove")
p2 = clone_par(P[232],
               "Nilai IoU sebesar 0,325 menunjukkan bahwa model sudah mampu mengenali "
               "kawasan mangrove, tetapi ketepatan batas antar-kelas kesehatan masih "
               "terbatas. Karena itu, klasifikasi kesehatan pada skala sepuluh provinsi "
               "Sumatera tetap menggunakan ambang Fractional Canopy Cover (FCC) yang "
               "telah dijelaskan pada Bab II, sedangkan model Deep Learning berperan "
               "pada penurunan extent mangrove di wilayah pilot. Keterbatasan ini "
               "menjadi dasar penyusunan saran pengembangan pada Bab IV.")

# reorder: heading, p1, caption, table, p2 -- place before the 3.4 heading
ref = P[263]._p
for el in (h316._p, p1._p, cap35._p):
    ref.addprevious(el)

t35 = d.add_table(rows=4, cols=3)
t35.style = "Table Grid"
t35.alignment = WD_TABLE_ALIGNMENT.CENTER
data35 = [
    ("Metrik", "Nilai", "Interval Kepercayaan 95%"),
    ("IoU", "0,325", "0,270 – 0,379"),
    ("F1-score", "0,490", "0,425 – 0,550"),
    ("Overall Accuracy", "0,627", "0,584 – 0,667"),
]
for i, rowvals in enumerate(data35):
    for j, v in enumerate(rowvals):
        cell_text(t35.cell(i, j), v, bold=(i == 0), size=9,
                  align=WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER)
    if i == 0:
        for c in t35.rows[0].cells:
            shade(c, "DCE6F1")
cap35._p.addnext(t35._tbl)
t35._tbl.addnext(p2._p)

# ------------------------------------------------------- 9. front matter lists
DT = [
    "Tabel 2.1 Kebutuhan Data",
    "Tabel 2.2 Kebutuhan Fungsional",
    "Tabel 2.3 Kebutuhan Nonfungsional",
    "Tabel 3.1 Rekapitulasi Tahapan dan Status Realisasi Capstone Project",
    "Tabel 3.2 Timeline, Penanggung Jawab, dan Progres Capstone Project",
    "Tabel 3.3 Halaman/Komponen dan Fungsi Dashboard",
    "Tabel 3.4 Hasil Pengujian Dashboard",
    "Tabel 3.5 Hasil Evaluasi Model Segmentasi Mangrove",
]
for i, title in enumerate(DT):
    par = P[44 + i]
    set_clean(par, title)
    par.add_run("\t")
    par.add_run("0")
    par.style = d.styles["table of figures"]

DG = [
    "Gambar 2.1 Use Case Diagram Website Mangrove Sumatera",
    "Gambar 2.2 Activity Diagram Melihat Beranda",
    "Gambar 2.3 Activity Diagram Melihat Peta Kesehatan",
    "Gambar 2.4 Activity Diagram Melihat Ringkasan Data",
    "Gambar 2.5 Activity Diagram Melihat Metode Pengolahan Data",
    "Gambar 2.6 Sequence Diagram",
    "Gambar 2.7 Class Diagram Website Mangrove Sumatera",
    "Gambar 2.8 ERD Mangrove Sumatera",
    "Gambar 3.1 Alur Tahapan dan Status Realisasi Capstone Project",
    "Gambar 3.2 Tampilan Tab Peta Kesehatan Mangrove Sumatera",
    "Gambar 3.3 Tampilan Tab Ringkasan Kesehatan Mangrove Sumatera",
    "Gambar 3.4 Tab Provinsi Kesehatan Mangrove Sumatera",
    "Gambar 3.5 Tab Metode Kesehatan Mangrove Sumatera",
]
for i, title in enumerate(DG):
    par = P[53 + i]
    set_clean(par, title)
    par.add_run("\t")
    par.add_run("0")
    par.style = d.styles["table of figures"]
for idx in (66, 67):
    delete_par(P[idx])

# ------------------------------------------------------- save
# ---- drop trailing blank pages ---------------------------------------------
body = d.element.body
for child in list(body.iterchildren()):
    if child.tag == qn("w:sectPr"):
        continue
last_kept = None
for child in reversed(list(body.iterchildren())):
    if child.tag == qn("w:sectPr"):
        continue
    if child.tag != qn("w:p"):
        break
    txt = "".join(child.itertext()).strip()
    has_obj = child.find(".//" + qn("w:drawing")) is not None
    has_sect = child.find(qn("w:pPr") + "/" + qn("w:sectPr")) is not None
    if txt or has_obj or has_sect:
        break
    body.remove(child)

d.save(OUT)
print("saved", OUT)
