# Peta pekerjaan dan posisi saat ini (2026-12-11)

Status: SELESAI, SEBAGIAN, BELUM. "Terverifikasi" berarti sudah saya uji atau periksa di sesi ini.

## A. Perencanaan
| No | Pekerjaan | Status |
|---|---|---|
| A1 | Judul, 5 kelas (4 nominal + `sisi_garuda`), cakupan, split 70/20/10 per koin, seed 42 | SELESAI |
| A2 | Model: YOLOv13-S (diganti dari YOLO26s) | SELESAI. Risiko ketentuan E.2 menunggu jawaban dosen |
| A3 | Celah sisi Garuda (revisi dosen): batasan masalah + kelas `sisi_garuda` + aplikasi minta koin dibalik | SEBAGIAN. Draf selesai (`04_draft_batasan_masalah.md`). Menunggu konfirmasi dosen |
| A4 | Cakupan berdasar desain sejak 1999; koin Rp500 kuning (dicabut BI) dikeluarkan (pilihan A) | SELESAI. Verifikasi Tahun Emisi ke situs BI masih perlu |

## B. Dataset
| No | Pekerjaan | Status |
|---|---|---|
| B1 | Koin: 19 (Rp100: 5, Rp200: 2, Rp500: 6, Rp1000: 6) | SELESAI. Rp200 hanya 2 koin (keputusan 2026-12-12), dicatat sebagai keterbatasan BAB V |
| B2 | ID, tahun cetak, bagi per koin | SEBAGIAN. Rp100, Rp500, Rp1000 selesai. Rp200 menunggu 3 koin |
| B3 | Folder Drive: 44 folder video | SELESAI (kosong) |
| B4 | Rekam video 2 per koin, 45-60 detik, 15 cm | BELUM. Video R100-01 belum diunggah |
| B5 | Video ke foto, `--jumlah 8` | Skrip SELESAI dan teruji. Belum dijalankan pada video koin |
| B6 | Video campuran (3-10 koin satu bingkai) | BELUM |
| B7 | Anotasi di Roboflow, ekspor YOLO | BELUM |

## C. Model
| No | Pekerjaan | Status |
|---|---|---|
| C1 | Uji instalasi YOLOv13 | SEBAGIAN. CPU di sesi ini berhasil (+ perbaikan NumPy). Colab T4 belum |
| C2 | Training E1 bawaan 640, E2 + augmentasi, E3 citra 960, E4 + data sintetis banyak-koin | E1 sampai E3 selesai. Uji nyata pertama gagal pada latar gelap dan banyak koin, jadi E4 ditambahkan (notebook siap, diuji dengan data tiruan di CPU). E4 menunggu dijalankan di Colab T4 |
| C3 | Evaluasi: precision, recall, F1, mAP, confusion matrix, per sisi | BELUM |

## D. Aplikasi
| No | Pekerjaan | Status |
|---|---|---|
| D1 | Aplikasi kamera langsung (HP sebagai webcam) + total rupiah | Kode siap (`app/app_koin.py`, panduan `app/README.md`). Diuji dengan model tiruan di CPU; BELUM dicoba dengan model asli, kamera, atau HP |
| D2 | Mode foto cadangan | Ada (`--gambar`), diuji dengan model tiruan |
| D3 | Ukur FPS | Alat ukur ada (`--tanpa-jendela`), BELUM diukur di laptop presentasi |

## E. Pengujian
| No | Pekerjaan | Status |
|---|---|---|
| E1 | Uji gambar (data TEST) | BELUM |
| E2 | Uji video | BELUM |
| E3 | Uji real-time | BELUM |

## F. Laporan
| No | Pekerjaan | Status |
|---|---|---|
| F1 | Sampul, daftar isi, format | SELESAI (isi nama, NIM, kampus) |
| F2 | BAB I | SELESAI (draf). Alasan memilih YOLOv13 harus Anda isi |
| F3 | BAB II: 2.1 tabel penelitian terdahulu | SEBAGIAN. Isi hasil tiap jurnal dari naskah asli |
| F4 | BAB II: 2.2 sampai 2.8 | BELUM |
| F5 | BAB III | BELUM |
| F6 | BAB IV dan V | BELUM (menunggu hasil) |
| F7 | Daftar pustaka: 18 sumber, semua 2021-2026 | SEBAGIAN. Beberapa penulis, DOI, dan halaman perlu dilengkapi |

## G. Penyerahan
| No | Pekerjaan | Status |
|---|---|---|
| G1 | Laporan Word dan PDF | BELUM |
| G2 | Kode di GitHub | SEBAGIAN (skrip, dokumen, notebook sudah di branch) |
| G3 | Dataset di Drive (tautan) | BELUM |
| G4 | Model hasil training | BELUM |
| G5 | Screenshot aplikasi dan video demo. PENGINGAT: di akhir, minta peneliti buat video proses (alur kerja dari rekam sampai aplikasi jalan) | BELUM |
| G6 | PPT presentasi | SEBAGIAN. Draf ada di Google Slides, masih menyebut YOLO26 |
