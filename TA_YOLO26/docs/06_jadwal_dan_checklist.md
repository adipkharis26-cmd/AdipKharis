# 06 — Jadwal 10 Minggu & Checklist Pengumpulan

## 1. Jadwal

| Minggu | Kegiatan | Keluaran |
|---|---|---|
| 1 | Konsultasi judul, studi literatur, cari ≥ 8 penelitian terdahulu | Judul disetujui, draf BAB I |
| 2 | Kumpulkan objek fisik, isi `catatan_objek.csv`, jalankan `split_dataset.py --rencana` | Daftar objek + rencana split |
| 3–4 | Pemotretan (≥ 1.200 foto) sesuai `docs/02` | Folder `raw/` |
| 4–5 | Anotasi di Roboflow + QC (`cek_dataset.py`) | Ekspor YOLO bebas error |
| 5 | Split final, zip, unggah ke Drive | `dataset.zip` |
| 6 | Training E1, E2, E3 di Colab (1 eksperimen per hari) | `best.pt` + grafik |
| 7 | Evaluasi test, FPS, pilih model final | Tabel BAB IV |
| 7–8 | Uji aplikasi (skenario `docs/05`), screenshot, video demo | Bukti uji |
| 8–9 | Tulis BAB II–IV | Draf lengkap |
| 10 | BAB V, abstrak, daftar pustaka, rapikan format, ekspor PDF, unggah GitHub | Paket pengumpulan |

## 2. Tips Colab gratis (agar tidak kehilangan progres)
- Batas sesi gratis tidak pasti (umumnya beberapa jam dan terputus bila tab dibiarkan idle). Notebook menyimpan hasil ke Drive dan **otomatis melanjutkan** dari `last.pt` saat sel training dijalankan ulang.
- Jika muncul "You cannot currently connect to a GPU", tunggu beberapa jam / esok hari; jangan latih di CPU.
- Jika muncul *CUDA out of memory*: ubah `batch=16` menjadi `batch=8` di Langkah 5.
- Jangan membuka beberapa notebook GPU sekaligus.

## 3. Checklist pengumpulan (sesuai bagian B dokumen tugas)

- [ ] Laporan **Word** (`.docx`) dan **PDF**, format sesuai bagian D
- [ ] **Source code lengkap** (folder `TA_YOLO26/` di GitHub)
- [ ] **Dataset / tautan dataset** (tautan Roboflow publik atau Google Drive `dataset.zip`)
- [ ] **Model hasil training** (`best.pt` di `app/models/` atau tautan Drive)
- [ ] **Screenshot aplikasi** (semua tab + hasil uji)
- [ ] **Video demonstrasi** (3–5 menit, unggah ke Drive/YouTube unlisted)
- [ ] **Hasil pengujian & evaluasi** (folder `hasil/`: CSV, confusion matrix, grafik)
- [ ] **Link repositori GitHub**
- [ ] ≥ 15 referensi ilmiah, mayoritas 5 tahun terakhir, semua sudah diverifikasi
- [ ] Sumber dataset, model (Ultralytics YOLO26, AGPL-3.0), dan pustaka dicantumkan (ketentuan E.7)

## 4. Persiapan sidang — pertanyaan yang hampir pasti muncul
1. Mengapa YOLO26, bukan YOLO11/YOLOv12? → versi terbaru yang sudah dirilis; end-to-end tanpa NMS; ringan di CPU.
2. Apa beda mAP@0,5 dan mAP@0,5:0,95? → ambang IoU tunggal vs rata-rata 10 ambang (lebih ketat).
3. Bagaimana memastikan data test tidak bocor? → split per objek fisik; tunjukkan `hasil/pembagian_grup.csv`.
4. Mengapa precision tinggi tetapi recall rendah di kelas X? → jelaskan dari confusion matrix.
5. Apa yang Anda kembangkan sendiri, bukan dari GitHub? → dataset, protokol, skrip split/QC/evaluasi, aplikasi inventaris (hitung, tracking, ekspor, riwayat), eksperimen perbandingan.
6. Tunjukkan dan jelaskan potongan kode `detector.py` / `latih()`.
