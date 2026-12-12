"""Menyusun foto mentah menjadi folder train/valid/test untuk diunggah ke Roboflow.

Pembagian mengikuti dataset/catatan_koin.csv (kolom split), per KOIN FISIK, bukan per foto.
Folder valid/test/train dari hasil ini membuat Roboflow otomatis memakai split tersebut.

Pemakaian (dari folder TA_KOIN):
    python scripts/siapkan_upload_roboflow.py
    python scripts/siapkan_upload_roboflow.py --mentah dataset/mentah --keluar dataset/upload_roboflow

Foto disalin (bukan dipindah). Folder koin yang tidak ada di CSV dilewati dan dilaporkan.
"""
import argparse
import csv
import shutil
from pathlib import Path

PETA = {"train": "train", "val": "valid", "valid": "valid", "test": "test"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="dataset/catatan_koin.csv")
    ap.add_argument("--mentah", default="dataset/mentah")
    ap.add_argument("--keluar", default="dataset/upload_roboflow")
    a = ap.parse_args()

    split = {}
    with open(a.csv, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            split[r["id_koin"].strip()] = PETA[r["split"].strip().lower()]

    mentah, keluar = Path(a.mentah), Path(a.keluar)
    hitung = {"train": 0, "valid": 0, "test": 0}
    for folder in sorted(p for p in mentah.iterdir() if p.is_dir()):
        sp = split.get(folder.name)
        if sp is None:
            print(f"LEWATI {folder.name}: tidak ada di CSV")
            continue
        tujuan = keluar / sp
        tujuan.mkdir(parents=True, exist_ok=True)
        for foto in sorted(folder.glob("*.jpg")):
            shutil.copy2(foto, tujuan / foto.name)
            hitung[sp] += 1
    print(hitung, "->", keluar)


if __name__ == "__main__":
    main()
