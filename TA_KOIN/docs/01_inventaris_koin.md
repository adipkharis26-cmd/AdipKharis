# Langkah 1 — Inventaris koin (dikerjakan sebelum memotret)

Tujuan: setiap keping koin punya **ID tetap**, tercatat **tahun cetak** dan kondisinya,
dan sudah ditentukan masuk **train, val, atau test** *sebelum* difoto.
Ini mencegah kebocoran data (keping yang sama muncul di training dan di pengujian),
yang merupakan celah paling mudah ditemukan penguji.

## 1. Target jumlah keping

| Nominal | Target ideal | Minimum yang masih layak | Pembagian per keping (20 keping) |
|---|---|---|---|
| Rp100  | 20–25 | 10 | 14 train / 4 val / 2 test |
| Rp200  | 20–25 | 10 | 14 / 4 / 2 |
| Rp500  | 20–25 | 10 | 14 / 4 / 2 |
| Rp1000 | 20–25 | 10 | 14 / 4 / 2 |

- Usahakan jumlah keping **sama** antar nominal supaya kelas seimbang.
- Di bawah 10 keping per nominal, data uji hanya berisi 1 keping, sehingga hasilnya lemah. Tambah koin dulu
  (tukar di warung, minimarket, atau pinjam dari keluarga dan teman. Pinjaman tetap dicatat, cukup difoto lalu dikembalikan).
- Variasi tahun cetak justru **bagus**: catat semuanya, jangan dibuang.

## 2. Cara memberi ID tanpa merusak foto

Format ID: `R<nominal>-<nomor 2 digit>` → `R100-01`, `R200-07`, `R500-12`, `R1000-03`.

**Jangan menempel stiker atau menulis di koin**, karena tanda itu ikut terfoto dan model bisa belajar dari tanda tersebut.
Simpan tiap keping di wadah berlabel:
- kantong plastik klip kecil yang ditulisi ID, atau
- wadah telur/organizer yang tiap lubangnya diberi label ID.

## 3. Isi `dataset/catatan_koin.csv`

Satu baris per keping. Contoh:

```
id_koin,nominal,tahun_cetak,warna_bahan,kondisi,split,catatan
R100-01,100,2016,perak,baik,,
R100-02,100,1999,perak,kusam,,
R500-01,500,2003,kuning,aus,,
R1000-01,1000,2010,perak,baik,,
R1000-02,1000,2000,dua warna,baik,,bimetal
```

| Kolom | Isi | Aturan |
|---|---|---|
| `id_koin` | ID wadah | unik, tidak boleh dobel |
| `nominal` | 100 / 200 / 500 / 1000 | angka saja |
| `tahun_cetak` | angka tahun di koin | **dibaca dari koin**, bukan ditebak |
| `warna_bahan` | perak / kuning / dua warna | warna yang terlihat mata |
| `kondisi` | baik / kusam / aus | aus = angka atau gambar mulai tidak jelas |
| `split` | **biarkan kosong** | diisi otomatis oleh `scripts/bagi_koin.py` |
| `catatan` | bebas | misal "pinjaman", "ada goresan" |

## 4. Tentukan split dengan skrip (bukan dipilih manual)

```bash
python scripts/bagi_koin.py dataset/catatan_koin.csv
```

Skrip membagi **per keping, per nominal**, dengan seed tetap 42 (bisa diulang hasilnya), dan
mengusahakan keping **test** dan **val** punya tahun cetak yang berbeda-beda.
Kolom `split` terisi, lalu skrip mencetak ringkasan untuk lampiran laporan.

Alasan untuk penguji: pembagian dilakukan **sebelum memotret dan secara acak berseed**, jadi
tidak ada pemilihan keping uji yang "mudah".

Setelah split terisi, **pisahkan fisik koin** ke tiga wadah: TRAIN, VAL, TEST.
Keping TEST tidak boleh dipakai untuk foto training mana pun, termasuk foto campuran.
