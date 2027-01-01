"""Deteksi koin sekali jalan untuk web. Memakai OpenVINO bila terpasang (sekitar 3 kali lebih cepat di prosesor Intel),
kalau tidak ada tetap memakai PyTorch. Bobot modelnya sama, hanya mesin hitungnya yang berbeda.

REFERENSI
- Model dan praproses/NMS: YOLOv13 (iMoonLab), https://github.com/iMoonLab/yolov13, turunan Ultralytics, lisensi AGPL-3.0.
- OpenVINO: https://github.com/openvinotoolkit/openvino, lisensi Apache-2.0.
"""
from pathlib import Path

import numpy as np
import torch
from ultralytics import YOLO
from ultralytics.data.augment import LetterBox
from ultralytics.utils.ops import non_max_suppression, scale_boxes

try:
    import openvino as ov
except ImportError:
    ov = None


class Detektor:
    def __init__(self, bobot, imgsz=960, conf_min=0.25, iou=0.70, pakai_ov=True):
        self.imgsz, self.conf_min, self.iou = imgsz, conf_min, iou
        yolo = YOLO(bobot)
        self.names, self.net = yolo.names, yolo.model.eval().float()
        self.mesin = "OpenVINO" if ov and pakai_ov else "PyTorch"
        self.cache = Path(bobot).parent / "cache_openvino"
        self.awalan = f"{Path(bobot).stem}_{int(Path(bobot).stat().st_mtime)}"
        self.siap = {}                                # ukuran masukan -> model OpenVINO yang sudah disiapkan

    def _ov(self, x):
        """Ubah model ke OpenVINO untuk satu ukuran masukan. Pertama kali lambat, sesudahnya dibaca dari cache."""
        bentuk = tuple(x.shape)
        if bentuk not in self.siap:
            f = self.cache / f"{self.awalan}_{bentuk[2]}x{bentuk[3]}.xml"
            m = None
            if f.exists():
                try:
                    m = ov.Core().read_model(f)
                except RuntimeError:                  # berkas rusak (misalnya server dimatikan saat menyimpan): buat ulang
                    print("Cache model rusak, dibuat ulang:", f.name)
            if m is None:
                self.net(x)
                m = ov.convert_model(torch.jit.trace(self.net, x, strict=False, check_trace=False),
                                     example_input=x, input=list(bentuk))
                self.cache.mkdir(exist_ok=True)
                ov.save_model(m, f, compress_to_fp16=False)
            self.siap[bentuk] = ov.Core().compile_model(m, "CPU", {"PERFORMANCE_HINT": "LATENCY"})
        return torch.from_numpy(self.siap[bentuk](x.numpy())[0])

    @torch.no_grad()
    def __call__(self, frame):
        """frame BGR -> daftar dict(nama, conf, box) dalam piksel frame asli."""
        g = LetterBox((self.imgsz, self.imgsz), auto=True, stride=32)(image=frame)
        x = torch.from_numpy(np.ascontiguousarray(g[..., ::-1].transpose(2, 0, 1))).float()[None] / 255
        y = self._ov(x) if self.mesin == "OpenVINO" else self.net(x)[0]
        p = non_max_suppression(y, self.conf_min, self.iou, agnostic=True)[0]
        p[:, :4] = scale_boxes(x.shape[2:], p[:, :4], frame.shape)
        hasil = []
        for x1, y1, x2, y2, c, k in p.tolist():
            lb, tg = x2 - x1, y2 - y1
            if max(lb, tg) <= 1.5 * max(1, min(lb, tg)):          # koin itu bulat: buang kotak memanjang
                hasil.append(dict(nama=self.names[int(k)], conf=c, box=(int(x1), int(y1), int(x2), int(y2))))
        return hasil
