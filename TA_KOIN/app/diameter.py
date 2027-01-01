"""Nominal sisi Garuda Rp100/Rp200/Rp500 dari diameter koin, dengan kamera pada jarak TETAP (15 cm).

Cara kerja
1. Kalibrasi: satu koin Rp500 difoto di lima posisi (tengah, atas, bawah, kiri, kanan).
   Dari lima ukuran itu dihitung patokan Rp500 di tengah bingkai dan koreksi posisi (kamera tidak pernah tepat rata).
2. Saat membaca: YOLOv13 mencari kotak koin, modul ini mengukur diameter lingkarannya, mengoreksi posisinya,
   lalu memilih nominal yang patokannya paling dekat.
Kalibrasi hanya berlaku untuk kamera, jarak, dan orientasi yang sama. Bila kamera bergeser, ulangi.
"""
import json
import math
from pathlib import Path

import cv2
import numpy as np

FILE_KALIBRASI = Path(__file__).resolve().parent / "kalibrasi.json"
# Ukuran relatif terhadap Rp500, dari foto uji di folder "UJI JARAK" (piksel 253,7 : 276,3 : 298,7).
RASIO = {"rp100": 253.7 / 298.7, "rp200": 276.3 / 298.7, "rp500": 1.0}
# Rp1000 (dari foto patokan1000 dibanding Rp500 pada sesi yang sama). Hanya untuk mengecek label "rp1000" dari model.
RASIO_1000 = 259.9 / 297.4
BATAS_SELISIH = 0.04        # selisih ukuran terbesar yang masih diterima; jarak Rp100 ke Rp200 sekitar 9%
BATAS_SISA = 0.02           # sisa terbesar pada kalibrasi
URUTAN = ("tengah", "atas", "bawah", "kiri", "kanan")


def _lingkaran(q):
    a = np.c_[2 * q, np.ones(len(q))]
    s = np.linalg.lstsq(a, (q ** 2).sum(1), rcond=None)[0]
    return s[:2], math.sqrt(max(0.0, s[2] + (s[:2] ** 2).sum()))


def ukur(frame, box, ulangan=1500):
    """Kembalikan (diameter piksel, cx, cy) koin di dalam kotak deteksi, atau None bila tepinya tidak jelas."""
    x1, y1, x2, y2 = box
    r0 = max(x2 - x1, y2 - y1) / 2.0
    if r0 < 15:
        return None
    H, W = frame.shape[:2]
    m = int(r0 * 0.35)
    ox, oy = max(0, x1 - m), max(0, y1 - m)
    roi = frame[oy:min(H, y2 + m), ox:min(W, x2 + m)]
    g = cv2.GaussianBlur(cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), max(0.8, r0 / 100))
    cx, cy = (x1 + x2) / 2.0 - ox, (y1 + y2) / 2.0 - oy
    rr = np.arange(r0 * 0.8, r0 * 1.25, 0.5)
    t = np.linspace(0, 2 * np.pi, 720, endpoint=False)[:, None]
    xs = (cx + rr * np.cos(t)).astype(np.float32)
    ys = (cy + rr * np.sin(t)).astype(np.float32)
    d = np.abs(np.gradient(cv2.remap(g, xs, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), axis=1))
    titik = []
    for i in range(len(t)):                       # tepi TERLUAR pada tiap arah
        v = d[i]
        idx = np.nonzero((v[1:-1] >= v[:-2]) & (v[1:-1] > v[2:]) & (v[1:-1] > 3))[0]
        if len(idx):
            k = idx[-1] + 1
            titik.append((xs[i, k], ys[i, k]))
    if len(titik) < 200:
        return None
    p = np.array(titik, dtype=np.float64)
    tol = max(1.5, 0.02 * r0)
    rng, terbaik = np.random.default_rng(0), None
    for _ in range(ulangan):                         # RANSAC: buang titik dari bayangan atau motif koin
        c, r = _lingkaran(p[rng.choice(len(p), 3, replace=False)])
        if not 0.85 * r0 < r < 1.2 * r0:
            continue
        pas = np.abs(np.linalg.norm(p - c, axis=1) - r) < tol
        if terbaik is None or pas.sum() > terbaik.sum():
            terbaik = pas
    if terbaik is None or terbaik.sum() < 0.35 * len(t):
        return None
    for _ in range(4):
        c, r = _lingkaran(p[terbaik])
        terbaik = np.abs(np.linalg.norm(p - c, axis=1) - r) < tol
    return 2 * r, float(c[0] + ox), float(c[1] + oy)


def sampel(frame, box):
    """Ukuran satu koin kalibrasi dalam satuan relatif (tidak bergantung resolusi)."""
    u = ukur(frame, box)
    if u is None:
        return None
    H, W = frame.shape[:2]
    d, cx, cy = u
    return dict(d=d / max(W, H), x=cx / W, y=cy / H, aspek=W / H)


def hitung(sampel_list):
    """Dari lima sampel Rp500 buat kalibrasi. ValueError bila foto tidak konsisten."""
    if len(sampel_list) < len(URUTAN):
        raise ValueError(f"kalibrasi butuh {len(URUTAN)} foto")
    x = np.array([s["x"] for s in sampel_list])
    y = np.array([s["y"] for s in sampel_list])
    if np.ptp(x) < 0.2 or np.ptp(y) < 0.2:
        raise ValueError("posisi koin kurang menyebar: taruh di tengah, atas, bawah, kiri, lalu kanan")
    if max(abs(s["aspek"] / sampel_list[0]["aspek"] - 1) for s in sampel_list) > 0.01:
        raise ValueError("orientasi foto berbeda-beda")
    a = np.c_[np.ones(len(x)), x - 0.5, y - 0.5]
    ld = np.log([s["d"] for s in sampel_list])
    p = np.linalg.lstsq(a, ld, rcond=None)[0]
    sisa = float(np.abs(np.expm1(ld - a @ p)).max())
    if sisa > BATAS_SISA:
        raise ValueError(f"ukuran tidak konsisten ({100 * sisa:.1f}%): kamera mungkin bergeser, ulangi kalibrasi")
    return dict(d500=float(math.exp(p[0])), kx=float(p[1]), ky=float(p[2]), aspek=sampel_list[0]["aspek"],
                sisa_persen=round(100 * sisa, 2))


def simpan(kal, path=FILE_KALIBRASI):
    Path(path).write_text(json.dumps(kal, indent=2), encoding="utf-8")


def muat(path=FILE_KALIBRASI):
    try:
        kal = json.loads(Path(path).read_text(encoding="utf-8"))
        if all(math.isfinite(float(kal[k])) for k in ("d500", "kx", "ky", "aspek")) and kal["d500"] > 0 and kal["aspek"] > 0:
            return kal
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None                                   # tidak ada atau rusak: anggap belum dikalibrasi


def koreksi_posisi(kal, d_rel, x, y):
    return d_rel / math.exp(kal["kx"] * (x - 0.5) + kal["ky"] * (y - 0.5))


def cocokkan(kal, d_rel, x, y):
    """Kembalikan (nominal terdekat, selisih relatif) untuk diameter relatif di posisi (x, y)."""
    d = koreksi_posisi(kal, d_rel, x, y)
    selisih = {k: d / (kal["d500"] * r) - 1 for k, r in RASIO.items()}
    nama = min(selisih, key=lambda k: abs(math.log1p(selisih[k])))
    return nama, selisih[nama]


def dari_patokan(frame, deteksi, nama):
    """Kalibrasi sesaat dari koin patokan (sisi angka) yang ikut terfoto, sehingga jarak kamera bebas.

    `nama` = nominal patokan menurut pengguna ("rp100", "rp200", "rp500"). Kembalikan None bila tidak ada deteksi
    sisi angka dengan nominal itu yang bisa diukur. Tanpa koreksi posisi: kamera harus tegak lurus dari atas.
    """
    H, W = frame.shape[:2]
    calon = [d for d in deteksi if d["nama"] == nama and not d.get("garuda") and d["status"] == "hitung"]
    for d in sorted(calon, key=lambda d: -d["conf"]):
        x1, y1, x2, y2 = d["box"]
        if x1 <= 2 or y1 <= 2 or x2 >= W - 2 or y2 >= H - 2:
            continue
        u = ukur(frame, d["box"])
        if u:
            return dict(d500=u[0] / max(W, H) / RASIO[nama], kx=0.0, ky=0.0, aspek=W / H)
    return None


def terapkan(kal, frame, deteksi, conf_hitung):
    """Tentukan nominal tiap deteksi sisi Garuda (d['garuda']) dari diameternya.

    Label "rp1000" yang ukurannya jauh dari Rp1000 juga diperlakukan sebagai sisi Garuda (salah baca model).
    Rp100 (selisih ukuran dengan Rp1000 hanya sekitar 3%) tidak bisa dikoreksi dengan cara ini.
    """
    H, W = frame.shape[:2]
    cocok_aspek = abs((W / H) / kal["aspek"] - 1) <= 0.01
    for d in deteksi:
        if not (d.get("garuda") or d["nama"] == "rp1000"):
            continue
        x1, y1, x2, y2 = d["box"]
        terpotong = x1 <= 2 or y1 <= 2 or x2 >= W - 2 or y2 >= H - 2
        u = ukur(frame, d["box"]) if cocok_aspek and not terpotong else None
        if not d.get("garuda"):                   # label rp1000: ubah hanya bila ukurannya jelas tidak cocok
            if u is None:
                continue
            dp, cx, cy = u
            dk = koreksi_posisi(kal, dp / max(W, H), cx / W, cy / H)
            if abs(dk / (kal["d500"] * RASIO_1000) - 1) <= BATAS_SELISIH:
                continue
        if u is None:                             # tidak bisa diukur: jangan dijumlahkan
            d.update(nama="sisi_garuda", conf=d["conf_deteksi"], status="ragu")
            continue
        dp, cx, cy = u
        nama, selisih = cocokkan(kal, dp / max(W, H), cx / W, cy / H)
        d["selisih_persen"] = round(100 * selisih, 1)
        if abs(selisih) > BATAS_SELISIH:          # ukuran di luar ketiga patokan
            d.update(nama="sisi_garuda", conf=d["conf_deteksi"], status="ragu")
        else:
            d.update(nama=nama, conf=d["conf_deteksi"],
                     status="hitung" if d["conf_deteksi"] >= conf_hitung else "ragu")
