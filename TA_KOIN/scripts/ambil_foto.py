"""Memotret dataset dari kamera yang sama dengan aplikasi live, dengan nama file otomatis.

Pemakaian (contoh):
    python scripts/ambil_foto.py --id R500-03            # koin tunggal
    python scripts/ambil_foto.py --id MIX-TRAIN-001      # foto campuran
    python scripts/ambil_foto.py --id NEG-TRAIN-001      # foto negatif
    python scripts/ambil_foto.py --id R500-03 --kamera 1 # kamera lain (DroidCam biasanya 1 atau 2)
    python scripts/ambil_foto.py --id R500-03 --kamera http://192.168.1.5:4747/video

Tombol:
    a  simpan foto sisi NOMINAL -> R500-03_A_01.jpg
    g  simpan foto sisi non-nominal (Garuda/lain) -> R500-03_G_01.jpg
    x  simpan foto campuran/negatif -> MIX-TRAIN-001_X_01.jpg
    q  keluar

Foto disimpan apa adanya (tanpa filter), di folder dataset/mentah/<id>/.
"""
import argparse
import re
import sys
from pathlib import Path

import cv2

TARGET_PER_SISI = 3
POLA_ID = re.compile(r"^(R(100|200|500|1000)-\d{2}|(MIX|NEG)-(TRAIN|VAL|TEST)-\d{3})$")


def nomor_berikut(folder, id_, sisi):
    ada = list(folder.glob(f"{id_}_{sisi}_*.jpg"))
    return len(ada) + 1, len(ada)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True, help="R500-03, MIX-TRAIN-001, atau NEG-TEST-002")
    ap.add_argument("--kamera", default="0", help="indeks kamera atau URL stream")
    ap.add_argument("--keluar", default="dataset/mentah")
    ap.add_argument("--lebar", type=int, default=1280)
    ap.add_argument("--tinggi", type=int, default=720)
    a = ap.parse_args()

    if not POLA_ID.match(a.id):
        sys.exit(f"ID '{a.id}' tidak sesuai format. Contoh: R500-03, MIX-TRAIN-001, NEG-VAL-002")
    koin_tunggal = a.id.startswith("R")

    sumber = int(a.kamera) if a.kamera.isdigit() else a.kamera
    cap = cv2.VideoCapture(sumber)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, a.lebar)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, a.tinggi)
    if not cap.isOpened():
        sys.exit(f"Kamera {a.kamera} tidak bisa dibuka.")

    folder = Path(a.keluar) / a.id
    folder.mkdir(parents=True, exist_ok=True)
    tombol_sisi = {ord("a"): "A", ord("g"): "G"} if koin_tunggal else {ord("x"): "X"}

    while True:
        ok, frame = cap.read()
        if not ok:
            print("Gagal membaca frame dari kamera.")
            break
        tampil = frame.copy()
        info = [f"ID: {a.id}   resolusi {frame.shape[1]}x{frame.shape[0]}"]
        for sisi in tombol_sisi.values():
            _, jml = nomor_berikut(folder, a.id, sisi)
            target = f"/{TARGET_PER_SISI}" if koin_tunggal else ""
            info.append(f"sisi {sisi}: {jml}{target}")
        info.append("a=nominal g=non-nominal q=keluar" if koin_tunggal else "x=simpan q=keluar")
        for i, teks in enumerate(info):
            cv2.putText(tampil, teks, (10, 30 + 30 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        cv2.imshow("Ambil foto dataset koin", tampil)

        k = cv2.waitKey(1) & 0xFF
        if k == ord("q"):
            break
        if k in tombol_sisi:
            sisi = tombol_sisi[k]
            no, _ = nomor_berikut(folder, a.id, sisi)
            nama = folder / f"{a.id}_{sisi}_{no:02d}.jpg"
            cv2.imwrite(str(nama), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])  # frame asli, tanpa teks
            print("tersimpan:", nama)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
