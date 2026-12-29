"""buat_diagram.py: membuat diagram alur untuk BAB III (gambar/alur_penelitian.png dan gambar/alur_aplikasi.png).

    python laporan/buat_diagram.py      (dari folder TA_KOIN/)
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

G = Path(__file__).resolve().parent / "gambar"


def alur(langkah, nama, lebar=5.0, tinggi_kotak=0.46, jarak=0.2):
    n = len(langkah)
    tinggi = n * (tinggi_kotak + jarak) + 0.2
    fig, ax = plt.subplots(figsize=(lebar, tinggi))
    ax.set_xlim(0, lebar)
    ax.set_ylim(0, tinggi)
    ax.axis("off")
    y = tinggi - 0.15
    for i, (teks, bentuk) in enumerate(langkah):
        y0 = y - tinggi_kotak
        if bentuk == "ujung":
            gaya = "round,pad=0.02,rounding_size=0.2"
        else:
            gaya = "square,pad=0.02"
        ax.add_patch(FancyBboxPatch((0.1, y0), lebar - 0.2, tinggi_kotak, boxstyle=gaya,
                                    fc="white", ec="black", lw=1.2))
        ax.text(lebar / 2, y0 + tinggi_kotak / 2, teks, ha="center", va="center", fontsize=10.5,
                family="DejaVu Serif")
        if i < n - 1:
            ax.annotate("", xy=(lebar / 2, y0 - jarak + 0.02), xytext=(lebar / 2, y0),
                        arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2))
        y = y0 - jarak
    fig.savefig(G / nama, dpi=200, bbox_inches="tight")
    plt.close(fig)


def segitiga(nama):
    """Kesamaan segitiga antara koin dan bayangannya pada kamera (BAB II)."""
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    gaya = dict(color="black", lw=1.2)
    ax.plot([0, 0], [-1, 1], color="black", lw=4)                # koin
    ax.plot([8, 8], [-0.375, 0.375], color="black", lw=4)        # bayangan pada sensor
    ax.plot([0, 8], [1, -1 / 3], **gaya)
    ax.plot([0, 8], [-1, 1 / 3], **gaya)
    ax.plot([0, 8], [0, 0], color="gray", lw=0.9, ls="--")
    ax.plot([6], [0], "o", color="black", ms=5)
    tulis = dict(family="DejaVu Serif", fontsize=10, va="center")
    ax.text(-0.2, 0, "Koin\n(diameter W)", ha="right", **tulis)
    ax.text(8.2, 0, "Gambar koin\n(lebar P piksel)", ha="left", **tulis)
    ax.text(6, 0.42, "Lensa", ha="center", **tulis)
    for x0, x1, t in ((0, 6, "Jarak D"), (6, 8, "Fokus F")):
        ax.annotate("", xy=(x0, -1.3), xytext=(x1, -1.3), arrowprops=dict(arrowstyle="<->", color="black", lw=1.1))
        ax.text((x0 + x1) / 2, -1.6, t, ha="center", **tulis)
    ax.set_xlim(-2.4, 11.2)
    ax.set_ylim(-1.85, 1.15)
    ax.axis("off")
    fig.savefig(G / nama, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    G.mkdir(exist_ok=True)
    alur([
        ("Mulai", "ujung"),
        ("Studi literatur dan analisis kebutuhan", "kotak"),
        ("Inventaris 19 koin dan penetapan split per koin fisik", "kotak"),
        ("Perekaman video (2 video per koin)", "kotak"),
        ("Ekstraksi 8 frame per video (302 citra)", "kotak"),
        ("Anotasi di Roboflow (Auto Label SAM 3, lalu diperiksa)", "kotak"),
        ("Preprocessing: kotak menjadi poligon elips 32 titik", "kotak"),
        ("Training YOLOv13-S: E1, E2, E3, E4 (Google Colab)", "kotak"),
        ("Evaluasi pada data validasi dan data uji", "kotak"),
        ("Pengembangan aplikasi penghitung (Python, OpenCV)", "kotak"),
        ("Pengujian gambar, video, dan kamera real-time", "kotak"),
        ("Analisis hasil dan penarikan kesimpulan", "kotak"),
        ("Selesai", "ujung"),
    ], "alur_penelitian.png")
    alur([
        ("Mulai", "ujung"),
        ("Ambil gambar dari kamera, video, atau foto", "kotak"),
        ("Deteksi koin dengan YOLOv13-S (5 kelas, 960 piksel)", "kotak"),
        ("Ukur diameter setiap koin dalam piksel", "kotak"),
        ("Tentukan jarak: dari jarak yang dikunci,\natau dari koin Rp100/Rp200/Rp500 sisi angka", "kotak"),
        ("Hitung diameter asli setiap koin (mm)", "kotak"),
        ("Sisi Garuda: nominal dari diameter terdekat.\nSisi angka: nominal diperiksa dengan diameter", "kotak"),
        ("Cocok (selisih paling besar 4%): dihitung.\nTidak cocok atau jarak belum ada: ditandai ragu", "kotak"),
        ("Jumlahkan koin yang dihitung", "kotak"),
        ("Tampilkan jarak, nominal, diameter, dan total", "kotak"),
        ("Selesai", "ujung"),
    ], "alur_aplikasi.png", lebar=6.0, tinggi_kotak=0.6)
    segitiga("kesamaan_segitiga.png")
    print("Diagram tersimpan di", G)


if __name__ == "__main__":
    main()
