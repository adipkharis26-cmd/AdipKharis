"""
benchmark_fps.py — Mengukur kecepatan deteksi (FPS) secara end-to-end.

    # pada gambar test
    python scripts/benchmark_fps.py --model app/models/best.pt --sumber dataset_final/images/test
    # pada video
    python scripts/benchmark_fps.py --model app/models/best.pt --sumber video_test/uji1.mp4
    # bandingkan beberapa model & ukuran input
    python scripts/benchmark_fps.py --model best_n.pt best_s.pt --imgsz 416 640 --sumber dataset_final/images/test

FPS end-to-end = jumlah frame / total waktu (baca gambar + preprocess + inferensi + postprocess).
Hasil disimpan ke hasil/benchmark_fps.csv (ditambahkan, tidak menimpa), lengkap dengan nama perangkat.
"""
from __future__ import annotations

import argparse
import csv
import platform
import time
from datetime import datetime
from pathlib import Path

import cv2
import torch
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
EKSTENSI_GAMBAR = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def nama_perangkat(device: str | None) -> str:
    if device != "cpu" and torch.cuda.is_available():
        return torch.cuda.get_device_name(0)
    return platform.processor() or platform.machine() or "CPU"


def frames_dari(sumber: Path, maks: int):
    if sumber.is_dir():
        files = sorted(p for p in sumber.iterdir() if p.suffix.lower() in EKSTENSI_GAMBAR)[:maks]
        for p in files:
            yield cv2.imread(str(p))
    else:
        cap = cv2.VideoCapture(str(sumber))
        n = 0
        while n < maks:
            ok, f = cap.read()
            if not ok:
                break
            n += 1
            yield f
        cap.release()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", nargs="+", required=True)
    ap.add_argument("--sumber", required=True, help="folder gambar atau file video")
    ap.add_argument("--imgsz", type=int, nargs="+", default=[640])
    ap.add_argument("--device", default=None, help="0 (GPU) atau cpu")
    ap.add_argument("--maks", type=int, default=200, help="jumlah frame yang diukur")
    ap.add_argument("--warmup", type=int, default=10)
    args = ap.parse_args()

    sumber = Path(args.sumber)
    frames = [f for f in frames_dari(sumber, args.maks) if f is not None]
    if not frames:
        raise SystemExit("Tidak ada frame yang bisa dibaca.")
    perangkat = nama_perangkat(args.device)
    hasil = []
    for mp in args.model:
        model = YOLO(mp)
        for sz in args.imgsz:
            for f in frames[: args.warmup]:
                model.predict(f, imgsz=sz, device=args.device, verbose=False)
            if torch.cuda.is_available() and args.device != "cpu":
                torch.cuda.synchronize()
            t0 = time.perf_counter()
            inf_ms = []
            for f in frames:
                r = model.predict(f, imgsz=sz, device=args.device, verbose=False)[0]
                inf_ms.append(r.speed["inference"])
            if torch.cuda.is_available() and args.device != "cpu":
                torch.cuda.synchronize()
            dt = time.perf_counter() - t0
            baris = {
                "waktu": datetime.now().strftime("%Y-%m-%d %H:%M"), "model": Path(mp).name, "imgsz": sz,
                "perangkat": perangkat, "jumlah_frame": len(frames),
                "inferensi_ms_rata2": round(sum(inf_ms) / len(inf_ms), 2),
                "end_to_end_ms_rata2": round(dt * 1000 / len(frames), 2),
                "fps_end_to_end": round(len(frames) / dt, 1),
            }
            hasil.append(baris)
            print(baris)

    out = ROOT / "hasil" / "benchmark_fps.csv"
    out.parent.mkdir(exist_ok=True)
    baru = not out.exists()
    with open(out, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(hasil[0]))
        if baru:
            w.writeheader()
        w.writerows(hasil)
    print(f"\nDisimpan ke {out}. Kategori (untuk BAB IV 4.9): >=25 FPS real-time, 10–25 FPS hampir real-time, <10 FPS tidak real-time.")


if __name__ == "__main__":
    main()
