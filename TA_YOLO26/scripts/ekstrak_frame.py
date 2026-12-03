"""
ekstrak_frame.py — Mengambil frame dari video untuk menambah dataset.

    python scripts/ekstrak_frame.py --video RAM-07_S3.mp4 --keluar raw/ --setiap 15

Nama output mengikuti protokol: <nama_video>_NNN.jpg  (mis. RAM-07_S3_001.jpg).
Frame buram (nilai ketajaman Laplacian < --min-tajam) dilewati otomatis.
"""
import argparse
from pathlib import Path

import cv2


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--keluar", default="raw")
    ap.add_argument("--setiap", type=int, default=15, help="ambil 1 frame setiap N frame (default 15 = 2 fps pada video 30 fps)")
    ap.add_argument("--min-tajam", type=float, default=60.0, help="ambang ketajaman; naikkan jika masih banyak frame buram")
    ap.add_argument("--maks", type=int, default=60, help="maksimal frame yang disimpan per video")
    args = ap.parse_args()

    video = Path(args.video)
    keluar = Path(args.keluar)
    keluar.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise SystemExit(f"Video tidak bisa dibuka: {video}")

    idx = simpan = buram = 0
    while simpan < args.maks:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % args.setiap == 0:
            tajam = cv2.Laplacian(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
            if tajam < args.min_tajam:
                buram += 1
            else:
                simpan += 1
                cv2.imwrite(str(keluar / f"{video.stem}_{simpan:03d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
        idx += 1
    cap.release()
    print(f"{video.name}: {idx} frame dibaca, {simpan} disimpan, {buram} dilewati karena buram -> {keluar}")


if __name__ == "__main__":
    main()
