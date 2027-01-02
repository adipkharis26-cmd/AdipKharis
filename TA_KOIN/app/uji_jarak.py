"""Uji modul jarak: rumus, aturan, dan foto asli. Jalankan dari folder TA_KOIN/app:

  ..\\..\\venv\\Scripts\\python.exe uji_jarak.py            (rumus, aturan, foto)
  ..\\..\\venv\\Scripts\\python.exe uji_jarak.py --lengkap  (ditambah foto diputar, gelap, buram, dan jarak simulasi)

Rincian tiap foto ditulis ke hasil/uji_jarak.csv.
"""
import argparse
import csv
import sys
from pathlib import Path

import cv2
import numpy as np

import jarak as jk
from detektor import Detektor

ROOT = Path(__file__).resolve().parents[2]
NILAI = {"rp100": 100, "rp200": 200, "rp500": 500, "rp1000": 1000}
F = jk.FOKUS_BAWAAN
gagal = 0


def cek(nama, benar):
    global gagal
    gagal += not benar
    print(("  LULUS  " if benar else "  GAGAL  ") + nama)


def koin(nama, mm, z, conf=0.9):
    """Deteksi tiruan: koin berdiameter mm pada jarak z (mm)."""
    return dict(nama=nama, conf=conf, piksel=mm * F / z, alasan="", box=(0, 0, 1, 1))


def aturan(deteksi, kunci=None):
    asli, jk.ukur_semua = jk.ukur_semua, lambda frame, d, c: d         # lewati pengukuran gambar
    try:
        return jk.baca(None, deteksi, F, kunci)
    finally:
        jk.ukur_semua = asli


def uji_rumus():
    print("A. Rumus dan pengukuran diameter")
    f = jk.cari_fokus(150, 27.0, 0.1161)
    cek("fokus -> jarak kembali 150 mm", abs(jk.cari_jarak(f, 27.0, 0.1161) - 150) < 1e-9)
    cek("fokus + jarak -> diameter kembali 27,0 mm", abs(jk.cari_diameter(f, 150, 0.1161) - 27.0) < 1e-9)
    cek("jarak 2 kali lipat -> piksel setengahnya", abs(jk.cari_jarak(f, 27.0, 0.1161 / 2) - 300) < 1e-9)
    terburuk = 0
    for z in (100, 150, 200, 250, 300):                                # koin gambar komputer, ukuran sudah pasti
        r = 27.0 * F / z * 1280 / 2
        im = np.full((720 * 4, 1280 * 4, 3), 225, np.uint8)
        cv2.circle(im, (2560, 1440), round(r * 4), (120, 120, 120), -1, cv2.LINE_AA)
        im = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA)
        b = (int(640 - r), int(360 - r), int(640 + r), int(360 + r))
        d = jk.ukur_semua(im, [dict(nama="rp500", conf=0.9, box=b)], 0.5)[0]
        terburuk = max(terburuk, abs(jk.cari_jarak(F, 27.0, d["piksel"]) / z - 1))
    cek(f"jarak dari gambar buatan 10 sampai 30 cm, galat terbesar {100 * terburuk:.2f}%", terburuk < 0.01)


def uji_aturan():
    print("B. Aturan keputusan")
    for n in jk.GARUDA:
        d, _ = aturan([koin("sisi_garuda", jk.DIAMETER_MM[n], 180)], 180)
        cek(f"jarak terkunci: Garuda {n} dikenali dari ukuran", d[0]["nama"] == n and d[0]["status"] == "hitung")
    d, i = aturan([koin("rp500", 27.0, 170), koin("sisi_garuda", 25, 170)])
    cek("ada koin sisi angka: jarak dan Garuda langsung didapat", d[1]["nama"] == "rp200" and abs(i["jarak_mm"] - 170) < 0.1)
    d, i = aturan([koin("sisi_garuda", 25, 170)])
    cek("hanya Garuda tanpa kunci: tidak dijumlahkan", d[0]["status"] == "ragu" and i["sumber"] == "kasar")
    d, _ = aturan([koin("rp1000", 24.15, 170), koin("sisi_garuda", 25, 170)])
    cek("Rp1000 saja tidak dipakai menentukan Garuda", d[1]["status"] == "ragu")
    d, _ = aturan([koin("rp1000", 27.0, 170)], 170)
    cek("Garuda Rp500 yang salah dibaca Rp1000 dikoreksi", d[0]["nama"] == "rp500" and d[0]["status"] == "hitung")
    d, i = aturan([koin("rp1000", 27.0, 170)])
    cek("Rp1000 kurang yakin sebelum dikunci: tidak dijumlahkan", d[0]["status"] == "ragu")
    d2, _ = aturan([koin("rp1000", 24.15, 170, 0.95)])
    cek("Rp1000 sangat yakin sebelum dikunci: dihitung dengan catatan", d2[0]["status"] == "hitung" and d2[0]["alasan"])
    d2, _ = aturan([koin("rp500", 24.15, 170)], 170)
    cek("Rp1000 yang salah dibaca Rp500 dikoreksi", d2[0]["nama"] == "rp1000")
    d2, _ = aturan([koin("rp500", 27.0, 170), dict(koin("rp500", 27.0, 170), piksel=None, alasan="tepi")], 170)
    cek("benda yang bukan lingkaran tidak dijumlahkan", [k["status"] for k in d2] == ["hitung", "ragu"])
    cek("Rp500 terbaca Rp1000 tetap bisa dipakai mengunci jarak", abs(i["jarak_500_mm"] - 170) < 0.1)
    d, i = aturan([dict(koin("rp500", 24, 170), kuning=True)], 170)
    cek("Rp500 kuning (24 mm) tetap Rp500", d[0]["nama"] == "rp500" and d[0]["status"] == "hitung" and not i["geser"])
    d, _ = aturan([koin("rp1000", 24.15, 170)], 170)
    cek("Rp1000 asli tetap Rp1000", d[0]["nama"] == "rp1000" and d[0]["status"] == "hitung")
    d, _ = aturan([koin("rp100", 25, 170)], 170)
    cek("Rp200 yang salah dibaca Rp100 ditandai, tidak dijumlahkan", d[0]["status"] == "ragu")
    _, i = aturan([koin("rp500", 27.0, 200)], 170)
    cek("kamera bergeser setelah dikunci: ada peringatan", i["geser"])
    _, i = aturan([koin("rp500", 27.0, 173)], 170)
    cek("geser 2% masih dianggap sama", not i["geser"])
    d, _ = aturan([koin("sisi_garuda", 40, 170)], 170)
    cek("benda 40 mm ditolak", d[0]["status"] == "ragu")
    d, i = aturan([])
    cek("tanpa koin: tidak ada jarak, tidak galat", d == [] and i["jarak_mm"] is None)


def daftar_foto():
    """(sesi, berkas, total benar). Foto acuan untuk mengunci jarak tidak ikut dinilai."""
    for r in csv.DictReader(open(ROOT / "UJI FOTO BARU" / "kunci.csv", encoding="utf-8-sig")):
        yield "BARU", ROOT / "UJI FOTO BARU" / r["nama_file"], int(r["total_benar"])
    khusus = dict(campur_100_200=300, campur_200_500=700, campur_100_200_500=800, patokan1000=1000)
    for f in sorted((ROOT / "UJI JARAK").glob("*.jpg")):
        n = f.stem
        if n == "penggaris_koin":                                      # 6 koin, di luar batas 3 koin
            continue
        yield "JARAK", f, khusus.get(n) or (800 if n.startswith("uji2") else int(n.replace("garuda", "").replace("kal2_", "")[:3]))


ACUAN = {"BARU": "05.jpg", "JARAK": "kal2_500_tengah.jpg"}


def siapkan(f):
    im = cv2.imread(str(f))
    s = 1280 / max(im.shape[:2])
    return cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)


def jauhkan(im, z):
    """Simulasi kamera z kali lebih jauh: gambar diperkecil di atas latar polos. Bukan pengganti foto asli."""
    H, W = im.shape[:2]
    k = cv2.resize(im, None, fx=1 / z, fy=1 / z, interpolation=cv2.INTER_AREA)
    out = np.empty_like(im)
    out[:] = np.median(im[H // 3:H // 2], axis=(0, 1))
    y, x = (H - k.shape[0]) // 2, (W - k.shape[1]) // 2
    out[y:y + k.shape[0], x:x + k.shape[1]] = k
    return out


def uji_foto(det, foto, kunci, nama, ubah=lambda im: im, z=1.0, catat=None):
    for mode in ("terkunci", "otomatis"):
        benar = salah = ragu = 0
        for sesi, f, total in foto:
            if f.name == ACUAN[sesi]:
                continue
            im = ubah(siapkan(f))
            d, i = jk.baca(im, det(im), F, kunci[sesi] * z if mode == "terkunci" else None)
            t = sum(NILAI[k["nama"]] for k in d if k["status"] == "hitung")
            r = sum(k["status"] == "ragu" for k in d)
            hasil = "ragu" if r else "benar" if t == total else "salah"
            benar += hasil == "benar"; salah += hasil == "salah"; ragu += hasil == "ragu"
            if catat is not None:
                catat.append(dict(foto=f"{sesi}/{f.name}", mode=mode, total_benar=total, total_aplikasi=t, hasil=hasil,
                                  jarak_cm=round((i["jarak_mm"] or 0) / 10, 1), sumber=i["sumber"],
                                  rincian="; ".join(f"{k['nama']} {k['mm'] or '-'}mm {k['conf']:.2f} {k['alasan']}".strip() for k in d)))
        n = benar + salah + ragu
        print(f"  {nama:26s} {mode:9s} benar {benar:2d}/{n}  ditandai ragu {ragu:2d}  salah tanpa tanda {salah:2d}", flush=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lengkap", action="store_true"); ap.add_argument("--imgsz", type=int, default=960)
    a = ap.parse_args()
    uji_rumus()
    uji_aturan()
    print("C. Foto asli")
    det = Detektor(str(ROOT / "model_7020" / "E4.pt"), a.imgsz)
    foto = list(daftar_foto())
    kunci = {}
    for sesi, f, _ in foto:                                            # kunci jarak dari satu Rp500 di tiap sesi foto
        if f.name == ACUAN[sesi]:
            im = siapkan(f)
            d = jk.ukur_semua(im, det(im), 0.5)[0]
            kunci[sesi] = jk.cari_jarak(F, 27.0, d["piksel"])
    catat = []
    uji_foto(det, foto, kunci, "asli", catat=catat)
    im = siapkan(ROOT / "UJI DATA SET" / "3.jpeg")
    d, _ = jk.baca(im, det(im))
    cek("foto Rp500 kuning terbaca Rp500", [k["nama"] for k in d if k["status"] == "hitung"] == ["rp500"])
    if a.lengkap:
        rng = np.random.default_rng(0)
        for nama, ubah in (("diputar 90 derajat", lambda im: cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE)),
                           ("diputar 180 derajat", lambda im: cv2.rotate(im, cv2.ROTATE_180)),
                           ("gelap (terang x 0,5)", lambda im: (im * 0.5).astype(np.uint8)),
                           ("terang (x 1,3)", lambda im: np.clip(im * 1.3, 0, 255).astype(np.uint8)),
                           ("buram (sigma 2)", lambda im: cv2.GaussianBlur(im, (0, 0), 2)),
                           ("berderau (sigma 12)", lambda im: np.clip(im + rng.normal(0, 12, im.shape), 0, 255).astype(np.uint8))):
            uji_foto(det, foto, kunci, nama, ubah)
        for z in (1.15, 1.3, 1.6, 2.0):
            uji_foto(det, foto, kunci, f"simulasi jarak x {z}", lambda im, z=z: jauhkan(im, z), z)
    keluar = Path(__file__).resolve().parent / "hasil" / "uji_jarak.csv"
    keluar.parent.mkdir(exist_ok=True)
    with open(keluar, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(catat[0])); w.writeheader(); w.writerows(catat)
    print("Rincian:", keluar)
    print("Rumus dan aturan:", "SEMUA LULUS" if not gagal else f"{gagal} GAGAL")
    sys.exit(bool(gagal))


if __name__ == "__main__":
    main()
