# Langkah 2 — Protokol pengambilan data (video, lalu diubah jadi foto)

Semua foto diambil **dengan kamera yang sama dengan yang dipakai saat live** (HP sebagai webcam
lewat DroidCam/Iriun), memakai `scripts/ambil_foto.py`. Alasannya: model diuji di kondisi yang sama
dengan saat ia belajar (tidak ada *domain gap* antara foto HP dan video webcam).

## 1. Peralatan dan susunan

| Hal | Ketetapan |
|---|---|
| Kamera | HP Anda + DroidCam/Iriun, resolusi 1280×720 |
| Posisi kamera | tegak lurus dari atas, tinggi **±30 cm** dari meja (variasi 25 dan 35 cm sebagian kecil) |
| Penyangga | tripod HP / tumpukan buku. Posisi dicatat agar sama saat live |
| Area baca utama | kertas HVS putih A4 |
| Latar tambahan | meja kayu, kain gelap, telapak tangan (±30% foto) untuk ketahanan |
| Cahaya | (1) lampu kamar, (2) dekat jendela siang, (3) lampu + senter HP dari samping |

## 2. Jenis foto dan jumlahnya (untuk 20 keping per nominal)

| Jenis | Isi | Jumlah | Nama file |
|---|---|---|---|
| A. Koin tunggal | 1 keping, sisi angka 3 foto + sisi gambar 3 foto | 6 × 80 keping = **480** | `R500-03_A_01.jpg`, `R500-03_G_02.jpg` |
| B. Campuran | 3–10 keping acak, tidak bertumpuk, sisi acak | **±200** | `MIX-TRAIN-001_X_01.jpg` |
| C. Negatif | tanpa koin / benda mirip (kancing, tutup botol, token, cincin) | **±60** | `NEG-TRAIN-001_X_01.jpg` |

`A` = sisi nominal, `G` = sisi non-nominal (sisi Garuda atau sisi lain; lihat `09_istilah_sisi.md`), `X` = campuran/tidak berlaku.

### Variasi wajib untuk 3 foto tiap sisi (koin tunggal)

| Foto | Posisi di bingkai | Putaran koin | Cahaya |
|---|---|---|---|
| 01 | tengah | tegak | lampu kamar |
| 02 | pinggir/sudut | diputar ±90° | jendela |
| 03 | acak | diputar acak | lampu + senter samping |

### Foto campuran (B): aturan supaya tidak bocor

- Satu foto campuran **hanya berisi keping dari split yang sama**.
  Koin wadah TRAIN untuk `MIX-TRAIN-…`, wadah VAL untuk `MIX-VAL-…`, wadah TEST untuk `MIX-TEST-…`.
- Pembagian jumlah: ±140 TRAIN, ±40 VAL, ±20 TEST.
- Koin tidak bertumpuk, boleh berdekatan/bersentuhan tepi.
- Setiap foto dicatat di `dataset/catatan_campuran.csv` (isi koin dan **total rupiah**): ini kunci jawaban
  untuk mengukur *akurasi total nominal*.

Contoh baris:
```
nama_foto,split,jumlah_koin,isi_koin,total_rp,latar,cahaya,catatan
MIX-TEST-001_X_01.jpg,test,5,"R500-04 R500-11 R100-02 R200-09 R1000-05",2300,kertas,lampu,
```

## 3. Larangan

- Jangan memakai foto dari internet atau dataset orang lain (ketentuan dataset buatan sendiri).
- Jangan mengedit/filter foto. Augmentasi dilakukan saat training, bukan di file asli.
- Jangan memotret ulang keping TEST untuk keperluan apa pun selain data uji.
- Foto blur atau koin terpotong di tepi bingkai: hapus dan ambil ulang.

## 4. Urutan kerja yang disarankan (2 minggu)

| Hari | Pekerjaan |
|---|---|
| 1 | Inventaris, `bagi_koin.py`, pasang tripod, uji `ambil_foto.py` |
| 2–4 | Koin tunggal Rp100 dan Rp200 |
| 5–7 | Koin tunggal Rp500 dan Rp1000 |
| 8–9 | Foto campuran + isi `catatan_campuran.csv` |
| 10 | Foto negatif, cek ulang jumlah dengan `python scripts/cek_jumlah.py` |

---

# CARA UTAMA: rekam video, lalu ubah jadi foto

Bagian di atas menjelaskan variasi yang dibutuhkan. Cara mengerjakannya yang dipakai adalah **video**, bukan jepret satu-satu.

## Aturan satu video

| Jenis | Isi video | Durasi | Nama file video |
|---|---|---|---|
| Koin tunggal sisi angka | **1 keping**, sisi angka menghadap atas | ±15 dtk | `R500-03_A.mp4` |
| Koin tunggal sisi gambar | keping yang sama, dibalik | ±15 dtk | `R500-03_G.mp4` |
| Campuran | 3–10 keping dari **kelompok split yang sama**, sesekali diacak | ±30 dtk | `MIX-TRAIN-001.mp4` |
| Tanpa koin | kertas kosong, kancing, tutup botol | ±15 dtk | `NEG-TRAIN-001.mp4` |

**Satu video = satu keping** untuk koin tunggal. Nama video memuat ID keping, jadi program tahu
keping itu masuk train, val, atau test. Itu mencegah kebocoran data.

## Yang dilakukan selama merekam (koin tunggal)

Kamera diam di tripod, tangan menggeser koin perlahan:
1. Geser dari tengah ke pinggir kiri, kanan, atas, bawah.
2. Putar koin di tempat (±360°).
3. Ganti cahaya antar video (lampu kamar, dekat jendela, lampu + senter samping).

**Jangan:**
- menumpuk koin atau menutup koin dengan benda atau tangan. Itu di luar cakupan (koin bertumpuk tidak dibaca), dan labelnya jadi ambigu;
- menggerakkan koin cepat-cepat sampai buram (frame buram dibuang otomatis, tapi rekaman jadi sia-sia);
- membiarkan jari ikut masuk bingkai terlalu lama.

## Mengubah video jadi foto

```bash
pip install opencv-python
python scripts/video_ke_foto.py --video-folder video/
```

- Program (OpenCV) membaca video frame demi frame dan menyimpan **1 foto tiap 1,5 detik** (ubah dengan `--tiap`).
- Maksimal 30 foto per video (`--maks`).
- Frame buram dibuang otomatis (`--min-tajam`, naikkan bila masih lolos).
- Foto masuk ke `dataset/mentah/<ID>/` dengan nama `R500-03_A_01.jpg`, dan penomoran dilanjutkan, tidak menimpa.
- **Jangan menjalankan perintah yang sama dua kali untuk video yang sama**, nanti fotonya dobel.

Hasil dengan 10 keping per nominal (40 keping): 80 video koin tunggal × ±8 foto ≈ 640 foto, ditambah campuran dan negatif.
`scripts/ambil_foto.py` tetap tersedia bila sesekali ingin memotret langsung.

## Catatan untuk laporan (BAB III)

"Dataset dikumpulkan sendiri dengan merekam video koin menggunakan kamera HP pada tinggi ±30 cm, kemudian diekstrak
menjadi citra satu frame tiap 1,5 detik menggunakan OpenCV. Frame buram dieliminasi berdasarkan varians Laplacian.
Pembagian data dilakukan per keping koin fisik sebelum perekaman."
