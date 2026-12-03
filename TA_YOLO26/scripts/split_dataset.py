"""
split_dataset.py — Membagi dataset 70/20/10 PER OBJEK FISIK (anti kebocoran data).

Dua mode:

1) Mode RENCANA (dijalankan SEBELUM memotret foto MIX):
       python scripts/split_dataset.py --rencana dataset/catatan_objek.csv
   Mengisi kolom `split` (train/val/test) untuk setiap objek & BG yang masih kosong,
   per kelas dengan rasio 70/20/10 (seed tetap = hasil bisa diulang).

2) Mode SPLIT (dijalankan SETELAH anotasi diekspor):
       python scripts/split_dataset.py --sumber export_roboflow --catatan dataset/catatan_objek.csv \
           --keluar dataset_final --yaml-sumber export_roboflow/data.yaml
   - Mencari semua gambar (rekursif) beserta label .txt-nya.
   - Kode grup diambil dari nama file: teks sebelum "_" pertama (RAM-07_S2_015.jpg -> RAM-07).
   - Split tiap grup diambil dari catatan_objek.csv; grup yang tidak tercatat dibagi otomatis.
   - Jika urutan kelas di --yaml-sumber berbeda dari dataset/data.yaml, ID kelas di-remap otomatis.
   - Menulis dataset_final/{images,labels}/{train,val,test}, data.yaml, dan statistik.
"""
from __future__ import annotations

import argparse
import csv
import random
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    import yaml  # PyYAML ikut terpasang bersama ultralytics
except ImportError:  # pragma: no cover
    sys.exit("PyYAML belum terpasang. Jalankan: pip install pyyaml")

SEED = 42
RASIO = {"train": 0.70, "val": 0.20, "test": 0.10}
EKSTENSI_GAMBAR = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
ROOT = Path(__file__).resolve().parents[1]
YAML_TARGET_DEFAULT = ROOT / "dataset" / "data.yaml"
KELAS_NON_OBJEK = {"campuran", "background"}


# ----------------------------------------------------------------------------- util
def kode_grup(path: Path) -> str:
    """RAM-07_S2_015_jpg.rf.abc.jpg -> 'RAM-07' (huruf besar)."""
    return path.name.split("_", 1)[0].split(".", 1)[0].upper()


def baca_names(yaml_path: Path) -> list[str]:
    data = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8"))
    names = data["names"]
    if isinstance(names, dict):
        return [names[k] for k in sorted(names, key=int)]
    return list(names)


def baca_catatan(csv_path: Path) -> list[dict]:
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def tulis_catatan(csv_path: Path, baris: list[dict]) -> None:
    kolom = list(baris[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kolom)
        w.writeheader()
        w.writerows(baris)


def bagi_jumlah(n: int) -> dict[str, int]:
    """Jumlah anggota tiap split untuk n item; val & test minimal 1 bila n >= 3."""
    n_test = max(1, round(n * RASIO["test"])) if n >= 3 else 0
    n_val = max(1, round(n * RASIO["val"])) if n >= 3 else (1 if n == 2 else 0)
    n_train = n - n_val - n_test
    return {"train": n_train, "val": n_val, "test": n_test}


# ----------------------------------------------------------------------------- mode rencana
def mode_rencana(csv_path: Path) -> None:
    baris = baca_catatan(csv_path)
    rng = random.Random(SEED)
    per_kelas: dict[str, list[dict]] = defaultdict(list)
    for b in baris:
        kelas = b["kelas"].strip().lower()
        if kelas == "campuran":
            continue
        if not b.get("split", "").strip():
            per_kelas[kelas].append(b)

    for kelas, anggota in sorted(per_kelas.items()):
        rng.shuffle(anggota)
        jumlah = bagi_jumlah(len(anggota))
        i = 0
        for split in ("train", "val", "test"):
            for b in anggota[i : i + jumlah[split]]:
                b["split"] = split
            i += jumlah[split]
        print(f"{kelas:12s} {len(anggota):3d} objek -> {jumlah}")

    mix_kosong = [b["grup"] for b in baris if b["kelas"].strip().lower() == "campuran" and not b.get("split", "").strip()]
    tulis_catatan(csv_path, baris)
    print(f"\nKolom 'split' diperbarui di {csv_path}")
    if mix_kosong:
        print("PERHATIAN: isi split untuk grup MIX secara manual (harus sama dengan split objek di dalamnya):",
              ", ".join(mix_kosong))


# ----------------------------------------------------------------------------- mode split
def cari_pasangan(sumber: Path) -> list[tuple[Path, Path | None]]:
    pasangan = []
    for img in sorted(sumber.rglob("*")):
        if img.suffix.lower() not in EKSTENSI_GAMBAR:
            continue
        kandidat = [img.with_suffix(".txt")]
        bagian = list(img.parts)
        if "images" in bagian:
            idx = len(bagian) - 1 - bagian[::-1].index("images")
            bagian[idx] = "labels"
            kandidat.insert(0, Path(*bagian).with_suffix(".txt"))
        label = next((k for k in kandidat if k.exists()), None)
        pasangan.append((img, label))
    return pasangan


def peta_remap(names_sumber: list[str], names_target: list[str]) -> dict[int, int]:
    hilang = [n for n in names_sumber if n not in names_target]
    if hilang:
        sys.exit(f"ERROR: kelas {hilang} di yaml sumber tidak ada di data.yaml target {names_target}")
    return {i: names_target.index(n) for i, n in enumerate(names_sumber)}


def bagi_grup_otomatis(grup_jumlah: dict[str, int]) -> dict[str, str]:
    """Membagi grup tak tercatat berdasarkan jumlah gambar agar mendekati 70/20/10."""
    rng = random.Random(SEED)
    grup = list(grup_jumlah)
    rng.shuffle(grup)
    total = sum(grup_jumlah.values())
    terisi = Counter()
    hasil = {}
    for g in grup:
        # pilih split yang paling "kurang" dibandingkan targetnya
        split = min(RASIO, key=lambda s: terisi[s] / (RASIO[s] * total))
        hasil[g] = split
        terisi[split] += grup_jumlah[g]
    return hasil


def mode_split(args) -> None:
    sumber, keluar = Path(args.sumber), Path(args.keluar)
    names_target = baca_names(Path(args.yaml_target))
    remap = None
    if args.yaml_sumber:
        names_sumber = baca_names(Path(args.yaml_sumber))
        remap = peta_remap(names_sumber, names_target)
        if all(k == v for k, v in remap.items()):
            remap = None
        else:
            print("Remap ID kelas:", {names_sumber[k]: f"{k}->{v}" for k, v in remap.items()})

    pasangan = cari_pasangan(sumber)
    if not pasangan:
        sys.exit(f"ERROR: tidak ada gambar di {sumber}")

    split_grup: dict[str, str] = {}
    if args.catatan:
        for b in baca_catatan(Path(args.catatan)):
            s = b.get("split", "").strip().lower()
            if s:
                if s not in RASIO:
                    sys.exit(f"ERROR: split '{s}' untuk {b['grup']} tidak valid (train/val/test)")
                split_grup[b["grup"].strip().upper()] = s

    jumlah_per_grup = Counter(kode_grup(img) for img, _ in pasangan)
    tak_tercatat = {g: n for g, n in jumlah_per_grup.items() if g not in split_grup}
    if tak_tercatat:
        print(f"PERINGATAN: {len(tak_tercatat)} grup tidak ada di catatan -> dibagi otomatis:",
              ", ".join(sorted(tak_tercatat)[:15]), "..." if len(tak_tercatat) > 15 else "")
        split_grup.update(bagi_grup_otomatis(tak_tercatat))

    if keluar.exists():
        if not args.timpa:
            sys.exit(f"ERROR: {keluar} sudah ada. Tambahkan --timpa untuk menimpa.")
        shutil.rmtree(keluar)
    for s in RASIO:
        (keluar / "images" / s).mkdir(parents=True)
        (keluar / "labels" / s).mkdir(parents=True)

    statistik_img = Counter()
    statistik_inst: dict[str, Counter] = {s: Counter() for s in RASIO}
    tanpa_label = 0
    nama_dipakai: set[str] = set()
    for img, label in pasangan:
        split = split_grup[kode_grup(img)]
        nama = img.stem
        if nama in nama_dipakai:
            sys.exit(f"ERROR: nama file ganda '{nama}'. Pastikan nama file unik.")
        nama_dipakai.add(nama)
        shutil.copy2(img, keluar / "images" / split / f"{nama}{img.suffix.lower()}")
        baris_baru = []
        if label is None:
            tanpa_label += 1
        else:
            for baris in label.read_text(encoding="utf-8").splitlines():
                p = baris.split()
                if len(p) != 5:
                    continue
                cls = int(float(p[0]))
                if remap is not None:
                    cls = remap[cls]
                statistik_inst[split][names_target[cls]] += 1
                baris_baru.append(" ".join([str(cls)] + p[1:]))
        (keluar / "labels" / split / f"{nama}.txt").write_text("\n".join(baris_baru) + ("\n" if baris_baru else ""),
                                                               encoding="utf-8")
        statistik_img[split] += 1

    data_yaml = {
        "path": str(keluar.resolve()),
        "train": "images/train", "val": "images/val", "test": "images/test",
        "names": {i: n for i, n in enumerate(names_target)},
    }
    (keluar / "data.yaml").write_text(yaml.safe_dump(data_yaml, sort_keys=False, allow_unicode=True), encoding="utf-8")

    # ---- laporan
    total = sum(statistik_img.values())
    print("\n=== Jumlah GAMBAR per split ===")
    for s in RASIO:
        print(f"{s:5s}: {statistik_img[s]:5d} ({statistik_img[s] / total:6.1%})   target {RASIO[s]:.0%}")
    print(f"total: {total}   (gambar tanpa file label / background: {tanpa_label})")

    print("\n=== Jumlah INSTANCE (kotak) per kelas per split ===")
    print(f"{'kelas':12s} {'train':>6s} {'val':>6s} {'test':>6s} {'total':>6s}")
    baris_csv = []
    for n in names_target:
        t, v, te = (statistik_inst[s][n] for s in ("train", "val", "test"))
        print(f"{n:12s} {t:6d} {v:6d} {te:6d} {t + v + te:6d}")
        baris_csv.append({"kelas": n, "train": t, "val": v, "test": te, "total": t + v + te})
        if v == 0 or te == 0:
            print(f"  PERINGATAN: kelas '{n}' tidak punya data di val/test -> tambah objek fisik kelas ini.")

    hasil_dir = ROOT / "hasil"
    hasil_dir.mkdir(exist_ok=True)
    with open(hasil_dir / "statistik_split.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kelas", "train", "val", "test", "total"])
        w.writeheader()
        w.writerows(baris_csv)
    with open(hasil_dir / "pembagian_grup.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["grup", "split", "jumlah_gambar"])
        for g in sorted(jumlah_per_grup):
            w.writerow([g, split_grup[g], jumlah_per_grup[g]])
    print(f"\nSelesai -> {keluar}  | statistik: hasil/statistik_split.csv, hasil/pembagian_grup.csv")
    print("Catatan: rasio GAMBAR bisa sedikit menyimpang dari 70/20/10 karena pembagian per objek fisik. "
          "Simpangan ±3% wajar dan dijelaskan di BAB III 3.4.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rencana", metavar="CSV", help="isi kolom split di catatan_objek.csv")
    ap.add_argument("--sumber", help="folder hasil ekspor anotasi (gambar + label)")
    ap.add_argument("--catatan", help="dataset/catatan_objek.csv")
    ap.add_argument("--keluar", default="dataset_final", help="folder output (default: dataset_final)")
    ap.add_argument("--yaml-sumber", help="data.yaml hasil ekspor (untuk remap ID kelas)")
    ap.add_argument("--yaml-target", default=str(YAML_TARGET_DEFAULT), help="data.yaml acuan urutan kelas")
    ap.add_argument("--timpa", action="store_true", help="hapus folder output jika sudah ada")
    args = ap.parse_args()

    if args.rencana:
        mode_rencana(Path(args.rencana))
    elif args.sumber:
        mode_split(args)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
