"""Skala per foto dari penanda ArUco, untuk membedakan sisi Garuda Rp100/Rp200/Rp500 pada jarak kamera BERAPA PUN.

Cara kerja
1. Cetak `marka_skala.png` (A4, cetak 100% tanpa "fit to page"). Kotak hitam di dalamnya tepat 40 mm. Taruh di dekat koin.
2. Aplikasi mencari penanda itu di setiap frame, menghitung piksel per mm, lalu diameter tiap koin dalam mm.
3. Untuk koin yang diprediksi rp100/rp200/rp500 (sisi Garuda ketiganya hampir kembar), peluang model digabung dengan
   peluang dari ukuran (Bayes). Model yang sangat yakin (misal sisi angka) tetap menang; model yang ragu dibantu ukuran.
Tanpa penanda di foto: tidak ada koreksi, hasil sama seperti model saja.
"""
import math

import cv2
import numpy as np

KAMUS = cv2.aruco.DICT_4X4_50
ID_MARKA = 0
MARKA_MM = 40.0                                  # sisi kotak hitam penanda, dalam mm (harus sama dengan hasil cetak)
# Diameter asli koin (mm). Catatan proyek: Rp500 27, Rp200 25; Rp100 sekitar 20 (belum pasti) tetapi data foto menunjukkan
# sekitar 23. UKUR SENDIRI dengan jangka sorong lalu ganti nilai ini (atau pakai --diameter).
DIAMETER_MM = {"rp100": 23.0, "rp200": 25.0, "rp500": 27.0}
SIGMA_REL = 0.035                                # galat ukur diameter relatif (sekitar 3,5%)

_detektor = None


def _det():
    global _detektor
    if _detektor is None:
        _detektor = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(KAMUS), cv2.aruco.DetectorParameters())
    return _detektor


def buat_marka(px: int = 400):
    return cv2.aruco.generateImageMarker(cv2.aruco.getPredefinedDictionary(KAMUS), ID_MARKA, px)


def piksel_per_mm(frame, marka_mm: float = MARKA_MM):
    """Kembalikan (piksel per mm, sudut penanda) atau (None, None) bila penanda tidak terlihat."""
    abu = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if frame.ndim == 3 else frame
    sudut, ids, _ = _det().detectMarkers(abu)
    if ids is None:
        return None, None
    for c, i in zip(sudut, ids.ravel()):
        if int(i) == ID_MARKA:
            p = c.reshape(4, 2)
            sisi = np.mean([np.linalg.norm(p[k] - p[(k + 1) % 4]) for k in range(4)])
            return float(sisi / marka_mm), p
    return None, None


def diameter_mm(box, ppm: float):
    x1, y1, x2, y2 = box
    return max(x2 - x1, y2 - y1) / ppm


def gabung(nama: str, conf: float, d_mm: float, ref: dict = None):
    """Gabung peluang model dan peluang ukuran untuk tiga kelas yang mirip. Kembalikan (nama baru, peluang baru)."""
    ref = ref or DIAMETER_MM
    if nama == "sisi_garuda":                    # model 5 kelas: sisi Garuda tidak tahu nominalnya, ukuran yang memutuskan
        lik = {k: math.exp(-0.5 * ((d_mm - d) / (SIGMA_REL * d)) ** 2) for k, d in ref.items()}
        z = sum(lik.values())
        if z <= 1e-9:                            # ukuran jauh di luar ketiganya (mungkin koin lain): tetap sisi_garuda
            return nama, conf
        baru = max(lik, key=lik.get)
        return baru, conf * lik[baru] / z
    if nama not in ref:
        return nama, conf
    sisa = (1.0 - conf) / (len(ref) - 1)
    post = {}
    for k, d in ref.items():
        p_model = conf if k == nama else sisa
        sigma = SIGMA_REL * d
        post[k] = p_model * math.exp(-0.5 * ((d_mm - d) / sigma) ** 2)
    z = sum(post.values())
    if z <= 0:                                   # ukuran jauh di luar ketiganya: jangan ubah
        return nama, conf
    baru = max(post, key=post.get)
    return baru, post[baru] / z


def koreksi(deteksi, frame, ref: dict = None, marka_mm: float = MARKA_MM):
    """Ubah nama kelas pada daftar deteksi (dict dengan nama, conf, box). Kembalikan (px/mm atau None, jumlah yang diubah)."""
    ppm, _ = piksel_per_mm(frame, marka_mm)
    if ppm is None:
        return None, 0
    ubah = 0
    h, w = frame.shape[:2]
    for d in deteksi:
        x1, y1, x2, y2 = d["box"]
        if x1 <= 2 or y1 <= 2 or x2 >= w - 2 or y2 >= h - 2:
            continue                               # koin terpotong tepi bingkai: ukurannya tidak dapat dipercaya
        baru, p = gabung(d["nama"], d["conf"], diameter_mm(d["box"], ppm), ref)
        d["d_mm"] = round(diameter_mm(d["box"], ppm), 1)
        if baru != d["nama"]:
            d["nama_model"] = d["nama"]
            d["nama"], d["conf"] = baru, p
            ubah += 1
    return ppm, ubah
