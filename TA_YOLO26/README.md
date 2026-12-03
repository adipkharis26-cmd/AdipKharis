# HardwareScan — Deteksi & Inventarisasi Komponen Perangkat Keras Komputer dengan YOLO26

> **Judul Tugas Akhir (rekomendasi):**
> *Sistem Deteksi dan Inventarisasi Otomatis Komponen Perangkat Keras Komputer Menggunakan Algoritma YOLO26 Berbasis Aplikasi Web Streamlit*

Proyek ini adalah kerangka lengkap Tugas Akhir sesuai dokumen tugas "Pengembangan Aplikasi Deteksi Objek Berbasis AI Menggunakan YOLO Terbaru". Semua langkah ditulis berurutan, dengan angka dan aturan yang pasti supaya tidak ada yang ambigu.

---

## 0. Keputusan teknis (sudah ditetapkan, tidak perlu dipilih lagi)

| Hal | Keputusan | Alasan |
|---|---|---|
| Versi YOLO | **YOLO26** (Ultralytics, rilis Januari 2026) | Versi terbaru yang **sudah dirilis** dan bisa diunduh. YOLO27 baru *diumumkan*, belum dirilis → dilarang oleh Ketentuan Khusus E.2. |
| Catatan "YOLOv15 ke atas" | Tidak ada "YOLOv15". Penomoran Ultralytics melompat dari YOLO11 → **YOLO26** (nomor = tahun rilis). YOLO26 ≥ 15, jadi syarat terpenuhi. | Jelaskan ini di BAB II 2.5 agar dosen tidak salah paham. |
| Lisensi | AGPL-3.0 (gratis untuk akademik/open source) | Syarat "lisensi penggunaan yang sesuai". Cantumkan di laporan. |
| Ukuran model utama | **YOLO26s** (small) | Seimbang akurasi–kecepatan, muat di GPU T4 Colab gratis. YOLO26n dipakai sebagai pembanding. |
| Tempat training | Google Colab **free tier**, GPU **T4** | Sesuai dokumen tugas. |
| Antarmuka | **Streamlit** | Lebih cepat dibuat daripada Flask, cocok untuk demo. |
| Dataset | **Dibuat sendiri** (foto HP) — 8 kelas komponen hardware | Lihat `docs/01_rekomendasi_judul_dan_dataset.md`. |
| Pembagian data | Train 70% / Val 20% / Test 10%, **dibagi per objek fisik** | Sesuai BAB III 3.4 + mencegah kebocoran data (Ketentuan E.5). |

---

## 0b. Buka langsung di Google Colab (klik)

| Notebook | Untuk apa | Butuh dataset sendiri? |
|---|---|---|
| [Coba Cepat — foto, kamera, video](https://colab.research.google.com/github/adipkharis26-cmd/AdipKharis/blob/claude/jolly-wozniak-b2qj60/TA_YOLO26/notebooks/TA_YOLO26_Coba_Cepat_Colab.ipynb) | Mencoba YOLO26 sekarang (model bawaan COCO) | Tidak |
| [Training HardwareScan](https://colab.research.google.com/github/adipkharis26-cmd/AdipKharis/blob/claude/jolly-wozniak-b2qj60/TA_YOLO26/notebooks/TA_YOLO26_Training_Colab.ipynb) | Melatih model 8 kelas komponen hardware | Ya (`dataset.zip` di Drive) |

Setelah terbuka: **File → Save a copy in Drive** agar perubahan tersimpan, lalu **Runtime → Change runtime type → T4 GPU**.

---

## 1. Struktur folder

```
TA_YOLO26/
├── README.md                         ← panduan utama (file ini)
├── docs/
│   ├── 01_rekomendasi_judul_dan_dataset.md   ← judul, kelas, alternatif topik
│   ├── 02_protokol_pengambilan_foto.md       ← cara memotret (angka pasti)
│   ├── 03_panduan_anotasi.md                 ← aturan menggambar bounding box
│   ├── 04_kerangka_isi_laporan.md            ← isi tiap BAB I–V
│   ├── 05_skenario_pengujian.md              ← tabel uji gambar/video/real-time
│   └── 06_jadwal_dan_checklist.md            ← timeline 10 minggu + checklist kumpul
├── dataset/
│   ├── data.yaml                     ← konfigurasi kelas YOLO
│   └── catatan_objek.csv             ← log objek fisik (template)
├── scripts/
│   ├── ekstrak_frame.py              ← video → gambar
│   ├── cek_dataset.py                ← validasi label + statistik per kelas
│   ├── split_dataset.py              ← bagi 70/20/10 per objek fisik
│   ├── evaluasi_test.py              ← Precision/Recall/F1/mAP pada data TEST
│   └── benchmark_fps.py              ← ukur FPS
├── notebooks/
│   ├── TA_YOLO26_Coba_Cepat_Colab.ipynb ← coba foto/kamera/video tanpa dataset
│   └── TA_YOLO26_Training_Colab.ipynb ← training di Google Colab
├── app/
│   ├── app.py                        ← aplikasi Streamlit HardwareScan
│   ├── detector.py                   ← modul deteksi (dipakai app)
│   ├── requirements.txt
│   └── models/                       ← taruh best.pt di sini
├── laporan/
│   ├── buat_template_laporan.py      ← generator template Word
│   └── Template_Laporan_TA.docx      ← template Word sesuai format (A4, TNR 12, 1,5, 4-4-3-3)
└── hasil/                            ← simpan grafik, confusion matrix, tabel uji
```

---

## 2. Alur kerja dari nol sampai selesai (ikuti urutannya)

| No | Tahap | Output yang harus ada | Dokumen panduan |
|---|---|---|---|
| 1 | Tetapkan judul & 8 kelas | Judul disetujui dosen | `docs/01` |
| 2 | Kumpulkan foto (≥ 1.200 gambar) | Folder `raw/` + `catatan_objek.csv` | `docs/02` |
| 3 | Anotasi bounding box | File `.txt` YOLO per gambar | `docs/03` |
| 4 | Validasi dataset | Laporan `cek_dataset.py` tanpa error | `scripts/cek_dataset.py` |
| 5 | Split 70/20/10 | Folder `images/{train,val,test}` + `labels/...` | `scripts/split_dataset.py` |
| 6 | Zip & upload ke Google Drive | `MyDrive/TA_YOLO26/dataset.zip` | Notebook sel 1–3 |
| 7 | Training 3 eksperimen di Colab | `best.pt` + grafik per eksperimen | Notebook sel 4–7 |
| 8 | Evaluasi di data TEST | Tabel P/R/F1/mAP + confusion matrix | `scripts/evaluasi_test.py` |
| 9 | Ukur FPS | Tabel kecepatan | `scripts/benchmark_fps.py` |
| 10 | Bangun & uji aplikasi | Screenshot + video demo | `app/`, `docs/05` |
| 11 | Tulis laporan | Word + PDF | `laporan/`, `docs/04` |
| 12 | Unggah ke GitHub & kumpulkan | Link repo, dataset, model | `docs/06` |

---

## 3. Menjalankan di laptop (aplikasi)

Prasyarat: Python 3.10–3.12, VS Code.

```bash
cd TA_YOLO26/app
```

```bash
python -m venv .venv
```

Windows: `.venv\Scripts\activate` — Linux/Mac: `source .venv/bin/activate`

```bash
pip install -r requirements.txt
```

Salin `best.pt` hasil training (dari Google Drive) ke `app/models/best.pt`, lalu:

```bash
streamlit run app.py
```

Browser terbuka di `http://localhost:8501`. Jika `best.pt` belum ada, aplikasi otomatis memakai `yolo26n.pt` (model COCO) supaya tampilan bisa dicoba — **tetapi untuk laporan wajib pakai model hasil training sendiri.**

---

## 4. Fitur aplikasi (yang membuat ini bukan "sekadar menjalankan YOLO")

1. **Deteksi 3 mode**: unggah gambar (bisa banyak sekaligus), unggah video, kamera real-time (webcam laptop).
2. **Inventarisasi otomatis**: menghitung jumlah tiap komponen per gambar/video dan total.
3. **Ekspor laporan inventaris** ke CSV dan Excel (nama file, kelas, confidence, koordinat, waktu).
4. **Riwayat pemindaian** tersimpan di SQLite (bisa dilihat & diunduh di tab Riwayat).
5. **Pengaturan** confidence threshold, IoU, ukuran input, dan filter kelas.
6. **Info kinerja**: waktu inferensi (ms) & FPS ditampilkan tiap deteksi.
7. **Video**: penghitungan objek unik memakai *tracking* (ByteTrack) agar satu RAM yang terlihat di 100 frame tidak dihitung 100 kali.

Manfaat nyata di bidang Teknik Informatika: membantu **laboran/teknisi lab komputer dan toko servis** mencatat stok komponen secara cepat, mengurangi salah catat, dan membantu mahasiswa baru mengenali komponen hardware.

---

## 5. Sumber resmi

- Dokumentasi YOLO26: https://docs.ultralytics.com/models/yolo26/
- Daftar model Ultralytics: https://docs.ultralytics.com/models
- Sapkota dkk., *YOLO26: Key Architectural Enhancements and Performance Benchmarking for Real-Time Object Detection*, arXiv:2509.25164
- *YOLO26: An Analysis of NMS-Free End to End Framework for Real-Time Object Detection*, arXiv:2601.12882
