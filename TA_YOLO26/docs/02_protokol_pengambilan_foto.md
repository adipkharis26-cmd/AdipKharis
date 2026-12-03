# 02 — Protokol Pengambilan Foto (Dataset Buatan Sendiri)

Tujuan dokumen ini: semua foto diambil dengan aturan yang sama, sehingga dataset dapat dipertanggungjawabkan dan bisa dijelaskan di BAB III 3.3.

## 1. Peralatan

| Alat | Ketentuan |
|---|---|
| Kamera | HP apa saja, kamera belakang, resolusi minimal 12 MP. **Matikan** mode beauty/portrait/AI scene. |
| Format | JPG. Rasio 4:3 (bawaan HP). Jangan pakai zoom digital. |
| Latar (alas) | Minimal 5 jenis: meja kayu, meja putih, keramik, karpet/kain, matras antistatis/kardus. |
| Lokasi | Minimal 3 lokasi: lab kampus, rumah, toko/teman. |

## 2. Penamaan objek fisik (WAJIB, ini kunci pembagian data)

Setiap **unit fisik** diberi kode `KODEKELAS-NN`:

| Kelas | Kode | Contoh |
|---|---|---|
| ram | `RAM` | `RAM-01`, `RAM-02` … |
| processor | `CPU` | `CPU-01` |
| hdd | `HDD` | `HDD-01` |
| ssd_sata | `SSD` | `SSD-01` |
| ssd_m2 | `M2` | `M2-01` |
| vga | `VGA` | `VGA-01` |
| psu | `PSU` | `PSU-01` |
| cpu_cooler | `FAN` | `FAN-01` |
| Foto campuran (≥ 2 objek) | `MIX` | `MIX-01` (satu kode = satu susunan/adegan) |
| Foto latar tanpa objek | `BG` | `BG-01` |

Catat setiap kode di `dataset/catatan_objek.csv` (merek/tipe, warna, lokasi foto). Tempel kertas kecil/selotip berkode di objek **di sisi yang tidak terfoto** agar tidak tertukar.

## 3. Penamaan file foto

Format: `GRUP_SESI_NNN.jpg`

- `GRUP` = kode objek (`RAM-07`) atau kode adegan (`MIX-03`) atau `BG-02`.
- `SESI` = `S1`, `S2`, … (satu sesi = satu lokasi + satu hari).
- `NNN` = nomor urut 3 digit.

Contoh: `RAM-07_S2_015.jpg`, `MIX-03_S4_002.jpg`.

Mengganti nama massal: Windows → pilih semua file, F2 (lalu sesuaikan); atau gunakan aplikasi gratis *Advanced Renamer* / *Bulk Rename Utility*.

## 4. Variasi per objek tunggal (12 foto per objek per sesi)

Ambil **12 foto** untuk setiap objek dalam satu sesi, sesuai matriks berikut (centang di kertas saat memotret):

| No | Sudut kamera | Jarak | Keterangan |
|---|---|---|---|
| 1–3 | Tegak lurus dari atas (90°) | dekat (objek ±60% frame), sedang (±30%), jauh (±10%) | |
| 4–6 | Miring 45° | dekat, sedang, jauh | |
| 7–8 | Dari samping (±15°) | dekat, sedang | |
| 9 | Objek diputar 90° | sedang | |
| 10 | Sebagian tertutup tangan/benda lain (±30% tertutup) | sedang | Melatih oklusi |
| 11 | Cahaya redup (lampu ruangan saja, tanpa flash) | sedang | |
| 12 | Cahaya keras/silau (dekat jendela atau senter) | sedang | |

Setiap objek difoto minimal di **2 sesi** (lokasi & latar berbeda) → minimal 24 foto per objek.

## 5. Foto campuran (MIX) — penting untuk aplikasi inventaris

- Susun 2–6 objek dari kelas berbeda dalam satu foto, ambil 5–8 foto per susunan dengan sudut berbeda.
- **Aturan anti-kebocoran:** dalam satu susunan `MIX`, gunakan hanya objek yang **berada di split yang sama** (lihat kolom `split` pada `catatan_objek.csv`). Jalankan dulu:

```bash
python scripts/split_dataset.py --rencana dataset/catatan_objek.csv
```

Perintah itu mengisi kolom `split` untuk setiap objek (70/20/10 per kelas). Setelah itu baru susun foto MIX sesuai split-nya, dan tulis baris `MIX-xx` di CSV dengan split yang sama.

## 6. Foto latar (BG)

60–100 foto meja/latar **tanpa** komponen target (boleh ada mouse, kabel, buku). Tujuannya menurunkan deteksi palsu (*false positive*).

## 7. Video untuk pengujian (BAB IV 4.6)

Rekam **minimal 5 video** berdurasi 20–40 detik (1080p, 30 fps) **hanya memakai objek ber-split `test`**, misalnya: kamera bergerak pelan melintasi meja berisi 4–6 komponen. Video ini **tidak** diekstrak untuk training.

Untuk menambah data training dari video (opsional), rekam video objek split `train` lalu jalankan:

```bash
python scripts/ekstrak_frame.py --video RAM-07_S3.mp4 --keluar raw/ --setiap 15
```

(mengambil 1 frame tiap 15 frame dan memberi nama otomatis `RAM-07_S3_NNN.jpg`). Batasi maksimal 30% total dataset berasal dari frame video karena frame berurutan sangat mirip.

## 8. Checklist sebelum lanjut ke anotasi

- [ ] Total foto ≥ 1.200
- [ ] Setiap kelas ≥ 10 objek fisik (atau batasan dicatat)
- [ ] Semua nama file mengikuti format `GRUP_SESI_NNN.jpg`
- [ ] `catatan_objek.csv` lengkap, kolom `split` terisi
- [ ] Foto buram parah/goyang sudah dihapus
- [ ] Backup ke Google Drive
