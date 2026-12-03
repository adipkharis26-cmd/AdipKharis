"""
evaluasi_test.py — Evaluasi model pada data TEST (data yang TIDAK dipakai saat training).

    python scripts/evaluasi_test.py --model runs/E2_yolo26s/weights/best.pt --data dataset_final/data.yaml

Output (folder hasil/evaluasi_<nama>/):
  - tabel_per_kelas.csv / .md : Precision, Recall, F1, mAP@0.5, mAP@0.5:0.95 per kelas + rata-rata
  - ringkasan.json            : metrik keseluruhan + kecepatan (ms/gambar) + FPS
  - confusion_matrix*.png, PR/F1 curve, contoh prediksi (dibuat oleh Ultralytics)

Definisi (untuk BAB II 2.8):
  Precision = TP / (TP + FP)       Recall = TP / (TP + FN)
  F1 = 2·P·R / (P + R)              AP = luas di bawah kurva Precision–Recall
  mAP@0.5 = rata-rata AP semua kelas pada IoU 0,5
  mAP@0.5:0.95 = rata-rata AP pada IoU 0,50; 0,55; …; 0,95
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]


def f1(p: float, r: float) -> float:
    return 2 * p * r / (p + r) if (p + r) > 0 else 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--split", default="test", choices=["test", "val"])
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--conf", type=float, default=0.001, help="0.001 = standar perhitungan mAP")
    ap.add_argument("--iou", type=float, default=0.7)
    ap.add_argument("--device", default=None, help="0 untuk GPU, cpu untuk CPU (default otomatis)")
    ap.add_argument("--nama", default=None, help="nama folder output (default: nama folder eksperimen)")
    args = ap.parse_args()

    model_path = Path(args.model)
    nama = args.nama or (model_path.parent.parent.name if model_path.parent.name == "weights" else model_path.stem)
    keluar = ROOT / "hasil" / f"evaluasi_{nama}"

    model = YOLO(str(model_path))
    m = model.val(data=args.data, split=args.split, imgsz=args.imgsz, conf=args.conf, iou=args.iou,
                  device=args.device, plots=True, project=str(keluar.parent), name=keluar.name,
                  exist_ok=True, verbose=False)

    names = m.names  # dict id->nama
    box = m.box
    baris = []
    for i, cls_id in enumerate(box.ap_class_index):
        p, r = float(box.p[i]), float(box.r[i])
        baris.append({
            "kelas": names[int(cls_id)],
            "precision": round(p, 4), "recall": round(r, 4), "f1": round(f1(p, r), 4),
            "mAP50": round(float(box.ap50[i]), 4), "mAP50_95": round(float(box.ap[i]), 4),
        })
    P, R = float(box.mp), float(box.mr)
    rata = {"kelas": "RATA-RATA (all)", "precision": round(P, 4), "recall": round(R, 4), "f1": round(f1(P, R), 4),
            "mAP50": round(float(box.map50), 4), "mAP50_95": round(float(box.map), 4)}
    baris.append(rata)

    keluar.mkdir(parents=True, exist_ok=True)
    with open(keluar / "tabel_per_kelas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rata))
        w.writeheader()
        w.writerows(baris)

    md = ["| Kelas | Precision | Recall | F1-Score | mAP@0.5 | mAP@0.5:0.95 |", "|---|---|---|---|---|---|"]
    for b in baris:
        md.append(f"| {b['kelas']} | {b['precision']:.3f} | {b['recall']:.3f} | {b['f1']:.3f} | {b['mAP50']:.3f} | {b['mAP50_95']:.3f} |")
    (keluar / "tabel_per_kelas.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    speed = m.speed  # ms per gambar: preprocess, inference, postprocess
    total_ms = sum(speed.values())
    ringkasan = {
        "model": str(model_path), "split": args.split, "imgsz": args.imgsz,
        **{k: v for k, v in rata.items() if k != "kelas"},
        "speed_ms": {k: round(v, 2) for k, v in speed.items()},
        "total_ms_per_gambar": round(total_ms, 2),
        "fps_estimasi": round(1000 / total_ms, 1) if total_ms else None,
    }
    (keluar / "ringkasan.json").write_text(json.dumps(ringkasan, indent=2), encoding="utf-8")

    print("\n".join(md))
    print(f"\nKecepatan (ms/gambar): {ringkasan['speed_ms']}  -> ±{ringkasan['fps_estimasi']} FPS")
    print(f"Semua output: {keluar}")


if __name__ == "__main__":
    main()
