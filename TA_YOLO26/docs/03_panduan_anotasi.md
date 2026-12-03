# 03 — Panduan Anotasi (Bounding Box)

## 1. Alat yang dipakai: Roboflow (gratis)

| Opsi | Kapan dipakai |
|---|---|
| **Roboflow** (app.roboflow.com, paket *Public* gratis) — **direkomendasikan** | Paling mudah; ada *Label Assist*; dataset otomatis punya tautan publik (memenuhi syarat "tautan sumber dataset"). |
| CVAT (app.cvat.ai, gratis) | Jika tidak mau dataset publik. Ekspor format "YOLO 1.1". |
| X-AnyLabeling / LabelImg (desktop, offline) | Jika internet lambat. Simpan dalam format YOLO. |

## 2. Langkah di Roboflow

1. Buat akun → *Create New Project* → tipe **Object Detection** → nama proyek `hardwarescan`.
2. Buat kelas **persis** seperti ini (huruf kecil, garis bawah): `cpu_cooler, hdd, processor, psu, ram, ssd_m2, ssd_sata, vga`.
3. *Upload* semua foto dari folder `raw/`. Saat ditanya pembagian, pilih **semua ke Train** (pembagian 70/20/10 dilakukan oleh skrip kita, bukan Roboflow).
4. Anotasi semua gambar (aturan di bagian 3).
5. *Generate* versi dataset dengan pengaturan:
   - **Preprocessing:** hanya *Auto-Orient* = ON. *Resize* = **OFF** (YOLO melakukan resize sendiri).
   - **Augmentation:** **NONE** (augmentasi dilakukan saat training oleh YOLO26; jika ditambah di sini, gambar hasil augmentasi bisa bocor ke val/test).
6. *Export* → format **YOLO (TXT) untuk Ultralytics** (nama menu dapat tertulis "YOLOv8", "YOLO11" atau "YOLO26" — formatnya sama) → *Download zip to computer*.
7. Ekstrak zip ke folder `export_roboflow/`. Roboflow menambahkan akhiran pada nama file, mis. `RAM-07_S2_015_jpg.rf.8f3a.jpg` — **tidak masalah**, skrip split tetap membaca kode `RAM-07`.

## 3. Aturan menggambar kotak (wajib konsisten)

| No | Aturan |
|---|---|
| 1 | Kotak **menempel rapat** ke tepi terluar objek yang terlihat. Toleransi celah maksimal ±3 piksel di layar. |
| 2 | Objek tertutup sebagian (oklusi): kotak hanya mencakup **bagian yang terlihat**. Jika yang terlihat < 30% objek → **jangan** dianotasi. |
| 3 | Objek terpotong tepi foto: tetap dianotasi jika ≥ 50% objek ada di dalam foto. |
| 4 | Kabel PSU **tidak** masuk kotak `psu`; kotak hanya badan PSU. |
| 5 | `cpu_cooler` mencakup heatsink + kipas sebagai satu kotak. |
| 6 | `vga` terpasang di motherboard: kotak mencakup kartu dan pelat bracket logamnya. |
| 7 | RAM yang terpasang di slot tetap dianotasi `ram` (kotak hanya modulnya). |
| 8 | Objek yang tidak termasuk 8 kelas (motherboard, kabel, mouse) **tidak** diberi kotak. |
| 9 | Ragu kelas (mis. tidak tahu HDD 2,5" atau SSD)? Cek fisik objek dari kode di `catatan_objek.csv`. Jangan menebak. |
| 10 | Foto `BG-xx` dibiarkan **tanpa** kotak (di Roboflow tandai *Null/Background*). |

## 4. Format label YOLO (untuk dijelaskan di BAB II 2.6)

Satu file `.txt` per gambar, satu baris per objek:

```
<class_id> <x_center> <y_center> <width> <height>
```

Semua nilai koordinat dinormalisasi 0–1 terhadap lebar/tinggi gambar. Contoh `RAM-07_S2_015.txt`:

```
4 0.512 0.430 0.610 0.180
```

Artinya: kelas 4 (`ram`), pusat kotak di 51,2% lebar dan 43,0% tinggi, lebar kotak 61% dan tinggi 18% dari ukuran gambar.

## 5. Kontrol kualitas (QC) anotasi

1. Jalankan validasi:

```bash
python scripts/cek_dataset.py --sumber export_roboflow/train
```

2. Skrip melaporkan: gambar tanpa label, label tanpa gambar, ID kelas di luar 0–7, koordinat di luar 0–1, kotak sangat kecil, jumlah instance per kelas, dan menyimpan 20 contoh gambar bergambar kotak di `hasil/qc_anotasi/`.
3. Buka `hasil/qc_anotasi/` dan periksa secara visual. Perbaiki di Roboflow → ekspor ulang bila ada kesalahan.
4. Periksa ulang 10% gambar acak secara manual dan catat jumlah kesalahan yang ditemukan (angka ini bisa ditulis di BAB III 3.6 sebagai bukti QC).
