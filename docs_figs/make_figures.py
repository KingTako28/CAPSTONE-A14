"""Generate every figure used in BAB III (Chapter 3) of the mangrove report."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = "/home/ubuntu/mangrove_v2/docs_figs"
os.makedirs(OUT, exist_ok=True)
DATA = json.load(open("/home/ubuntu/mangrove_v2/dashboard/data.json"))

GREEN = "#2E7D5B"
DARK = "#1F3D33"
LIGHT = "#8FD1B0"
GREY = "#6B7A74"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.edgecolor": "#B8C4BF",
    "axes.labelcolor": DARK,
    "text.color": DARK,
})


def save(fig, name):
    path = f"{OUT}/{name}"
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)


# ---------------------------------------------------------------- figure 3.1
def fig_flow():
    steps = [
        ("1. Akuisisi data", "Sentinel-2 L2A 2025\nCGMD-AFCC30 2023\nPMN KLHK 2025"),
        ("2. Pra-pemrosesan", "Masking awan, koreksi\natmosfer, komposit median,\ngrid 20 m"),
        ("3. Segmentasi extent", "U-Net v2b (7,77 juta\nparameter), MMU 10 px,\nfilter morfologi"),
        ("4. Klasifikasi kesehatan", "NDVI dan NDMI, 3 kelas,\nMMU 10 px, uji\nsensitivitas ambang"),
        ("5. Validasi", "495 titik label manusia,\nbootstrap 2.000 resample,\nestimasi luas Olofsson"),
        ("6. Dashboard", "Leaflet, 10 provinsi,\n20 overlay, 5 halaman,\npenyaji statis"),
        ("7. Pengujian", "Unit, fungsional, performa,\nkompatibilitas, keamanan,\nusability"),
    ]
    fig, ax = plt.subplots(figsize=(9.4, 4.3))
    ax.set_xlim(0, 9.4)
    ax.set_ylim(0, 4.3)
    ax.axis("off")
    w, h = 2.02, 1.28
    rows = [(3.0, steps[:4]), (0.85, steps[4:])]
    positions = []
    for y, group in rows:
        offset = 0.35 if len(group) == 4 else 0.35
        for i, (title, body) in enumerate(group):
            x = offset + i * (w + 0.34)
            ax.add_patch(FancyBboxPatch((x, y), w, h,
                                        boxstyle="round,pad=0.02,rounding_size=0.08",
                                        facecolor="#F1F8F4", edgecolor=GREEN, linewidth=1.2))
            ax.text(x + w / 2, y + h - 0.24, title, ha="center", va="center",
                    fontsize=8.0, fontweight="bold", color=DARK)
            ax.text(x + w / 2, y + h / 2 - 0.16, body, ha="center", va="center",
                    fontsize=6.8, color=GREY, linespacing=1.45)
            positions.append((x, y))
    for i in range(3):
        x, y = positions[i]
        ax.add_patch(FancyArrowPatch((x + w + 0.02, y + h / 2),
                                     (x + w + 0.32, y + h / 2),
                                     arrowstyle="-|>", mutation_scale=9,
                                     color=GREEN, linewidth=1.1))
    # elbow from stage 4 down to stage 5
    x4, y4 = positions[3]
    x5, y5 = positions[4]
    ax.plot([x4 + w / 2, x4 + w / 2], [y4, y5 + h + 0.36], color=GREEN, linewidth=1.1)
    ax.plot([x4 + w / 2, x5 + w / 2], [y5 + h + 0.36, y5 + h + 0.36],
            color=GREEN, linewidth=1.1)
    ax.add_patch(FancyArrowPatch((x5 + w / 2, y5 + h + 0.36), (x5 + w / 2, y5 + h + 0.02),
                                 arrowstyle="-|>", mutation_scale=9, color=GREEN,
                                 linewidth=1.1))
    for i in (4, 5):
        x, y = positions[i]
        ax.add_patch(FancyArrowPatch((x + w + 0.02, y + h / 2),
                                     (x + w + 0.32, y + h / 2),
                                     arrowstyle="-|>", mutation_scale=9,
                                     color=GREEN, linewidth=1.1))
    ax.text(0.35, 0.38, "Keluaran setiap tahap disimpan sebagai artefak berversi sehingga tahap berikutnya "
                        "dapat dijalankan ulang tanpa mengulang komputasi sebelumnya.",
            fontsize=7.0, color=GREY, style="italic")
    save(fig, "fig_3_1_alur.png")


# ---------------------------------------------------------------- figure 3.2
def fig_gantt():
    weeks = 14
    tasks = [
        ("Studi literatur dan identifikasi masalah", 1, 2, 8, "#9BC7B0"),
        ("Akuisisi citra dan data referensi", 2, 4, 10, "#7FB79A"),
        ("Pra-pemrosesan dan harmonisasi grid", 3, 5, 12, "#6BAA8B"),
        ("Pelabelan titik validasi (600 titik)", 4, 6, 10, "#5C9C7D"),
        ("Pelatihan U-Net v2b dan pemilihan model", 5, 8, 20, "#4C8E6F"),
        ("Klasifikasi kesehatan dan uji ambang", 8, 10, 10, "#3E8062"),
        ("Validasi independen dan estimasi luas", 9, 11, 10, "#347457"),
        ("Dashboard TJT (4 kabupaten)", 11, 12, 8, GREEN),
        ("Ekspansi Sumatera dan integrasi PMN", 12, 13, 7, "#256B4C"),
        ("Pengujian, pengerasan, dan dokumentasi", 13, 14, 5, DARK),
    ]
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9.6, 5.4), height_ratios=[2.5, 1],
                                  gridspec_kw={"hspace": 0.35})
    for i, (name, start, end, weight, color) in enumerate(tasks):
        y = len(tasks) - i
        ax.barh(y, end - start + 1, left=start - 0.5, height=0.62,
                color=color, edgecolor="white", linewidth=0.6)
        ax.text(end + 0.62, y, f"{weight}%", va="center", fontsize=6.4, color=GREY)
    ax.set_yticks(range(1, len(tasks) + 1))
    ax.set_yticklabels([t[0] for t in reversed(tasks)], fontsize=7.2)
    ax.set_xticks(range(1, weeks + 1))
    ax.set_xticklabels([f"M{w}" for w in range(1, weeks + 1)], fontsize=7)
    ax.set_xlim(0.4, weeks + 2.4)
    ax.set_ylim(0.4, len(tasks) + 0.7)
    ax.grid(axis="x", color="#E3EAE6", linewidth=0.7)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.set_title("Gantt chart pelaksanaan Capstone 2 (14 minggu)", fontsize=9.5,
                 fontweight="bold", loc="left", pad=8)

    # S-curve from the same schedule
    progress = np.zeros(weeks)
    for _, start, end, weight, _ in tasks:
        progress[start - 1:end] += weight / (end - start + 1)
    cumulative = np.cumsum(progress)
    cumulative = cumulative / cumulative[-1] * 100
    ax2.plot(range(1, weeks + 1), cumulative, marker="o", markersize=3.6,
             color=GREEN, linewidth=1.8)
    ax2.fill_between(range(1, weeks + 1), cumulative, color=LIGHT, alpha=0.25)
    ax2.set_xticks(range(1, weeks + 1))
    ax2.set_xticklabels([f"M{w}" for w in range(1, weeks + 1)], fontsize=7)
    ax2.set_ylabel("Kumulatif (%)", fontsize=7.5)
    ax2.set_ylim(0, 105)
    ax2.grid(color="#E3EAE6", linewidth=0.7)
    ax2.set_axisbelow(True)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    ax2.set_title("Kurva S rencana penyelesaian", fontsize=9, fontweight="bold",
                  loc="left", pad=6)
    save(fig, "fig_3_2_gantt.png")


# ---------------------------------------------------------------- figure 3.3
def fig_training():
    hist = json.load(open("/home/ubuntu/mangrove_v2/back up/history_v2b.json"))
    ep = [h["epoch"] for h in hist]
    iou = [h["iou"] for h in hist]
    f1 = [h["f1"] for h in hist]
    loss = [h["train_loss"] for h in hist]
    best_i = max(range(len(iou)), key=lambda i: iou[i])

    fig, ax = plt.subplots(figsize=(7.4, 3.5))
    ax.plot(ep, loss, color="#B07A4A", linewidth=1.5, label="Training loss")
    ax.set_xlabel("Epoch", fontsize=8.5)
    ax.set_ylabel("Training loss", fontsize=8.5, color="#B07A4A")
    ax.tick_params(labelsize=8)
    ax2 = ax.twinx()
    ax2.plot(ep, iou, color=GREEN, linewidth=1.6, label="Val IoU")
    ax2.plot(ep, f1, color="#5B8F73", linewidth=1.4, linestyle="--", label="Val F1")
    ax2.set_ylabel("IoU / F1", fontsize=8.5)
    ax2.tick_params(labelsize=8)
    ax2.axvline(ep[best_i], color=GREY, linewidth=0.9, linestyle=":")
    ax2.annotate(f"epoch {ep[best_i]}\nIoU {iou[best_i]:.3f}",
                 xy=(ep[best_i], iou[best_i]), xytext=(34, 0.425),
                 fontsize=7.2, color=GREY,
                 arrowprops=dict(arrowstyle="->", color=GREY, linewidth=0.8))
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=3, fontsize=7.2,
              frameon=False, bbox_to_anchor=(0.5, 1.13))
    ax.grid(alpha=0.22, linestyle=":")
    for s in ("top",):
        ax.spines[s].set_visible(False)
        ax2.spines[s].set_visible(False)
    save(fig, "fig_3_3_kurva_latih.png")


def fig_arch():
    fig, ax = plt.subplots(figsize=(9.4, 4.6))
    ax.set_xlim(0, 9.4)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    def box(x, y, w, h, title, body):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.09",
                                    facecolor="#F1F8F4", edgecolor=GREEN, linewidth=1.2))
        ax.text(x + w / 2, y + h - 0.26, title, ha="center", va="center",
                fontsize=7.8, fontweight="bold")
        ax.text(x + w / 2, y + h / 2 - 0.16, body, ha="center", va="center",
                fontsize=6.4, color=GREY, linespacing=1.4)
        return (x, y, w, h)

    top = [
        ("Sumber data", "Sentinel-2 L2A (GEE)\nCGMD-AFCC30 2023\nPMN KLHK 2025"),
        ("Pipeline offline", "build_assets.py\ntrain, evaluate, health\nkeluaran GeoTIFF + JSON"),
        ("Artefak statis", "data.json 3,2 KB\n20 overlay PNG\n1 GeoJSON batas"),
        ("Lapisan sajian", "serve.py (stdlib)\ngzip, cache, header\nkeamanan"),
    ]
    bot = [
        ("Lapisan jaringan", "Cloudflare Tunnel\nTLS 1.3, HTTP/2\nDNS mangrove..."),
        ("Lapisan klien", "Leaflet 1.9.4\nchart tanpa dependensi\nDOM 5 halaman"),
        ("Pengguna", "Peramban desktop\ndan seluler"),
    ]
    w, h = 2.02, 1.34
    tops = []
    for i, (t, b) in enumerate(top):
        x = 0.35 + i * (w + 0.30)
        tops.append(box(x, 3.0, w, h, t, b))
    for i in range(3):
        x, y, ww, hh = tops[i]
        ax.add_patch(FancyArrowPatch((x + ww + 0.02, y + hh / 2),
                                     (x + ww + 0.28, y + hh / 2),
                                     arrowstyle="-|>", mutation_scale=9,
                                     color=GREY, linewidth=1.0))
    # elbow from serving layer down to network layer
    x4, y4, w4, h4 = tops[3]
    bots = []
    for i, (t, b) in enumerate(bot):
        x = 0.35 + i * (w + 0.30)
        bots.append(box(x, 0.75, w, h, t, b))
    ax.plot([x4 + w4 / 2, x4 + w4 / 2], [y4, 2.32], color=GREY, linewidth=1.0)
    ax.plot([x4 + w4 / 2, bots[0][0] + w / 2], [2.32, 2.32], color=GREY, linewidth=1.0)
    ax.add_patch(FancyArrowPatch((bots[0][0] + w / 2, 2.32),
                                 (bots[0][0] + w / 2, bots[0][1] + h + 0.02),
                                 arrowstyle="-|>", mutation_scale=9, color=GREY,
                                 linewidth=1.0))
    # bottom row flows right to left
    for i in (0, 1):
        x, y, ww, hh = bots[i]
        ax.add_patch(FancyArrowPatch((x + ww + 0.02, y + hh / 2),
                                     (x + ww + 0.28, y + hh / 2),
                                     arrowstyle="-|>", mutation_scale=9,
                                     color=GREY, linewidth=1.0))
    ax.text(0.35, 0.34, "Panah menunjukkan arah ketergantungan: data mengalir dari sumber ke artefak, "
                        "disajikan oleh serve.py, dan diakses pengguna melalui tunnel TLS.",
            fontsize=6.8, color=GREY, style="italic")
    save(fig, "fig_3_3_arsitektur.png")


# ---------------------------------------------------------------- figure 3.6
def fig_province():
    prov = DATA["perProvinsi"]
    names = [p["provinsi"].replace("Kepulauan ", "Kep. ") for p in prov]
    fcc = [p["total_ha"] for p in prov]
    pmn = [p["pmn2025_ha"] for p in prov]
    x = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(9.4, 3.9))
    ax.bar(x - 0.2, fcc, 0.38, label="FCC 2023 (peta)", color=GREEN)
    ax.bar(x + 0.2, pmn, 0.38, label="PMN 2025 (KLHK)", color=LIGHT)
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=28, ha="right", fontsize=7.2)
    ax.set_ylabel("Luas mangrove (ha)", fontsize=8)
    ax.legend(frameon=False, fontsize=7.6)
    ax.grid(axis="y", color="#E3EAE6", linewidth=0.7)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "fig_3_6_provinsi.png")


# ---------------------------------------------------------------- figure 3.7
def fig_health_class():
    prov = DATA["perProvinsi"]
    names = [p["provinsi"].replace("Kepulauan ", "Kep. ") for p in prov]
    sehat = [100 * p["sehat_ha"] / p["total_ha"] for p in prov]
    sedang = [100 * p["sedang_ha"] / p["total_ha"] for p in prov]
    jarang = [100 * p["jarang_ha"] / p["total_ha"] for p in prov]
    y = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    ax.barh(y, sehat, color=GREEN, label="Sehat (FCC ≥ 70%)")
    ax.barh(y, sedang, left=sehat, color="#A8CFBB", label="Sedang (40–70%)")
    ax.barh(y, jarang, left=np.array(sehat) + np.array(sedang), color="#D9C48A",
            label="Jarang (< 40%)")
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=7.2)
    ax.set_xlabel("Proporsi luas (%)", fontsize=8)
    ax.set_xlim(0, 100)
    ax.legend(frameon=False, fontsize=7.4, ncol=3, loc="lower center",
              bbox_to_anchor=(0.5, -0.32))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#E3EAE6", linewidth=0.7)
    ax.set_axisbelow(True)
    save(fig, "fig_3_7_kelas.png")


# ---------------------------------------------------------------- figure 3.8
def fig_iou():
    kec = ["Kuala\nJambi", "Mendahara", "Muara Sabak\nTimur", "Nipah\nPanjang"]
    v2 = [0.323, 0.297, 0.324, 0.361]
    gmw = [0.211, 0.167, 0.072, 0.265]
    mvi = [0.271, 0.273, 0.366, 0.278]
    x = np.arange(len(kec))
    fig, ax = plt.subplots(figsize=(8.2, 3.4))
    ax.bar(x - 0.26, v2, 0.24, color=GREEN, label="U-Net v2b")
    ax.bar(x, gmw, 0.24, color="#C9D8D1", label="GMW 2020")
    ax.bar(x + 0.26, mvi, 0.24, color="#D9C48A", label="MVI")
    for i, v in enumerate(v2):
        ax.text(i - 0.26, v + 0.012, f"{v:.3f}", ha="center", fontsize=6.6, color=DARK)
    ax.axhline(0.325, color=GREY, linestyle="--", linewidth=0.9)
    ax.text(3.42, 0.335, "pooled 0,325", fontsize=6.4, color=GREY, ha="right")
    ax.set_xticks(x)
    ax.set_xticklabels(kec, fontsize=7.4)
    ax.set_ylabel("IoU", fontsize=8)
    ax.set_ylim(0, 0.45)
    ax.legend(frameon=False, fontsize=7.4, ncol=3, loc="upper center")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#E3EAE6", linewidth=0.7)
    ax.set_axisbelow(True)
    save(fig, "fig_3_8_iou.png")


fig_flow()
fig_gantt()
fig_training()
fig_arch()
fig_province()
fig_health_class()
fig_iou()
