"""Membagi keping koin ke train/val/test SEBELUM difoto (70/20/10 per nominal).

Pemakaian:
    python scripts/bagi_koin.py dataset/catatan_koin.csv

Aturan:
- Dibagi per KEPING, terpisah untuk tiap nominal (stratified), seed tetap 42.
- Jumlah test = round(10% x n), minimal 1; val = round(20% x n), minimal 1.
- Keping test lalu val dipilih dengan mengutamakan tahun cetak yang belum terwakili,
  supaya data uji mencakup tahun yang beragam.
- Kolom `split` di CSV ditimpa. Ringkasan dicetak untuk lampiran laporan.
"""
import argparse
import csv
import random
import sys
from collections import defaultdict

SEED = 42
PROPORSI_TEST = 0.10
PROPORSI_VAL = 0.20
NOMINAL_SAH = {"100", "200", "500", "1000"}


def baca(path):
    with open(path, newline="", encoding="utf-8") as f:
        baris = list(csv.DictReader(f))
    if not baris:
        sys.exit("CSV kosong.")
    galat, ids = [], set()
    for i, b in enumerate(baris, start=2):
        if b["id_koin"] in ids:
            galat.append(f"baris {i}: id_koin {b['id_koin']} dobel")
        ids.add(b["id_koin"])
        if b["nominal"] not in NOMINAL_SAH:
            galat.append(f"baris {i}: nominal '{b['nominal']}' tidak sah")
        elif not b["id_koin"].startswith(f"R{b['nominal']}-"):
            galat.append(f"baris {i}: id {b['id_koin']} tidak cocok dengan nominal {b['nominal']}")
        if not b["tahun_cetak"].isdigit():
            galat.append(f"baris {i}: tahun_cetak {b['id_koin']} belum diisi angka")
    if galat:
        sys.exit("Perbaiki CSV dulu:\n  " + "\n  ".join(galat))
    return baris


def pilih_beragam(kandidat, jumlah, rng):
    """Ambil `jumlah` keping, utamakan tahun cetak yang belum terpilih."""
    sisa = kandidat[:]
    rng.shuffle(sisa)
    terpilih, tahun_ada = [], set()
    while len(terpilih) < jumlah:
        baru = next((k for k in sisa if k["tahun_cetak"] not in tahun_ada), sisa[0])
        sisa.remove(baru)
        terpilih.append(baru)
        tahun_ada.add(baru["tahun_cetak"])
    return terpilih


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--ulang", action="store_true",
                    help="izinkan membagi ulang walau kolom split sudah terisi (HANYA jika belum ada foto)")
    args = ap.parse_args()
    path = args.csv
    baris = baca(path)
    if any(b["split"] for b in baris) and not args.ulang:
        sys.exit("Kolom split sudah terisi. Membagi ulang setelah memotret menyebabkan kebocoran data.\n"
                 "Keping baru: isi split-nya manual sebagai 'train'. Jika memang belum ada foto, pakai --ulang.")

    per_nominal = defaultdict(list)
    for b in baris:
        per_nominal[b["nominal"]].append(b)

    rng = random.Random(SEED)
    for nominal in sorted(per_nominal, key=int):
        koin = sorted(per_nominal[nominal], key=lambda b: b["id_koin"])
        n = len(koin)
        if n < 3:
            sys.exit(f"Rp{nominal}: hanya {n} keping, minimal 3 (disarankan >= 10).")
        n_test = max(1, round(n * PROPORSI_TEST))
        n_val = max(1, round(n * PROPORSI_VAL))
        test = pilih_beragam(koin, n_test, rng)
        sisa = [k for k in koin if k not in test]
        val = pilih_beragam(sisa, n_val, rng)
        for k in koin:
            k["split"] = "test" if k in test else "val" if k in val else "train"

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0].keys()))
        w.writeheader()
        w.writerows(baris)

    print(f"Seed {SEED}. Pembagian per keping:\n")
    print(f"{'Nominal':<8}{'Keping':>7}{'train':>7}{'val':>5}{'test':>6}   Tahun di test")
    for nominal in sorted(per_nominal, key=int):
        koin = per_nominal[nominal]
        hit = {s: sum(k["split"] == s for k in koin) for s in ("train", "val", "test")}
        tahun_test = sorted({k["tahun_cetak"] for k in koin if k["split"] == "test"})
        print(f"Rp{nominal:<6}{len(koin):>7}{hit['train']:>7}{hit['val']:>5}{hit['test']:>6}   {', '.join(tahun_test)}")
        if len(koin) < 10:
            print(f"  peringatan: Rp{nominal} di bawah 10 keping, tambah koin bila bisa.")
    print("\nDaftar keping:")
    for s in ("train", "val", "test"):
        print(f"  {s.upper():5}: " + " ".join(k["id_koin"] for k in baris if k["split"] == s))
    print(f"\nKolom split di {path} sudah diisi. Pisahkan fisik koin ke wadah TRAIN/VAL/TEST.")


if __name__ == "__main__":
    main()
