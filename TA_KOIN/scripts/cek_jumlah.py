"""Mengecek kelengkapan foto terhadap catatan_koin.csv dan protokol.

Pemakaian:
    python scripts/cek_jumlah.py
"""
import csv
import re
from collections import Counter
from pathlib import Path

MENTAH = Path("dataset/mentah")
CATATAN = Path("dataset/catatan_koin.csv")
CAMPURAN = Path("dataset/catatan_campuran.csv")
TARGET_PER_SISI = 3
POLA = re.compile(r"^(?P<id>[A-Z0-9-]+)_(?P<sisi>[AGX])_(?P<no>\d{2})\.jpg$")


def main():
    with open(CATATAN, newline="", encoding="utf-8") as f:
        koin = {b["id_koin"]: b for b in csv.DictReader(f)}

    foto = Counter()
    salah_nama = []
    for p in MENTAH.rglob("*.jpg") if MENTAH.exists() else []:
        m = POLA.match(p.name)
        if not m or m["id"] != p.parent.name:
            salah_nama.append(str(p))
            continue
        foto[(m["id"], m["sisi"])] += 1

    print("== Koin tunggal ==")
    kurang, tak_tercatat = [], set()
    per_split = Counter()
    for (id_, sisi), n in foto.items():
        if id_.startswith("R") and id_ not in koin:
            tak_tercatat.add(id_)
    for id_, b in koin.items():
        for sisi in "AG":
            n = foto[(id_, sisi)]
            per_split[(b["split"] or "-", b["nominal"])] += n
            if n < TARGET_PER_SISI:
                kurang.append(f"{id_} sisi {sisi}: {n}/{TARGET_PER_SISI}")
    for (split, nominal), n in sorted(per_split.items()):
        print(f"  {split:5} Rp{nominal:<5} {n} foto")
    print(f"  Kurang foto: {len(kurang)}")
    for k in kurang[:40]:
        print("   -", k)

    print("\n== Campuran dan negatif ==")
    for jenis in ("MIX", "NEG"):
        for split in ("TRAIN", "VAL", "TEST"):
            n = sum(v for (i, _), v in foto.items() if i.startswith(f"{jenis}-{split}-"))
            print(f"  {jenis}-{split}: {n} foto")

    if CAMPURAN.exists():
        with open(CAMPURAN, newline="", encoding="utf-8") as f:
            tercatat = {b["nama_foto"] for b in csv.DictReader(f)}
        mix = {f"{i}_X_{n:02d}.jpg" for (i, s), c in foto.items() if i.startswith("MIX") for n in range(1, c + 1)}
        belum = sorted(mix - tercatat)
        print(f"  Foto campuran belum dicatat di {CAMPURAN.name}: {len(belum)}")
        for b in belum[:20]:
            print("   -", b)

    if tak_tercatat:
        print("\nID dipotret tapi tidak ada di catatan_koin.csv:", ", ".join(sorted(tak_tercatat)))
    if salah_nama:
        print("\nNama file/folder tidak sesuai format:")
        for s in salah_nama[:20]:
            print("   -", s)
    print(f"\nTotal foto: {sum(foto.values())}")


if __name__ == "__main__":
    main()
