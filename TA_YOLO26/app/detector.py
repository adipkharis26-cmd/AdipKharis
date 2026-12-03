"""
detector.py — Modul inti deteksi HardwareScan (dipisah dari UI agar mudah diuji & dijelaskan).

Kelas utama: Detektor
  - deteksi_gambar(img_bgr)          -> (gambar_beranotasi_bgr, list deteksi, info_kecepatan)
  - proses_video(path_in, path_out)  -> generator progres + ringkasan objek unik (tracking ByteTrack)
  - ringkas(deteksi)                 -> jumlah per kelas (inventaris)
"""
from __future__ import annotations

import shutil
import subprocess
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterator

import cv2
import numpy as np
from ultralytics import YOLO

# Nama tampilan Bahasa Indonesia. Jika kelas tidak ada di sini, nama aslinya yang dipakai.
NAMA_TAMPILAN = {
    "cpu_cooler": "Pendingin CPU",
    "hdd": "Hard Disk (HDD)",
    "processor": "Prosesor (CPU)",
    "psu": "Power Supply (PSU)",
    "ram": "RAM",
    "ssd_m2": "SSD M.2",
    "ssd_sata": "SSD SATA 2,5\"",
    "vga": "Kartu Grafis (VGA)",
}

# Palet warna (BGR) per ID kelas, konsisten di semua mode
PALET = [(56, 56, 255), (151, 157, 255), (31, 112, 255), (29, 178, 255),
         (49, 210, 207), (10, 249, 72), (52, 147, 26), (187, 212, 0),
         (168, 153, 44), (255, 194, 0)]


@dataclass
class Deteksi:
    kelas_id: int
    kelas: str
    nama_tampilan: str
    confidence: float
    x1: int
    y1: int
    x2: int
    y2: int
    track_id: int | None = None

    def ke_dict(self) -> dict:
        return asdict(self)


class Detektor:
    def __init__(self, model_path: str | Path, device: str | None = None):
        self.model_path = str(model_path)
        self.model = YOLO(self.model_path)
        self.device = device
        self.names: dict[int, str] = self.model.names
        # Pemanasan (warm-up): inferensi pertama selalu lambat; dilakukan sekali saat model dimuat
        # agar waktu/FPS yang tampil di aplikasi mencerminkan kecepatan sebenarnya.
        self.model.predict(np.zeros((640, 640, 3), np.uint8), device=self.device, verbose=False)

    # ------------------------------------------------------------------ util
    def tampil(self, kelas: str) -> str:
        return NAMA_TAMPILAN.get(kelas, kelas)

    def _ke_deteksi(self, hasil) -> list[Deteksi]:
        keluaran = []
        boxes = hasil.boxes
        if boxes is None or len(boxes) == 0:
            return keluaran
        xyxy = boxes.xyxy.cpu().numpy().astype(int)
        cls = boxes.cls.cpu().numpy().astype(int)
        conf = boxes.conf.cpu().numpy()
        ids = boxes.id.cpu().numpy().astype(int) if boxes.id is not None else [None] * len(cls)
        for (x1, y1, x2, y2), c, p, t in zip(xyxy, cls, conf, ids):
            nama = self.names[int(c)]
            keluaran.append(Deteksi(int(c), nama, self.tampil(nama), round(float(p), 4),
                                    int(x1), int(y1), int(x2), int(y2), None if t is None else int(t)))
        return keluaran

    def gambar_kotak(self, img: np.ndarray, deteksi: list[Deteksi]) -> np.ndarray:
        out = img.copy()
        h, w = out.shape[:2]
        tebal = max(2, round(min(h, w) / 300))
        skala = max(0.5, min(h, w) / 900)
        for d in deteksi:
            warna = PALET[d.kelas_id % len(PALET)]
            cv2.rectangle(out, (d.x1, d.y1), (d.x2, d.y2), warna, tebal)
            label = f"{d.nama_tampilan} {d.confidence:.2f}" + (f" #{d.track_id}" if d.track_id is not None else "")
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, skala, max(1, tebal - 1))
            y_teks = max(d.y1, th + 6)
            cv2.rectangle(out, (d.x1, y_teks - th - 6), (d.x1 + tw + 4, y_teks), warna, -1)
            cv2.putText(out, label, (d.x1 + 2, y_teks - 4), cv2.FONT_HERSHEY_SIMPLEX, skala,
                        (255, 255, 255), max(1, tebal - 1), cv2.LINE_AA)
        return out

    @staticmethod
    def ringkas(deteksi: list[Deteksi]) -> Counter:
        return Counter(d.nama_tampilan for d in deteksi)

    # ------------------------------------------------------------------ gambar
    def deteksi_gambar(self, img_bgr: np.ndarray, conf: float = 0.4, iou: float = 0.7, imgsz: int = 640,
                       kelas: list[int] | None = None):
        t0 = time.perf_counter()
        hasil = self.model.predict(img_bgr, conf=conf, iou=iou, imgsz=imgsz, classes=kelas,
                                   device=self.device, verbose=False)[0]
        deteksi = self._ke_deteksi(hasil)
        total_ms = (time.perf_counter() - t0) * 1000
        info = {k: round(v, 1) for k, v in hasil.speed.items()}
        info["total_ms"] = round(total_ms, 1)
        info["fps"] = round(1000 / total_ms, 1) if total_ms else 0.0
        return self.gambar_kotak(img_bgr, deteksi), deteksi, info

    # ------------------------------------------------------------------ video
    def proses_video(self, path_in: str, path_out: str, conf: float = 0.4, iou: float = 0.7, imgsz: int = 640,
                     kelas: list[int] | None = None, lewati: int = 1) -> Iterator[dict]:
        """Memproses video dengan tracking. Menghasilkan dict progres; dict terakhir berisi 'selesai': True."""
        cap = cv2.VideoCapture(path_in)
        if not cap.isOpened():
            raise ValueError("Video tidak bisa dibuka")
        fps_src = cap.get(cv2.CAP_PROP_FPS) or 30
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        # OpenCV versi pip umumnya hanya bisa menulis 'mp4v' (tidak bisa diputar di browser).
        # Video ditulis dulu ke file mentah, lalu dikonversi ke H.264 oleh ffmpeg (lihat _ke_h264).
        path_mentah = str(Path(path_out).with_suffix(".mentah.mp4"))
        writer = cv2.VideoWriter(path_mentah, cv2.VideoWriter_fourcc(*"mp4v"), fps_src / lewati, (w, h))
        track_kelas: dict[int, str] = {}          # track_id -> kelas tampilan (objek unik)
        conf_per_kelas: dict[str, list[float]] = defaultdict(list)
        maks_per_frame: Counter = Counter()        # jumlah maksimum yang terlihat bersamaan
        idx = diproses = 0
        t0 = time.perf_counter()
        frame_terakhir = None
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            idx += 1
            if (idx - 1) % lewati:
                continue
            hasil = self.model.track(frame, persist=True, tracker="bytetrack.yaml", conf=conf, iou=iou,
                                     imgsz=imgsz, classes=kelas, device=self.device, verbose=False)[0]
            deteksi = self._ke_deteksi(hasil)
            for d in deteksi:
                conf_per_kelas[d.nama_tampilan].append(d.confidence)
                if d.track_id is not None:
                    track_kelas.setdefault(d.track_id, d.nama_tampilan)
            for k, n in self.ringkas(deteksi).items():
                maks_per_frame[k] = max(maks_per_frame[k], n)
            frame_terakhir = self.gambar_kotak(frame, deteksi)
            writer.write(frame_terakhir)
            diproses += 1
            if diproses % 10 == 0:
                yield {"selesai": False, "progres": min(idx / total, 1.0), "frame": frame_terakhir,
                       "fps_proses": diproses / (time.perf_counter() - t0)}
        cap.release()
        writer.release()
        h264 = _ke_h264(path_mentah, path_out)
        # model.track menyimpan state tracker; reset agar video berikutnya mulai dari ID baru
        if hasattr(self.model, "predictor") and self.model.predictor is not None:
            self.model.predictor.trackers = None
            self.model.predictor = None
        durasi = time.perf_counter() - t0
        yield {
            "selesai": True, "progres": 1.0, "frame": frame_terakhir,
            "objek_unik": dict(Counter(track_kelas.values())),
            "maks_bersamaan": dict(maks_per_frame),
            "conf_rata2": {k: round(float(np.mean(v)), 3) for k, v in conf_per_kelas.items()},
            "frame_diproses": diproses, "durasi_s": round(durasi, 1),
            "fps_proses": round(diproses / durasi, 1) if durasi else 0.0,
            "h264": h264,
        }


def _ke_h264(path_mentah: str, path_out: str) -> bool:
    """Konversi ke H.264 (yuv420p) agar bisa diputar di browser. Jika ffmpeg tidak ada, file mentah dipakai."""
    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", path_mentah, "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", path_out], check=True)
        Path(path_mentah).unlink(missing_ok=True)
        return True
    except Exception:  # imageio-ffmpeg belum terpasang / konversi gagal
        shutil.move(path_mentah, path_out)
        return False
