"""Generate all report figures as PNG (SVG -> cairosvg).

Figures follow the revised content: five dashboard tabs (Beranda, Peta,
Ringkasan, Provinsi, Metode) and a Sumatra-wide scope.
"""
import os
import cairosvg

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(OUT, exist_ok=True)

FONT = "DejaVu Sans, Arial, sans-serif"
INK = "#1f2933"
MUTED = "#5b6770"
ACCENT = "#1f5f8b"
FILL = "#eef4f9"
FILL2 = "#f7f7f4"
BORDER = "#1f2933"


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#ffffff"/>'
            f'<g font-family="{FONT}" fill="{INK}">{body}</g></svg>')


def txt(x, y, s, fs=15, anchor="middle", bold=False, fill=INK, italic=False):
    w = ' font-weight="bold"' if bold else ""
    i = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{fs}" text-anchor="{anchor}"'
            f' fill="{fill}"{w}{i}>{esc(s)}</text>')


def wrap_text(text, max_chars):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def multiline(cx, cy, lines, fs=15, lh=None, bold=False, fill=INK):
    if isinstance(lines, str):
        lines = [lines]
    lh = lh or fs + 5
    n = len(lines)
    y0 = cy - (n - 1) * lh / 2 + fs * 0.35
    return "".join(txt(cx, y0 + i * lh, s, fs, bold=bold, fill=fill)
                   for i, s in enumerate(lines))


def box(x, y, w, h, lines, fill=FILL, stroke=BORDER, rx=8, fs=15, bold=False,
        dash=None, lw=1.6):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
           f'fill="{fill}" stroke="{stroke}" stroke-width="{lw}"{d}/>')
    if isinstance(lines, str):
        lines = wrap_text(lines, max(10, int((w - 26) / (fs * 0.52))))
    return out + multiline(x + w / 2, y + h / 2, lines, fs, bold=bold)


def arrow(x1, y1, x2, y2, dash=None, label=None, lx=0, ly=0, lw=1.5):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out = (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" '
           f'stroke-width="{lw}"{d} marker-end="url(#ah)"/>')
    if label:
        out += txt((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, 13, fill=MUTED)
    return out


def poly(points, dash=None, lw=1.5):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p = " ".join(f"{a},{b}" for a, b in points)
    return (f'<polyline points="{p}" fill="none" stroke="{INK}" '
            f'stroke-width="{lw}"{d} marker-end="url(#ah)"/>')


DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{INK}"/></marker></defs>')


def save(name, w, h, body, width=None):
    s = svg(w, h, DEFS + body)
    path = os.path.join(OUT, name + ".png")
    cairosvg.svg2png(bytestring=s.encode(), write_to=path,
                     output_width=width or w * 2)
    print("wrote", path)
    return path


# ---------------------------------------------------------------- use case
def use_case():
    W, H = 900, 620
    b = []
    b.append(f'<rect x="250" y="40" width="420" height="540" rx="14" '
             f'fill="{FILL2}" stroke="{MUTED}" stroke-width="1.4"/>')
    b.append(txt(460, 70, "Sistem Dashboard Mangrove Sumatera", 16, bold=True))
    # actor
    ax, ay = 130, 300
    b.append(f'<circle cx="{ax}" cy="{ay-42}" r="17" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    b.append(f'<line x1="{ax}" y1="{ay-25}" x2="{ax}" y2="{ay+25}" stroke="{INK}" stroke-width="1.8"/>')
    b.append(f'<line x1="{ax-26}" y1="{ay-8}" x2="{ax+26}" y2="{ay-8}" stroke="{INK}" stroke-width="1.8"/>')
    b.append(f'<line x1="{ax}" y1="{ay+25}" x2="{ax-20}" y2="{ay+62}" stroke="{INK}" stroke-width="1.8"/>')
    b.append(f'<line x1="{ax}" y1="{ay+25}" x2="{ax+20}" y2="{ay+62}" stroke="{INK}" stroke-width="1.8"/>')
    b.append(txt(ax, ay + 92, "Pengguna", 15, bold=True))
    ucs = ["Melihat Beranda", "Melihat Peta Kesehatan", "Melihat Ringkasan Data",
           "Melihat Data per Provinsi", "Melihat Metode Pengolahan"]
    ys = [110, 210, 310, 410, 510]
    for s, y in zip(ucs, ys):
        b.append(f'<ellipse cx="460" cy="{y}" rx="150" ry="36" fill="{FILL}" stroke="{ACCENT}" stroke-width="1.6"/>')
        b.append(txt(460, y + 5, s, 14))
        b.append(f'<line x1="{ax+30}" y1="{ay-5 if y<310 else (ay+5 if y>310 else ay)}" x2="308" y2="{y}" stroke="{MUTED}" stroke-width="1.2"/>')
    return save("fig_2_1_usecase", W, H, "".join(b))


# ---------------------------------------------------------------- activity
def activity(name, title, nodes, decision=None):
    """nodes: list of (kind, text) kind in start/act/dec/end."""
    n = len(nodes)
    row = 92
    top = 70
    H = top + n * row + 60
    W = 520
    cx = 260
    b = []
    for i, (kind, label) in enumerate(nodes):
        y = top + i * row
        if kind == "start":
            b.append(f'<circle cx="{cx}" cy="{y+22}" r="15" fill="{INK}"/>')
            b.append(arrow(cx, y + 37, cx, y + row - 40))
        elif kind == "end":
            b.append(f'<circle cx="{cx}" cy="{y+22}" r="17" fill="none" stroke="{INK}" stroke-width="2"/>')
            b.append(f'<circle cx="{cx}" cy="{y+22}" r="10" fill="{INK}"/>')
        elif kind == "dec":
            b.append(f'<polygon points="{cx},{y} {cx+135},{y+36} {cx},{y+72} {cx-135},{y+36}" '
                     f'fill="{FILL2}" stroke="{BORDER}" stroke-width="1.6"/>')
            b.append(multiline(cx, y + 36, label, 14))
        else:
            b.append(box(cx - 235, y, 470, 66, label, fs=15))
        if i < n - 1:
            nxt = nodes[i + 1][0]
            if kind != "start" and nxt != "end":
                b.append(arrow(cx, y + 66 if kind != "dec" else y + 72, cx, top + (i + 1) * row - 2))
    b.append(txt(W / 2, 40, title, 17, bold=True))
    return save(name, W, H, "".join(b))


# ---------------------------------------------------------------- sequence
def sequence():
    W, H = 1000, 640
    lanes = [("Pengguna", 110), ("Antarmuka Dashboard", 430), ("Berkas data.json", 800)]
    b = [txt(W / 2, 40, "Sequence Diagram Interaksi Dashboard", 17, bold=True)]
    for label, x in lanes:
        b.append(box(x - 105, 70, 210, 46, [label], fill=FILL, fs=14, bold=True, rx=6))
        b.append(f'<line x1="{x}" y1="116" x2="{x}" y2="{H-40}" stroke="{MUTED}" '
                 f'stroke-width="1.2" stroke-dasharray="7 6"/>')
    msgs = [
        (0, 1, "1. Membuka halaman / memilih menu", 170),
        (1, 2, "2. Meminta data.json", 230),
        (2, 1, "3. Mengembalikan data", 290),
        (1, 1, "4. Merender peta / tabel / grafik", 350),
        (1, 0, "5. Menampilkan informasi", 410),
        (0, 1, "6. Memfilter provinsi", 470),
        (1, 2, "7. Membaca overlay wilayah", 530),
        (1, 0, "8. Menampilkan detail wilayah", 590),
    ]
    for a, c, label, y in msgs:
        if a == c:
            x = lanes[a][1]
            b.append(f'<path d="M {x} {y} h 60 v 26 h -60" fill="none" stroke="{INK}" '
                     f'stroke-width="1.4" marker-end="url(#ah)"/>')
            b.append(txt(x + 80, y + 6, label, 13, anchor="start", fill=MUTED))
        else:
            x1, x2 = lanes[a][1], lanes[c][1]
            s = 1 if x2 > x1 else -1
            b.append(arrow(x1 + 6 * s, y, x2 - 6 * s, y))
            b.append(txt((x1 + x2) / 2, y - 8, label, 13, fill=MUTED))
    return save("fig_2_7_sequence", W, H, "".join(b))


# ---------------------------------------------------------------- class
def class_diagram():
    W, H = 1080, 700
    b = [txt(W / 2, 40, "Class Diagram Dashboard Mangrove Sumatera", 17, bold=True)]

    def cls(x, y, w, name, attrs, meths):
        h1, h2 = 34, 18 * max(len(attrs), len(meths)) + 16
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h1+h2+26}" fill="#ffffff" stroke="{BORDER}" stroke-width="1.6"/>')
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h1}" fill="{FILL}" stroke="{BORDER}" stroke-width="1.6"/>')
        b.append(txt(x + w / 2, y + 23, name, 14, bold=True))
        b.append(f'<line x1="{x}" y1="{y+h1}" x2="{x+w}" y2="{y+h1}" stroke="{BORDER}" stroke-width="1.1"/>')
        yy = y + h1 + 20
        for a in attrs:
            b.append(txt(x + 10, yy, a, 12, anchor="start", fill=INK))
            yy += 18
        b.append(f'<line x1="{x}" y1="{yy-10}" x2="{x+w}" y2="{yy-10}" stroke="{BORDER}" stroke-width="1.1"/>')
        yy += 6
        for m in meths:
            b.append(txt(x + 10, yy, m, 12, anchor="start", fill=MUTED))
            yy += 18

    cls(60, 90, 260, "DashboardMangrove", ["- data: JSON", "- provinsiAktif: String"],
        ["+ muatData()", "+ tampilkanMenu()", "+ filterProvinsi()"])
    cls(430, 90, 240, "PetaKesehatan", ["- layer: Layer[]", "- legenda: Ambang"],
        ["+ tampilkanPeta()", "+ pilihLayer()", "+ zoomWilayah()"])
    cls(790, 90, 240, "RingkasanData", ["- total: Luas", "- persen: Float"],
        ["+ hitungTotal()", "+ tampilkanGrafik()"])
    cls(60, 330, 260, "Provinsi", ["- nama: String", "- luasTotal: Float", "- pmn2025: Float"],
        ["+ luasPerKelas()", "+ rasioPMN()"])
    cls(430, 330, 240, "HasilValidasi", ["- nTitik: Integer", "- iou: Float", "- f1: Float"],
        ["+ hitungMetrik()", "+ intervalKepercayaan()"])
    cls(790, 330, 240, "MetodePengolahan", ["- sensor: String", "- ambang: Ambang"],
        ["+ tampilkanTahapan()"])
    cls(245, 540, 280, "AmbangKesehatan", ["- batasSehat: Float", "- batasSedang: Float"],
        ["+ kelas(nilai)"])

    b.append(poly([(320, 120), (390, 120), (430, 120)]))
    b.append(poly([(670, 120), (730, 120), (790, 120)]))
    b.append(poly([(190, 240), (190, 300), (190, 330)]))
    b.append(poly([(320, 370), (390, 370), (430, 370)]))
    b.append(poly([(670, 370), (730, 370), (790, 370)]))
    b.append(poly([(550, 240), (550, 300), (550, 330)]))
    b.append(poly([(790, 470), (790, 520), (525, 520), (525, 540)]))
    b.append(txt(345, 112, "1", 11, fill=MUTED))
    b.append(txt(715, 112, "1", 11, fill=MUTED))
    return save("fig_2_8_class", W, H, "".join(b))


# ---------------------------------------------------------------- erd
def erd():
    W, H = 1120, 720
    b = [txt(W / 2, 38, "ERD Dashboard Mangrove Sumatera", 17, bold=True)]

    def ent(x, y, w, name, rows):
        h = 32 + 20 * len(rows) + 10
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" stroke="{BORDER}" stroke-width="1.5"/>')
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="32" fill="{FILL}" stroke="{BORDER}" stroke-width="1.5"/>')
        b.append(txt(x + w / 2, y + 22, name, 13, bold=True))
        yy = y + 52
        for r in rows:
            b.append(txt(x + 10, yy, r, 11.5, anchor="start"))
            yy += 20
        return (x, y, w, h)

    ent(40, 80, 250, "METADATA", ["PK id_meta", "judul", "sensor", "tahun", "resolusi", "grid_w", "grid_h"])
    ent(40, 330, 250, "RINGKASAN_MANGROVE", ["PK id_ringkasan", "FK id_meta", "total_ha", "sehat_ha", "sedang_ha", "jarang_ha"])
    ent(390, 80, 250, "AMBANG_KESEHATAN", ["PK id_ambang", "FK id_meta", "batas_sehat", "batas_sedang", "mmu_px"])
    ent(390, 330, 250, "PROVINSI", ["PK id_provinsi", "nama", "sehat_ha", "sedang_ha", "jarang_ha", "pmn2025_ha"])
    ent(760, 80, 300, "VALIDASI", ["PK id_validasi", "FK id_ambang", "n_titik", "iou", "f1", "precision", "recall", "oa"])
    ent(760, 330, 300, "VALIDASI_WILAYAH", ["PK id_val_wilayah", "FK id_validasi", "FK id_provinsi", "n_titik", "iou", "f1"])
    ent(390, 560, 250, "ANALISIS_SENSITIVITAS", ["PK id_sens", "FK id_provinsi", "variasi", "sehat_ha", "degraded_ha"])

    def rel(pts, l1, l2, x1, y1, x2, y2):
        b.append(poly(pts, lw=1.4))
        b.append(txt(x1, y1, l1, 11, fill=MUTED))
        b.append(txt(x2, y2, l2, 11, fill=MUTED))

    rel([(290, 120), (340, 120), (390, 120)], "1", "1", 305, 112, 372, 112)
    rel([(165, 262), (165, 300), (165, 330)], "1", "1", 172, 285, 172, 322)
    # METADATA -> PROVINSI (setiap provinsi berada dalam satu metadata analisis)
    rel([(290, 150), (350, 150), (350, 300), (515, 300), (515, 330)],
        "1", "N", 302, 142, 505, 292)
    rel([(640, 120), (700, 120), (760, 120)], "1", "1", 655, 112, 742, 112)
    rel([(910, 280), (910, 300), (910, 330)], "1", "N", 918, 288, 918, 322)
    rel([(640, 360), (700, 360), (760, 360)], "1", "N", 655, 352, 742, 352)
    rel([(515, 480), (515, 520), (515, 560)], "1", "N", 522, 500, 522, 552)
    return save("fig_2_9_erd", W, H, "".join(b))


# ---------------------------------------------------------------- flow
def flow():
    W, H = 1180, 520
    b = [txt(W / 2, 36, "Alur Tahapan dan Status Realisasi Capstone Project", 17, bold=True)]
    phases = [
        ("Fase 1\nPerancangan", "#f6e2c8", "#c98b32"),
        ("Fase 2\nPengumpulan & Pengolahan Data", "#d8e8f5", "#3b7fb5"),
        ("Fase 3\nAnalisis Kondisi", "#d9ecdc", "#3f8f57"),
        ("Fase 4\nPengembangan Website", "#e4dcf2", "#6f52a8"),
        ("Fase 5\nPengujian & Pelaporan", "#f6d9d9", "#b04a4a"),
    ]
    xs = [50, 270, 490, 710, 930]
    for (label, fill, stroke), x in zip(phases, xs):
        b.append(f'<rect x="{x}" y="62" width="200" height="52" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        b.append(multiline(x + 100, 88, label.split("\n"), 12.5, lh=17))
        b.append(f'<line x1="{x+100}" y1="114" x2="{x+100}" y2="150" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    stages = [
        ("T1", "Analisis\nkebutuhan", 0, True),
        ("T2", "Pengumpulan\ndata Sentinel-2", 1, True),
        ("T3", "Preprocessing\n& dataset", 1, True),
        ("T4", "Pelatihan model\nDeep Learning", 1, True),
        ("T5", "Analisis luas\n& kesehatan", 2, True),
        ("T6", "Pengembangan\ndashboard", 3, True),
        ("T7", "Pengujian &\nlaporan", 4, False),
    ]
    y = 160
    per = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
    placed = {}
    for code, label, ph, done in stages:
        idx = per[ph]
        per[ph] += 1
        x = xs[ph] + 15
        w = 170
        yy = y + idx * 100
        placed[code] = (x, yy, w)
        fill = phases[ph][1]
        dash = None if done else "7 5"
        b.append(f'<rect x="{x}" y="{yy}" width="{w}" height="72" rx="7" fill="{fill}" '
                 f'stroke="{phases[ph][2]}" stroke-width="1.5"'
                 + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
        b.append(txt(x + w / 2, yy + 22, code, 13, bold=True))
        b.append(multiline(x + w / 2, yy + 46, label.split("\n"), 11.5, lh=15))
    # vertical arrows between stacked stages inside the same phase
    order = [s[0] for s in stages]
    for a, c in zip(order, order[1:]):
        ax, ay, aw = placed[a]
        cx_, cy_, cw = placed[c]
        if ax == cx_:
            b.append(arrow(ax + aw / 2, ay + 72, cx_ + cw / 2, cy_ - 2))
    # connectors between phases
    for i in range(4):
        b.append(arrow(xs[i] + 200, 88, xs[i + 1] - 2, 88, lw=1.3))
    b.append(txt(60, 470, "Keterangan:", 12.5, anchor="start", bold=True))
    b.append(f'<rect x="150" y="458" width="26" height="16" fill="#d8e8f5" stroke="#3b7fb5"/>')
    b.append(txt(184, 471, "selesai", 12, anchor="start"))
    b.append(f'<rect x="260" y="458" width="26" height="16" fill="#ffffff" stroke="#3b7fb5" stroke-dasharray="5 4"/>')
    b.append(txt(294, 471, "berjalan", 12, anchor="start"))
    return save("fig_3_1_flow", W, H, "".join(b))


if __name__ == "__main__":
    use_case()
    activity("fig_2_2_act_beranda", "Activity Diagram Melihat Beranda", [
        ("start", ""), ("act", "Membuka dashboard"),
        ("act", "Memuat data.json"), ("act", "Menampilkan beranda dan ringkasan"),
        ("act", "Pengguna membaca informasi"), ("end", "")])
    activity("fig_2_3_act_peta", "Activity Diagram Melihat Peta Kesehatan", [
        ("start", ""), ("act", "Memilih menu Peta"),
        ("act", "Memuat overlay dan batas provinsi"),
        ("act", "Menampilkan peta kesehatan"),
        ("act", "Memilih layer / filter provinsi"),
        ("act", "Menampilkan detail wilayah"), ("end", "")])
    activity("fig_2_4_act_ringkasan", "Activity Diagram Melihat Ringkasan Data", [
        ("start", ""), ("act", "Memilih menu Ringkasan"),
        ("act", "Membaca data total dan per kelas"),
        ("act", "Menampilkan grafik dan tabel"), ("end", "")])
    activity("fig_2_5_act_provinsi", "Activity Diagram Melihat Data per Provinsi", [
        ("start", ""), ("act", "Memilih menu Provinsi"),
        ("act", "Membaca data sepuluh provinsi"),
        ("act", "Membandingkan dengan PMN 2025"),
        ("act", "Menampilkan tabel per provinsi"), ("end", "")])
    activity("fig_2_6_act_metode", "Activity Diagram Melihat Metode Pengolahan", [
        ("start", ""), ("act", "Memilih menu Metode"),
        ("act", "Memuat tahapan dan ambang"),
        ("act", "Menampilkan penjelasan metode"), ("end", "")])
    sequence()
    class_diagram()
    erd()
    flow()
