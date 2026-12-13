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
        ("Muat model best.pt (YOLOv13-S, 5 kelas)", "kotak"),
        ("Ambil frame dari kamera, video, atau foto", "kotak"),
        ("Deteksi koin (keyakinan >= 0,25)\ndengan NMS lintas kelas", "kotak"),
        ("Status tiap kotak: hitung (>= 0,50),\nragu (0,25 s.d. < 0,50), balik (sisi_garuda)", "kotak"),
        ("Jumlahkan nilai koin berstatus hitung", "kotak"),
        ("Haluskan total dengan median 5 frame terakhir", "kotak"),
        ("Tampilkan kotak, label, total, dan FPS", "kotak"),
        ("Tombol Q ditekan atau jendela ditutup?\nYa: selesai. Tidak: ambil frame berikutnya", "kotak"),
        ("Selesai", "ujung"),
    ], "alur_aplikasi.png", lebar=6.0, tinggi_kotak=0.6)
    print("Diagram tersimpan di", G)


if __name__ == "__main__":
    main()
