"""Uji cepat penanda skala (tanpa model, tanpa GPU). Jalankan dari folder app/:  python uji_skala.py
Perlu: pip install opencv-python numpy   (OpenCV 4.7 atau lebih baru)
Membuat gambar tiruan berisi penanda 40 mm dan tiga koin 23/25/27 mm pada beberapa jarak kamera, lalu memeriksa
bahwa aplikasi membaca skala dan menentukan Rp100/Rp200/Rp500 dengan benar."""
import sys

import cv2
import numpy as np

import skala

BENAR = ["rp100", "rp200", "rp500"]


def adegan(ppm, rot=0, marka=True):
    img = np.full((1000, 1900, 3), 215, np.uint8)
    if marka:
        s = int(round(40 * ppm))
        m = cv2.copyMakeBorder(skala.buat_marka(s), s // 4, s // 4, s // 4, s // 4, cv2.BORDER_CONSTANT, value=255)
        if rot:
            m = cv2.warpAffine(m, cv2.getRotationMatrix2D((m.shape[1] / 2, m.shape[0] / 2), rot, 1),
                               (m.shape[1], m.shape[0]), borderValue=255)
        img[40:40 + m.shape[0], 40:40 + m.shape[1]] = cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)
    kotak = []
    for d, cx, cy in [(23, 1000, 300), (25, 1350, 600), (27, 1650, 300)]:
        r = int(round(d * ppm / 2))
        cv2.circle(img, (cx, cy), r, (150, 150, 150), -1)
        kotak.append((cx - r, cy - r, cx + r, cy + r))
    return img, kotak


def main():
    gagal = 0
    for ppm in (2.5, 4, 7, 12):
        for rot in (0, 25):
            img, kotak = adegan(ppm, rot)
            det = [dict(nama="sisi_garuda", conf=0.9, box=b, status="ragu") for b in kotak]
            terukur, _ = skala.koreksi(det, img)
            hasil = [d["nama"] for d in det]
            ok = terukur is not None and abs(terukur - ppm) / ppm < 0.03 and hasil == BENAR
            gagal += not ok
            print(f"jarak {ppm:>4} px/mm, putar {rot:>2}: terukur {terukur and round(terukur, 2)} -> {hasil}  {'LOLOS' if ok else 'GAGAL'}")
    img, kotak = adegan(5, marka=False)
    det = [dict(nama="sisi_garuda", conf=0.9, box=b, status="ragu") for b in kotak]
    terukur, _ = skala.koreksi(det, img)
    ok = terukur is None and all(d["nama"] == "sisi_garuda" for d in det)
    gagal += not ok
    print(f"tanpa penanda: tidak ada koreksi (tetap sisi_garuda -> 'BALIK koin')  {'LOLOS' if ok else 'GAGAL'}")
    print("SEMUA LOLOS" if not gagal else f"{gagal} uji GAGAL")
    sys.exit(1 if gagal else 0)


if __name__ == "__main__":
    main()
