"""Mengubah video rekaman koin menjadi foto dataset (1 foto setiap N detik).

Nama video menentukan nama foto dan lokasinya:

    R500-03_A.mp4         koin R500-03, sisi nominal -> dataset/mentah/R500-03/R500-03_A_01.jpg ...
    R500-03_G.mp4         koin R500-03, sisi non-nominal (Garuda/lain) -> dataset/mentah/R500-03/R500-03_G_01.jpg ...
    MIX-TRAIN-001.mp4     campuran (koin kelompok train) -> dataset/mentah/MIX-TRAIN-001/MIX-TRAIN-001_X_01.jpg
    NEG-TRAIN-001.mp4     tanpa koin / benda mirip   -> dataset/mentah/NEG-TRAIN-001/NEG-TRAIN-001_X_01.jpg

Pemakaian:
    python scripts/video_ke_foto.py --video-folder video/            # semua video di folder
    python scripts/video_ke_foto.py --video video/R500-03_A.mp4      # satu video
    python scripts/video_ke_foto.py --video-folder video/ --tiap 1.0 # 1 foto per detik
    python scripts/video_ke_foto.py --video-folder video/ --jumlah 15 # 15 foto per video, tersebar rata

Video boleh bernama default (mis. VID_2026.mp4) bila ditaruh di folder yang bernama seperti
nama di atas, contoh: video/R500-03_A/VID_2026.mp4 -> koin R500-03, sisi nominal.
Pencarian video bersifat rekursif (masuk ke subfolder).

Frame buram (nilai ketajaman Laplacian rendah) dilewati otomatis.
Foto lama dengan nama yang sama TIDAK ditimpa: penomoran dilanjutkan.
"""
import argparse
import re
import sys
from pathlib import Path

import cv2

POLA = re.compile(
    r"^(?P<id>R(?:100|200|500|1000)-\d{2})_(?P<sisi>[AG])$"
    r"|^(?P<id2>(?:MIX|NEG)-(?:TRAIN|VAL|TEST)-\d{3})$"
)
EKSTENSI = {".mp4", ".mov", ".avi", ".mkv", ".m4v"}


def urai_nama(stem):
    m = POLA.match(stem)
    if not m:
        return None
    if m["id"]:
        return m["id"], m["sisi"]
    return m["id2"], "X"


def proses(video, keluar_root, tiap_detik, min_tajam, maks, jumlah=None):
    # Nama file dulu; kalau tidak cocok, pakai nama folder induknya (video boleh bernama default).
    nama = urai_nama(video.stem) or urai_nama(video.parent.name)
    if nama is None:
        print(f"LEWATI {video}: nama file atau nama folder induknya harus seperti R500-03_A, R500-03_G, MIX-TRAIN-001, NEG-VAL-002")
        return 0
    id_, sisi = nama
    folder = keluar_root / id_
    folder.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        print(f"GAGAL membuka {video}")
        return 0
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    langkah = max(1, round(fps * tiap_detik))
    if jumlah:  # tetapkan jumlah foto per video, tersebar rata di seluruh durasi
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if total > 0:
            langkah = max(1, total // jumlah)
            maks = jumlah
    nomor = len(list(folder.glob(f"{id_}_{sisi}_*.jpg")))
    awal = nomor

    idx = buram = 0
    while nomor - awal < maks:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % langkah == 0:
            tajam = cv2.Laplacian(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
            if tajam < min_tajam:
                buram += 1
            else:
                nomor += 1
                cv2.imwrite(str(folder / f"{id_}_{sisi}_{nomor:02d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
        idx += 1
    cap.release()
    durasi = idx / fps
    print(f"{video.name}: durasi {durasi:.0f} dtk, {nomor - awal} foto disimpan, {buram} dilewati (buram) -> {folder}")
    return nomor - awal


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--video", help="satu file video")
    g.add_argument("--video-folder", help="folder berisi banyak video")
    ap.add_argument("--keluar", default="dataset/mentah")
    ap.add_argument("--tiap", type=float, default=1.5, help="ambil 1 foto setiap N detik (default 1.5)")
    ap.add_argument("--min-tajam", type=float, default=60.0, help="ambang ketajaman; naikkan bila masih ada foto buram")
    ap.add_argument("--maks", type=int, default=30, help="maksimal foto per video (default 30)")
    ap.add_argument("--jumlah", type=int, default=None, help="ambil N foto per video, tersebar rata (mengabaikan --tiap)")
    a = ap.parse_args()

    if a.video:
        videos = [Path(a.video)]
    else:
        videos = sorted(p for p in Path(a.video_folder).rglob("*") if p.is_file() and p.suffix.lower() in EKSTENSI)
    if not videos:
        sys.exit("Tidak ada video ditemukan.")

    total = sum(proses(v, Path(a.keluar), a.tiap, a.min_tajam, a.maks, a.jumlah) for v in videos)
    print(f"\nSelesai: {len(videos)} video -> {total} foto. Lanjut: python scripts/cek_jumlah.py")


if __name__ == "__main__":
    main()
