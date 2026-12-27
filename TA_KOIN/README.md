# TA — Penghitung Koin Rupiah Real-Time dengan YOLOv13-S

**Judul:** Pengembangan Aplikasi Pengenalan Nominal dan Penghitung Total Uang Logam Rupiah Secara Real-Time Menggunakan YOLOv13

| Keputusan | Nilai |
|---|---|
| Model | **YOLOv13-S** (small), karya iMoonLab (bukan rilis Ultralytics) |
| Kelas | 5: `rp100`, `rp1000`, `rp200`, `rp500`, `sisi_garuda` (urutan tetap). `sisi_garuda` = sisi Garuda Rp100/200/500 yang tidak bisa dibedakan nominalnya; tidak dijumlahkan, aplikasi meminta koin dibalik |
| Cakupan | Rp100, Rp200, Rp500, Rp1000; desain koin beredar sejak 1999 (Tahun Emisi, bukan angka tahun di koin), milik peneliti |
| Output utama | kamera langsung (HP sebagai webcam), cadangan mode foto |
| Pembagian data | 70/20/10 **per keping fisik**, per nominal, seed 42 |
| Eksperimen | E1 bawaan 640 · E2 + augmentasi rotasi/flip · E3 ukuran citra 960 |

## Urutan kerja tahap data

| Langkah | Dokumen | Perintah | Hasil |
|---|---|---|---|
| 1. Inventaris koin | `docs/01_inventaris_koin.md` | isi `dataset/catatan_koin.csv` | tiap keping punya ID dan tahun |
| 2. Bagi keping | idem | `python scripts/bagi_koin.py dataset/catatan_koin.csv` | kolom `split` terisi |
| 3. Pasang kamera | `docs/02_protokol_foto.md` | `pip install opencv-python` | tinggi ±30 cm, kertas putih |
| 4. Merekam video | idem (bagian *Cara utama*) | HP merekam, nama video `R500-03_A.mp4` | folder `video/` |
| 4b. Video jadi foto | idem | `python scripts/video_ke_foto.py --video-folder video/` | `dataset/mentah/<ID>/...jpg` |
| 5. Cek kelengkapan | idem | `python scripts/cek_jumlah.py` | daftar foto yang kurang |
| 6. Anotasi | `docs/03_aturan_anotasi.md` | Roboflow, ekspor YOLO | label `.txt` |

Semua perintah dijalankan dari folder `TA_KOIN/`.
Training (Colab), aplikasi live, dan evaluasi disusun setelah anotasi selesai, dengan
memakai ulang pipeline TA_YOLO26 (sudah dihapus, ada di riwayat git) yang disesuaikan ke 5 kelas koin dan ke YOLOv13 (instalasi dari repo iMoonLab/yolov13, belum diuji di Colab).
