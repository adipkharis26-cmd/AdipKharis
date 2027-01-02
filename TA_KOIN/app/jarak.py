"""Jarak kamera ke koin dari SATU kamera, dan nominal sisi Garuda dari jarak itu.

REFERENSI (dibaca, lalu ditulis ulang dan dikembangkan di sini)
[1] Asadullah-Dal17, "Yolov4-Detector-and-Distance-Estimator", berkas DistanceEstimation.py
    https://github.com/Asadullah-Dal17/Yolov4-Detector-and-Distance-Estimator
    Yang diacu: fungsi focal_length_finder() dan distance_finder(), serta alur "deteksi YOLO -> lebar kotak -> jarak".
[2] A. Rosebrock, "Find distance from camera to object/marker using Python and OpenCV", PyImageSearch, 2015
    https://pyimagesearch.com/2015/01/19/find-distance-camera-objectmarker-using-python-opencv/
    Yang diacu: penjelasan kesamaan segitiga.

YANG DIUBAH dari [1]
1. Objek: orang dan HP (YOLOv4-tiny) menjadi uang logam Rupiah (YOLOv13), satuan inci menjadi milimeter.
2. Ukuran piksel: dari lebar kotak YOLO menjadi diameter lingkaran koin (diameter.ukur), karena kotak tidak selalu mepet.
3. Panjang fokus dinyatakan relatif terhadap sisi panjang gambar, jadi tetap berlaku bila resolusi berubah.
4. Rumus dibalik (cari_diameter): bila jarak sudah diketahui, diameter asli koin bisa dihitung. Diameter itu yang
   menentukan nominal sisi Garuda, karena gambar sisi Garuda Rp100, Rp200, dan Rp500 hampir sama.
5. Jarak bisa dikunci, dan ukuran dipakai untuk memeriksa hasil baca model.

Kesamaan segitiga:   piksel / fokus = diameter_asli / jarak
"""
import numpy as np

from diameter import ukur

# Diameter asli (mm): Rp100, Rp200, Rp500 (aluminium), Rp1000 (2010 dan 2016). Cek ulang dengan jangka sorong.
DIAMETER_MM = {"rp100": 23.0, "rp200": 25.0, "rp500": 27.0, "rp1000": 24.15}
GARUDA = ("rp100", "rp200", "rp500")   # nominal yang sisi Garudanya mirip
DIAMETER_KUNING = 24.0                 # Rp500 kuning lama: ukurannya hampir sama dengan Rp1000, jadi dibedakan dari warna
BATAS_KUNING = 1.7                     # pada foto uji: koin kuning 2,4 dan koin putih paling tinggi 1,3
YAKIN_1000 = 0.93                      # tanpa ukuran, Rp1000 hanya dihitung bila model sangat yakin (salah baca di uji: 0,54 sampai 0,92)
FOKUS_BAWAAN = 0.64                    # perkiraan kamera utama HP; diganti lewat kalibrasi
ULANGAN = 200                          # percobaan RANSAC; peluang gagal menemukan lingkaran di bawah 0,1% dan jauh lebih cepat
TOLERANSI = 0.04                       # Rp100 ke Rp200 dan Rp200 ke Rp500 berbeda sekitar 8%, jadi batasnya setengahnya


def cari_fokus(jarak_mm, diameter_mm, piksel):
    """Kalibrasi, acuan [1] focal_length_finder: F = (P x D) / W."""
    return piksel * jarak_mm / diameter_mm


def cari_jarak(fokus, diameter_mm, piksel):
    """Acuan [1] distance_finder: D = (W x F) / P."""
    return diameter_mm * fokus / piksel


def cari_diameter(fokus, jarak_mm, piksel):
    """Kebalikan rumus jarak: W = (P x D) / F."""
    return piksel * jarak_mm / fokus


def nominal_dari_diameter(mm):
    """Nominal sisi Garuda yang diameternya paling dekat, atau None bila tidak ada yang cocok."""
    nama = min(GARUDA, key=lambda k: abs(mm / DIAMETER_MM[k] - 1))
    return nama if cocok(mm, dict(nama=nama)) else None


def cocok(mm, d):
    return abs(mm / asli(d) - 1) <= TOLERANSI


def asli(d):
    """Diameter asli (mm) menurut nominal yang terbaca."""
    return DIAMETER_KUNING if d.get("kuning") else DIAMETER_MM[d["nama"]]


def koin_kuning(frame, u):
    """True bila koin jauh lebih kuning daripada alasnya. Dibandingkan dengan alas supaya warna lampu tidak berpengaruh."""
    d, cx, cy = u
    r, (H, W) = d / 2, frame.shape[:2]
    y0, y1, x0, x1 = max(0, int(cy - 1.5 * r)), min(H, int(cy + 1.5 * r) + 1), max(0, int(cx - 1.5 * r)), min(W, int(cx + 1.5 * r) + 1)
    y, x = np.ogrid[y0:y1, x0:x1]
    jauh, roi = (x - cx) ** 2 + (y - cy) ** 2, frame[y0:y1, x0:x1]
    koin = np.median(roi[jauh < (0.85 * r) ** 2], axis=0) + 1.0         # urutan warna B, G, R
    alas = np.median(roi[jauh > (1.2 * r) ** 2], axis=0) + 1.0
    merah_biru_alas = alas[2] / alas[0]
    if not 0.6 < merah_biru_alas < 1.7:                                # alas berwarna kuat: warna koin tidak bisa dinilai
        return False
    return (koin[2] / koin[0]) / merah_biru_alas > BATAS_KUNING


def ukur_semua(frame, deteksi, conf_hitung):
    """Isi d['piksel'] (diameter dibagi sisi panjang gambar). Benda lemah yang tepinya bukan lingkaran dibuang."""
    H, W = frame.shape[:2]
    hasil = []
    for d in deteksi:
        x1, y1, x2, y2 = d["box"]
        terpotong = x1 <= 2 or y1 <= 2 or x2 >= W - 2 or y2 >= H - 2
        u = None if terpotong else ukur(frame, d["box"], ULANGAN)
        if u is None and d["conf"] < conf_hitung:
            continue
        d["kuning"] = bool(u) and koin_kuning(frame, u)
        if d["kuning"]:                           # tidak ada di data latih, model membacanya Rp1000
            d["nama"] = "rp500"
        d["piksel"] = u[0] / max(W, H) if u else None
        d["alasan"] = "koin terpotong tepi gambar" if terpotong else "tepi koin tidak jelas" if u is None else ""
        hasil.append(d)
    return hasil


def jarak_dari_koin(deteksi, fokus, conf_hitung):
    """Jarak dari koin yang nominalnya terbaca di sisi angka. Kembalikan (jarak_mm, sumber).

    Sumber: "angka"  = dari Rp100/Rp200/Rp500 sisi angka, bisa dipakai menentukan sisi Garuda.
            "kasar"  = hanya untuk ditampilkan: dari Rp1000, atau dari sisi Garuda yang dianggap berdiameter 25 mm.
            None     = tidak ada koin yang bisa diukur.
    """
    terukur = [d for d in deteksi if d["piksel"]]
    calon = [d for d in terukur if d["nama"] in GARUDA and d["conf"] >= conf_hitung]
    if calon:
        # Bila ada beberapa, pilih yang membuat paling banyak koin lain ukurannya masuk akal.
        def nilai(c):
            z = cari_jarak(fokus, asli(c), c["piksel"])
            n = 0
            for d in terukur:
                mm = cari_diameter(fokus, z, d["piksel"])
                n += cocok(mm, d) if d["nama"] in DIAMETER_MM else nominal_dari_diameter(mm) is not None
            return n, c["conf"]
        c = max(calon, key=nilai)
        return cari_jarak(fokus, asli(c), c["piksel"]), "angka"
    if terukur:
        c = max(terukur, key=lambda d: d["conf"])
        return cari_jarak(fokus, DIAMETER_MM.get(c["nama"], 25.0), c["piksel"]), "kasar"
    return None, None


def jarak_bila_rp500(deteksi, fokus, conf_hitung):
    """Untuk langkah mengunci: pengguna diminta menaruh satu Rp500, jadi nominalnya sudah pasti walau model salah baca.

    Berlaku bila hanya ada satu koin dan model membacanya Rp500, Rp1000, atau sisi Garuda (salah baca yang biasa terjadi).
    """
    koin = [d for d in deteksi if d["piksel"] and d["conf"] >= conf_hitung]
    if len(koin) != 1 or koin[0]["nama"] not in ("rp500", "rp1000", "sisi_garuda"):
        return None
    return cari_jarak(fokus, DIAMETER_KUNING if koin[0].get("kuning") else DIAMETER_MM["rp500"], koin[0]["piksel"])


def baca(frame, deteksi, fokus=FOKUS_BAWAAN, kunci_mm=None, conf_hitung=0.5):
    """Tentukan jarak dan status tiap koin. Kembalikan (deteksi, info jarak)."""
    deteksi = ukur_semua(frame, deteksi, conf_hitung)
    terbaca, sumber = jarak_dari_koin(deteksi, fokus, conf_hitung)
    jarak_500 = jarak_bila_rp500(deteksi, fokus, conf_hitung)         # dihitung sebelum nama koin diubah di bawah
    jarak = kunci_mm or (terbaca if sumber == "angka" else None)      # jarak yang boleh dipakai untuk menentukan nominal
    for d in deteksi:
        garuda = d["nama"] == "sisi_garuda"
        d["mm"] = round(cari_diameter(fokus, jarak, d["piksel"]), 1) if jarak and d["piksel"] else None
        d["status"] = "hitung" if d["conf"] >= conf_hitung else "ragu"
        if d["status"] == "ragu":
            d["alasan"] = d["alasan"] or "keyakinan model rendah"
        if d["mm"] is None:
            if garuda:
                d["status"] = "ragu"
                d["alasan"] = d["alasan"] or "sisi Garuda: jarak belum pasti"
            elif d["piksel"] is None:             # bukan lingkaran yang jelas, misalnya gambar di kardus
                d["status"] = "ragu"
            elif d["nama"] == "rp1000" and d["status"] == "hitung":       # Rp500 kadang terbaca Rp1000
                if d["conf"] < YAKIN_1000:
                    d.update(status="ragu", alasan="bisa jadi Rp500: jarak belum pasti")
                else:
                    d["alasan"] = "ukuran belum dicek"
            continue
        # Model kadang membaca Garuda Rp500 sebagai Rp1000: bila ukurannya bukan Rp1000, perlakukan sebagai sisi Garuda.
        if garuda or (d["nama"] == "rp1000" and not cocok(d["mm"], d)):
            nama = nominal_dari_diameter(d["mm"])
            d["garuda"] = True
            if nama:
                d["nama"] = nama
            else:
                d.update(nama="sisi_garuda", status="ragu", alasan=f"diameter {d['mm']} mm tidak cocok")
        elif d["nama"] == "rp500" and not d.get("kuning") and abs(d["mm"] / DIAMETER_MM["rp1000"] - 1) <= TOLERANSI / 2:
            d["nama"] = "rp1000"                  # kebalikannya: Rp1000 terbaca Rp500, padahal ukurannya tepat Rp1000
        elif not cocok(d["mm"], d):
            d.update(status="ragu", alasan=f"terbaca {d['nama'].replace('rp', 'Rp')} tetapi diameternya {d['mm']} mm")
    if not kunci_mm and len(deteksi) == 1 and deteksi[0]["nama"] == "rp500" and deteksi[0]["status"] == "hitung":
        deteksi[0]["alasan"] = "ukuran belum dicek"       # jaraknya dihitung dari koin ini sendiri, jadi belum terbukti
    geser = bool(kunci_mm and sumber == "angka" and abs(terbaca / kunci_mm - 1) > TOLERANSI)
    return deteksi, dict(jarak_mm=kunci_mm or terbaca, sumber="kunci" if kunci_mm else sumber,
                         terbaca_mm=terbaca, geser=geser, jarak_500_mm=jarak_500)


def jarak_ideal(fokus):
    """Rentang jarak (mm) yang hasil bacanya baik. Pada uji, 14 sampai 21 cm untuk fokus 0,64; sebanding dengan fokus."""
    return 140 * fokus / FOKUS_BAWAAN, 210 * fokus / FOKUS_BAWAAN
