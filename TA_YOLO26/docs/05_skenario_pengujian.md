# 05 — Skenario Pengujian (BAB III 3.10 & BAB IV 4.5–4.7)

Semua pengujian memakai **model final** (`app/models/best.pt`), confidence 0,40, IoU 0,70, imgsz 640 — kecuali skenario yang memang mengubah parameter. Objek uji **hanya** objek ber-split `test` (lihat `catatan_objek.csv`) agar sesuai ketentuan E.5.

## 1. Pengujian Metrik (otomatis)

| Kode | Pengujian | Cara | Kriteria lulus |
|---|---|---|---|
| M-01 | Metrik pada data test | Notebook Langkah 7 atau `scripts/evaluasi_test.py` | mAP@0,5 ≥ 0,80 (target) |
| M-02 | Confusion matrix | Output M-01 | Dianalisis di BAB IV 4.8 |
| M-03 | FPS GPU T4 | Notebook Langkah 8 | ≥ 25 FPS |
| M-04 | FPS laptop CPU | `scripts/benchmark_fps.py --device cpu` | ≥ 10 FPS (imgsz 640) atau tulis angka aktual |

> Target adalah target, bukan syarat lulus TA. Bila tidak tercapai, laporkan angka sebenarnya dan analisis penyebabnya — itu justru nilai plus di pembahasan.

## 2. Pengujian Gambar (fungsional, BAB IV 4.5)

Isi kolom "Hasil" dengan angka; "Status" = Lulus/Tidak.

| Kode | Skenario | Input | Jumlah objek sebenarnya | Terdeteksi benar | Salah kelas | Terlewat (FN) | Deteksi palsu (FP) | Status |
|---|---|---|---|---|---|---|---|---|
| G-01 | Satu objek, cahaya normal | 1 foto/kelas (8 foto) | 8 | | | | | |
| G-02 | Banyak objek beda kelas | 5 foto MIX | | | | | | |
| G-03 | Objek sejenis berdempetan (mis. 4 RAM) | 3 foto | | | | | | |
| G-04 | Cahaya redup | 5 foto | | | | | | |
| G-05 | Cahaya silau/kontras tinggi | 5 foto | | | | | | |
| G-06 | Oklusi ±30% | 5 foto | | | | | | |
| G-07 | Jarak jauh (objek < 10% frame) | 5 foto | | | | | | |
| G-08 | Latar baru (belum pernah ada di dataset) | 5 foto | | | | | | |
| G-09 | Gambar tanpa komponen (background) | 5 foto | 0 | – | – | – | | |
| G-10 | Unggah banyak gambar sekaligus + ekspor Excel | 10 foto | | | | | | |

Rumus akurasi skenario = Terdeteksi benar / Jumlah objek sebenarnya.

## 3. Pengujian Video (BAB IV 4.6)

| Kode | Skenario | Durasi | Objek sebenarnya per kelas | Objek unik (tracking) | Maks. bersamaan | FPS proses | Status |
|---|---|---|---|---|---|---|---|
| V-01 | Kamera diam, 4 objek | 20 s | | | | | |
| V-02 | Kamera bergerak pelan menyapu meja | 30 s | | | | | |
| V-03 | Objek dimasukkan satu per satu | 30 s | | | | | |
| V-04 | Cahaya berubah (lampu dimatikan sebagian) | 20 s | | | | | |
| V-05 | Video beresolusi 720p vs 1080p | 20 s | | | | | |

## 4. Pengujian Real-Time Webcam (BAB IV 4.7)

| Kode | Skenario | Perangkat | imgsz | FPS rata-rata | Deteksi stabil? (Ya/Tidak) | Status |
|---|---|---|---|---|---|---|
| R-01 | Objek dipegang di depan kamera | Laptop CPU `[ISI]` | 640 | | | |
| R-02 | Sama, imgsz diperkecil | Laptop CPU | 416 | | | |
| R-03 | Objek diputar perlahan | Laptop CPU | 640 | | | |
| R-04 | 3 objek sekaligus | Laptop CPU | 640 | | | |

## 5. Pengujian Black-Box Antarmuka

| Kode | Fitur | Langkah | Hasil yang diharapkan | Status |
|---|---|---|---|---|
| B-01 | Ganti confidence | Geser slider 0,40 → 0,80 | Jumlah deteksi berkurang | |
| B-02 | Filter kelas | Pilih "RAM" saja | Hanya RAM yang ditandai | |
| B-03 | Unduh gambar hasil | Klik "Unduh gambar hasil" | File PNG berkotak terunduh | |
| B-04 | Ekspor Excel | Klik "Unduh Excel" | File berisi sheet Rekap & Detail | |
| B-05 | Riwayat | Buka tab Riwayat | Pemindaian sebelumnya tampil | |
| B-06 | Hapus riwayat | Klik hapus | Tabel kosong | |
| B-07 | File bukan gambar | Unggah file rusak | Muncul pesan error, aplikasi tidak crash | |
| B-08 | Kamera tidak tersedia | Matikan/cabut webcam lalu mulai | Muncul pesan "Kamera tidak bisa dibuka" | |

## 6. Bukti pengujian (ketentuan E.6)
Simpan untuk setiap kode uji: screenshot (nama file = kode uji, mis. `G-04.png`) di `hasil/bukti_uji/`, dan rekam layar video demo 3–5 menit yang memperlihatkan mode gambar, video, real-time, ekspor, dan riwayat.
