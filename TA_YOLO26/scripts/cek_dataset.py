"""
cek_dataset.py — Validasi kualitas dataset YOLO sebelum training.

Contoh:
    python scripts/cek_dataset.py --sumber export_roboflow
    python scripts/cek_dataset.py --sumber dataset_final --qc 30

Yang diperiksa:
  [ERROR]  label tanpa gambar, ID kelas di luar rentang, format baris salah, koordinat di luar 0–1,
           lebar/tinggi kotak = 0, file gambar rusak/tidak bisa dibuka.
  [WARN]   gambar tanpa label (dianggap background), kotak sangat kecil (< 1% sisi gambar),
           gambar duplikat persis (hash sama), kotak ganda identik.
Output: ringkasan di terminal + hasil/cek_dataset.csv + contoh gambar berkotak di hasil/qc_anotasi/.
Exit code 1 jika ada ERROR (supaya tidak lanjut training dengan data rusak).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import yaml

ROOT = Path(__file__).resolve().parents[1]
EKSTENSI_GAMBAR = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
WARNA = [(255, 56, 56), (255, 157, 151), (255, 112, 31), (255, 178, 29),
         (207, 210, 49), (72, 249, 10), (26, 147, 52), (0, 212, 187)]


def baca_names(yaml_path: Path) -> list[str]:
    names = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))["names"]
    return [names[k] for k in sorted(names, key=int)] if isinstance(names, dict) else list(names)


def label_untuk(img: Path) -> Path:
    bagian = list(img.parts)
    if "images" in bagian:
        idx = len(bagian) - 1 - bagian[::-1].index("images")
        bagian[idx] = "labels"
        kandidat = Path(*bagian).with_suffix(".txt")
        if kandidat.exists():
            return kandidat
    return img.with_suffix(".txt")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sumber", required=True, help="folder dataset (dicari rekursif)")
    ap.add_argument("--yaml", default=str(ROOT / "dataset" / "data.yaml"))
    ap.add_argument("--qc", type=int, default=20, help="jumlah contoh gambar berkotak untuk dicek visual")
    args = ap.parse_args()

    sumber = Path(args.sumber)
    names = baca_names(Path(args.yaml))
    nc = len(names)
    gambar = sorted(p for p in sumber.rglob("*") if p.suffix.lower() in EKSTENSI_GAMBAR)
    semua_label = {p.resolve() for p in sumber.rglob("*.txt")
                   if p.name != "classes.txt" and not p.name.upper().startswith("README")}
    if not gambar:
        sys.exit(f"Tidak ada gambar di {sumber}")

    masalah: list[tuple[str, str, str]] = []  # (tingkat, file, pesan)
    inst = Counter()
    img_per_kelas = Counter()
    ukuran_kotak = defaultdict(list)
    hash_ke_file: dict[str, list[str]] = defaultdict(list)
    label_terpakai = set()
    n_background = 0

    for img in gambar:
        hash_ke_file[hashlib.md5(img.read_bytes()).hexdigest()].append(img.name)
        im = cv2.imread(str(img))
        if im is None:
            masalah.append(("ERROR", img.name, "gambar rusak / tidak bisa dibaca"))
            continue
        lbl = label_untuk(img)
        if not lbl.exists():
            n_background += 1
            masalah.append(("WARN", img.name, "tidak ada file label (dianggap background)"))
            continue
        label_terpakai.add(lbl.resolve())
        baris_list = [b.strip() for b in lbl.read_text(encoding="utf-8").splitlines() if b.strip()]
        if not baris_list:
            n_background += 1
        kelas_di_gambar = set()
        for no, baris in enumerate(baris_list, 1):
            p = baris.split()
            if len(p) != 5:
                masalah.append(("ERROR", lbl.name, f"baris {no}: harus 5 angka, dapat {len(p)} (segmentasi/format salah?)"))
                continue
            try:
                c = int(float(p[0]))
                x, y, w, h = map(float, p[1:])
            except ValueError:
                masalah.append(("ERROR", lbl.name, f"baris {no}: bukan angka"))
                continue
            if not 0 <= c < nc:
                masalah.append(("ERROR", lbl.name, f"baris {no}: class_id {c} di luar 0..{nc - 1}"))
                continue
            if not all(0 <= v <= 1 for v in (x, y, w, h)):
                masalah.append(("ERROR", lbl.name, f"baris {no}: koordinat di luar 0–1"))
            if w <= 0 or h <= 0:
                masalah.append(("ERROR", lbl.name, f"baris {no}: lebar/tinggi kotak 0"))
            elif min(w, h) < 0.01:
                masalah.append(("WARN", lbl.name, f"baris {no}: kotak sangat kecil ({w:.3f}x{h:.3f})"))
            inst[names[c]] += 1
            kelas_di_gambar.add(names[c])
            ukuran_kotak[names[c]].append(w * h)
        if len(set(baris_list)) != len(baris_list):
            masalah.append(("WARN", lbl.name, "ada kotak ganda identik"))
        for k in kelas_di_gambar:
            img_per_kelas[k] += 1

    for lbl in sorted(semua_label - label_terpakai):
        masalah.append(("ERROR", lbl.name, "label tanpa gambar pasangan"))
    for h, files in hash_ke_file.items():
        if len(files) > 1:
            masalah.append(("WARN", ", ".join(files[:3]), f"{len(files)} gambar identik (duplikat)"))

    # ---- ringkasan
    n_err = sum(1 for m in masalah if m[0] == "ERROR")
    n_warn = len(masalah) - n_err
    print(f"\nTotal gambar: {len(gambar)}  | background/tanpa kotak: {n_background}")
    print(f"{'kelas':12s} {'instance':>9s} {'gambar':>7s} {'luas_kotak_rata2':>17s}")
    for n in names:
        luas = ukuran_kotak[n]
        rata = f"{sum(luas) / len(luas):.1%}" if luas else "-"
        tanda = "  <-- kurang dari 200 instance" if inst[n] < 200 else ""
        print(f"{n:12s} {inst[n]:9d} {img_per_kelas[n]:7d} {rata:>17s}{tanda}")
    if inst:
        rasio = max(inst.values()) / max(1, min(inst[n] for n in names))
        print(f"Rasio kelas terbanyak/tersedikit: {rasio:.1f}x {'(tidak seimbang, > 3x)' if rasio > 3 else '(cukup seimbang)'}")

    print(f"\nERROR: {n_err}   WARN: {n_warn}")
    for m in [m for m in masalah if m[0] == "ERROR"][:30]:
        print(" ", *m)

    hasil = ROOT / "hasil"
    hasil.mkdir(exist_ok=True)
    with open(hasil / "cek_dataset.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tingkat", "file", "pesan"])
        w.writerows(masalah)
    print("Detail semua masalah: hasil/cek_dataset.csv")

    # ---- contoh visual
    qc_dir = hasil / "qc_anotasi"
    qc_dir.mkdir(exist_ok=True)
    rng = random.Random(0)
    for img in rng.sample(gambar, min(args.qc, len(gambar))):
        im = cv2.imread(str(img))
        lbl = label_untuk(img)
        if im is None or not lbl.exists():
            continue
        H, W = im.shape[:2]
        for baris in lbl.read_text(encoding="utf-8").splitlines():
            p = baris.split()
            if len(p) != 5:
                continue
            c = int(float(p[0]))
            if not 0 <= c < nc:
                continue
            x, y, w, h = map(float, p[1:])
            x1, y1, x2, y2 = int((x - w / 2) * W), int((y - h / 2) * H), int((x + w / 2) * W), int((y + h / 2) * H)
            warna = WARNA[c % len(WARNA)][::-1]
            t = max(2, W // 400)
            cv2.rectangle(im, (x1, y1), (x2, y2), warna, t)
            cv2.putText(im, names[c], (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, t * 0.5, warna, t)
        cv2.imwrite(str(qc_dir / f"qc_{img.stem}.jpg"), im)
    print(f"Contoh gambar berkotak untuk dicek visual: {qc_dir}")
    sys.exit(1 if n_err else 0)


if __name__ == "__main__":
    main()
