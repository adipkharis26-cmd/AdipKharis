"""
Ambil teks Arab + terjemahan Kemenag + Tafsir Kemenag langsung dari dataset,
supaya kutipan ayat di naskah TIDAK PERNAH diketik manual / dikarang.

Sumber data: https://github.com/rioastamal/quran-json
(teks & terjemahan dari Aplikasi Quran Kementerian Agama RI)

Pemakaian:
    python konten/tools/ambil_ayat.py 68:17-33
    python konten/tools/ambil_ayat.py 7:163-165 --tafsir
    python konten/tools/ambil_ayat.py 68:17-33 --out konten/episode_01_pemilik_kebun/ayat_68_17-33.md

Tetap cocokkan hasil akhir dengan mushaf / Quran Kemenag resmi
(https://quran.kemenag.go.id) sebelum publish.
"""

import argparse
import json
import sys
import urllib.request

URL = "https://raw.githubusercontent.com/rioastamal/quran-json/master/surah/{n}.json"


def ambil_surah(nomor: int) -> dict:
    with urllib.request.urlopen(URL.format(n=nomor), timeout=30) as r:
        return json.load(r)[str(nomor)]


def parse_ref(ref: str):
    surah, _, ayat = ref.partition(":")
    awal, _, akhir = ayat.partition("-")
    return int(surah), int(awal), int(akhir or awal)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("ref", help="contoh 68:17-33")
    p.add_argument("--tafsir", action="store_true", help="sertakan Tafsir Kemenag")
    p.add_argument("--out", help="simpan ke file markdown")
    a = p.parse_args()

    no, awal, akhir = parse_ref(a.ref)
    s = ambil_surah(no)
    total = int(s["number_of_ayah"])
    if not (1 <= awal <= akhir <= total):
        sys.exit(f"Ayat di luar jangkauan: {s['name_latin']} hanya {total} ayat.")

    teks, terj = s["text"], s["translations"]["id"]["text"]
    tafsir = s["tafsir"]["id"]["kemenag"]["text"]

    baris = [
        f"# QS {s['name_latin']} ({no}): {awal}-{akhir}",
        "",
        "Sumber: teks & terjemahan Kemenag RI via github.com/rioastamal/quran-json "
        "— cek ulang di quran.kemenag.go.id sebelum publish.",
        "",
    ]
    tafsir_sebelumnya = None
    for i in range(awal, akhir + 1):
        k = str(i)
        baris += [f"## Ayat {i}", "", teks[k].strip(), "", f"> {terj[k].strip()}", ""]
        # Tafsir Kemenag sering membahas beberapa ayat sekaligus; jangan diulang.
        if a.tafsir and tafsir[k] != tafsir_sebelumnya:
            baris += ["**Tafsir Kemenag:**", "", tafsir[k].strip(), ""]
            tafsir_sebelumnya = tafsir[k]

    hasil = "\n".join(baris)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(hasil + "\n")
        print(f"Tersimpan: {a.out}")
    else:
        print(hasil)


if __name__ == "__main__":
    main()
