# 04 — Kerangka Isi Laporan (BAB I–V) + Draf Paragraf

Cara pakai: setiap subbab berisi **(a) apa yang harus ditulis**, **(b) target panjang**, **(c) gambar/tabel wajib**, dan bila perlu **(d) draf paragraf** yang boleh Anda parafrasekan. Bagian bertanda `[ISI: …]` wajib diganti dengan data Anda sendiri. Jangan menyalin draf apa adanya — tulis ulang dengan kalimat sendiri (ketentuan E.3: harus memahami isi).

Format: A4, Times New Roman 12 pt, judul bab 14 pt bold, spasi 1,5, margin kiri 4 – atas 4 – kanan 3 – bawah 3 cm, rata kanan-kiri. Template Word siap pakai: `laporan/Template_Laporan_TA.docx`.

---

## BAB I — PENDAHULUAN (± 6–8 halaman)

### 1.1 Latar Belakang (± 3 halaman, 5–7 paragraf)
Urutan paragraf (satu ide per paragraf):
1. **Konteks:** laboratorium komputer/toko servis mengelola banyak komponen (RAM, SSD, HDD, VGA, PSU, dll).
2. **Masalah:** inventarisasi manual lambat & rawan salah; mahasiswa baru sulit membedakan komponen mirip. Jika ada, sertakan data kecil dari observasi/wawancara laboran: `[ISI: mis. "pencatatan 1 lemari komponen memerlukan ± X menit"]`.
3. **Peran AI:** computer vision mampu mengenali objek dari gambar secara otomatis.
4. **Alasan YOLO:** satu tahap (single-stage), cepat, cocok real-time; komunitas & dokumentasi luas.
5. **Alasan YOLO26:** versi terbaru yang sudah dirilis (Jan 2026), arsitektur *end-to-end* tanpa NMS, ringan untuk CPU/perangkat tepi, lisensi AGPL-3.0 gratis untuk akademik.
6. **Celah penelitian:** belum ada dataset terbuka komponen hardware PC dengan pembagian per objek fisik → peneliti membuat dataset sendiri.
7. **Solusi & manfaat:** aplikasi web HardwareScan untuk deteksi + penghitungan + ekspor laporan inventaris.

### 1.2 Rumusan Masalah (gunakan persis 3 butir, harus terjawab di BAB V)
1. Bagaimana membangun dataset citra komponen perangkat keras komputer yang layak untuk melatih model YOLO26?
2. Bagaimana kinerja YOLO26 (Precision, Recall, F1-Score, mAP@0,5, mAP@0,5:0,95, dan FPS) dalam mendeteksi 8 jenis komponen pada data uji yang tidak digunakan dalam pelatihan?
3. Bagaimana mengimplementasikan model tersebut ke dalam aplikasi web yang dapat mendeteksi dan menghitung komponen dari gambar, video, dan kamera secara real-time?

### 1.3 Batasan Masalah (tulis semua; batasan = melindungi Anda saat sidang)
1. Objek: 8 kelas — pendingin CPU, HDD, prosesor, PSU, RAM, SSD M.2, SSD SATA 2,5", VGA.
2. Dataset dibuat sendiri: ± `[ISI]` gambar dari `[ISI]` objek fisik, difoto dengan kamera ponsel `[ISI merek/tipe]`.
3. Model: YOLO26 varian n dan s, *transfer learning* dari bobot COCO; tidak memodifikasi arsitektur.
4. Pelatihan di Google Colab gratis (GPU NVIDIA T4).
5. Aplikasi berbasis Streamlit, dijalankan lokal di laptop; mode real-time memakai webcam laptop.
6. Tidak mendeteksi kondisi (rusak/baik), merek, maupun kapasitas komponen.
7. Komponen yang terpasang di dalam casing tertutup di luar cakupan.

### 1.4 Tujuan Penelitian (cerminan 1:1 dari rumusan masalah)
1. Membangun dataset … 2. Mengukur kinerja … 3. Mengembangkan aplikasi …

### 1.5 Manfaat Penelitian
- **Akademis:** referensi penerapan YOLO26 & dataset komponen hardware; prosedur pembagian data per objek fisik.
- **Praktis:** membantu laboran/teknisi menghitung inventaris; media belajar pengenalan komponen.
- **Bagi peneliti:** penguasaan pipeline computer vision dari data hingga aplikasi.

### 1.6 Sistematika Penulisan
Satu paragraf singkat per bab (BAB I–V).

---

## BAB II — TINJAUAN PUSTAKA (± 15–20 halaman)

### 2.1 Penelitian Terdahulu (minimal 5, disarankan 7–8)
**Jangan mengarang referensi.** Cari di Google Scholar, Garuda (garuda.kemdikbud.go.id), SINTA, IEEE Xplore, arXiv dengan kata kunci:
- `YOLO deteksi komponen elektronika`, `YOLO computer hardware detection`, `YOLOv8 inventory detection`, `YOLO11 object detection custom dataset`, `YOLO26 detection`, `deteksi objek real-time YOLO Streamlit`.
Pilih terbitan **2021–2026**. Sajikan dalam tabel:

| No | Peneliti (tahun) | Judul | Metode/versi YOLO | Dataset | Hasil (mAP/akurasi) | Perbedaan dengan penelitian ini |
|---|---|---|---|---|---|---|
| 1 | `[ISI]` | | | | | |

Tutup dengan 1 paragraf **posisi penelitian**: apa yang baru (YOLO26 terbaru, dataset hardware buatan sendiri, split per objek fisik, aplikasi inventaris dengan tracking).

### 2.2 Artificial Intelligence (± 1 halaman) — definisi, cabang (ML, CV, NLP), sitasi Russell & Norvig.
### 2.3 Machine Learning dan Deep Learning (± 2 halaman) — supervised learning, neural network, CNN (konvolusi, pooling, feature map), *transfer learning*. Gambar: ilustrasi CNN.
### 2.4 Computer Vision (± 1,5 halaman) — klasifikasi vs deteksi vs segmentasi (Gambar perbandingan tiga tugas), bounding box, IoU (rumus + gambar).

### 2.5 Algoritma YOLO (± 5 halaman — bagian terpenting)
1. **Pengertian:** detektor satu tahap; memprediksi kotak + kelas dalam satu kali *forward pass* (Redmon dkk., 2016).
2. **Arsitektur umum:** *backbone* (ekstraksi fitur) → *neck* (penggabungan fitur multi-skala, FPN/PAN) → *head* (prediksi kotak & kelas). Gambar: diagram blok.
3. **Cara kerja:** input diubah ke 640×640 → fitur multi-skala → prediksi kotak + skor → penyaringan (NMS pada versi lama; YOLO26 dapat langsung *end-to-end* tanpa NMS) → output.
4. **Versi yang digunakan — YOLO26:**
   - Dirilis Ultralytics Januari 2026; versi terbaru yang sudah tersedia saat penelitian (YOLO27 baru diumumkan).
   - **Penjelasan penomoran:** setelah YOLO11, Ultralytics menamai model berdasarkan tahun rilis → YOLO26. Tidak ada "YOLOv14/v15" resmi dari Ultralytics.
   - Ciri utama (menurut dokumentasi resmi & arXiv:2509.25164): inferensi *end-to-end* **tanpa NMS**; penghapusan *Distribution Focal Loss* (DFL) agar ekspor ke perangkat tepi lebih sederhana; **ProgLoss** (Progressive Loss); **STAL** (*Small-Target-Aware Label Assignment*) untuk objek kecil; optimizer **MuSGD** (gabungan Muon + SGD).
   - Varian: n, s, m, l, x. Tabel: parameter & mAP COCO tiap varian — **salin angka dari tabel resmi docs.ultralytics.com/models/yolo26**, cantumkan sumbernya.
   - Lisensi: AGPL-3.0.
5. **Kelebihan & kekurangan YOLO** (tabel 2 kolom): cepat, end-to-end, mudah dilatih ulang, ekosistem ekspor (ONNX/TensorRT) vs. lemah pada objek sangat kecil/berdempet, butuh data beranotasi, sensitif terhadap perbedaan domain (cahaya/latar).

### 2.6 Dataset dan Anotasi (± 1,5 halaman) — pengertian dataset, train/val/test, kebocoran data, format label YOLO (contoh baris, lihat `docs/03` bagian 4), augmentasi data.
### 2.7 Tools dan Framework (± 2 halaman) — Python, PyTorch, Ultralytics, OpenCV, Google Colab, Roboflow, Streamlit, VS Code, SQLite (tabel: nama – versi – fungsi). **Isi versi dari output Langkah 1 notebook.**

### 2.8 Metode Evaluasi Model (± 2 halaman) — wajib dengan rumus
- **IoU** = luas irisan / luas gabungan. Deteksi dianggap benar (TP) jika IoU ≥ 0,5 dan kelasnya benar.
- **Precision** = TP / (TP + FP) — dari semua yang dideteksi, berapa yang benar.
- **Recall** = TP / (TP + FN) — dari semua objek sebenarnya, berapa yang ditemukan.
- **F1-Score** = 2 × P × R / (P + R).
- **AP** = luas di bawah kurva Precision–Recall untuk satu kelas.
- **mAP@0,5** = rata-rata AP semua kelas pada IoU 0,5; **mAP@0,5:0,95** = rata-rata pada IoU 0,50–0,95 (langkah 0,05).
- **FPS** = jumlah frame / waktu proses (detik). Kategori: ≥ 25 FPS real-time; 10–25 hampir real-time; < 10 tidak real-time.
- **Confusion matrix** — baris/kolom kelas + *background*.

---

## BAB III — METODOLOGI PENELITIAN (± 12–15 halaman)

### 3.1 Tahapan Penelitian — Gambar diagram alir (flowchart):
Studi literatur → Analisis kebutuhan → Pengumpulan data → Anotasi → QC → Split 70/20/10 → Training (E1, E2, E3) → Evaluasi validasi → Pemilihan model → Evaluasi test → Pengembangan aplikasi → Pengujian aplikasi → Analisis → Kesimpulan.

### 3.2 Analisis Kebutuhan Sistem
- **Fungsional** (tabel kode F-01…): F-01 deteksi gambar (banyak sekaligus); F-02 deteksi video + tracking; F-03 deteksi kamera real-time; F-04 hitung per kelas; F-05 ekspor CSV/Excel; F-06 riwayat; F-07 atur confidence/IoU/imgsz/filter kelas.
- **Non-fungsional:** mAP@0,5 ≥ 0,80 pada data test (target); ≥ 10 FPS di laptop CPU pada imgsz 640 (target — sesuaikan setelah diukur); antarmuka berbahasa Indonesia.
- **Perangkat keras & lunak:** tabel spesifikasi laptop Anda + Colab T4. `[ISI]`

### 3.3 Pengumpulan Dataset — rangkum `docs/02`: alat, lokasi, sesi, matriks variasi 12 foto, jumlah objek fisik per kelas (tabel), foto MIX & BG. Gambar: contoh 1 foto per kelas.
### 3.4 Pembagian Dataset — 70/20/10 **per objek fisik**; jelaskan alasannya (kebocoran data); tabel dari `hasil/statistik_split.csv`; jelaskan selisih rasio kecil (±3%).
### 3.5 Preprocessing Data — auto-orient (EXIF), resize letterbox 640×640 oleh YOLO, normalisasi 0–1; augmentasi on-the-fly saat training (mosaic, HSV, flip, translate, scale; E3 + rotasi, flipud, mixup). Tegaskan: augmentasi **hanya** pada train.
### 3.6 Anotasi Dataset — alat (Roboflow), 10 aturan anotasi (`docs/03`), format label, hasil QC (jumlah kesalahan yang ditemukan & diperbaiki).
### 3.7 Implementasi Algoritma YOLO — model YOLO26n/s, pretrained COCO, kepala deteksi diganti 8 kelas, kode inti (potongan `model.train(...)`).
### 3.8 Proses Training Model — tabel hyperparameter (dari notebook Langkah 5) + tabel rancangan eksperimen E1–E3.
### 3.9 Pengembangan Aplikasi — arsitektur (Gambar: User → Streamlit UI → `detector.py` → model YOLO26 → hasil → SQLite/CSV/Excel), flowchart tiap mode, rancangan antarmuka (wireframe).
### 3.10 Skenario Pengujian — rangkum `docs/05` (tabel kode uji).
### 3.11 Metode Evaluasi — merujuk 2.8; jelaskan: pemilihan model berdasarkan mAP@0,5:0,95 **validasi**, angka final dilaporkan pada **test**.

---

## BAB IV — HASIL DAN PEMBAHASAN (± 15–20 halaman)

| Subbab | Isi wajib | Sumber file |
|---|---|---|
| 4.1 Implementasi Sistem | Screenshot tiap tab aplikasi + potongan kode penting (`detector.py`) beserta penjelasan baris-per-baris | `app/` |
| 4.2 Hasil Training | Grafik loss & mAP per epoch (`results.png` tiap eksperimen + `perbandingan_kurva_training.png`), tabel perbandingan validasi, epoch terbaik, waktu training | Drive `runs/`, `hasil/perbandingan_validasi.csv` |
| 4.3 Hasil Pengujian Dataset | Tabel P/R/F1/mAP data **test** ketiga eksperimen | `hasil/perbandingan_test.csv` |
| 4.4 Hasil Deteksi Objek | Contoh benar & contoh salah (FP/FN) — wajib tampilkan kegagalan juga | `contoh_deteksi_test.png`, `val_batch*_pred.jpg` |
| 4.5 Pengujian Gambar | Tabel skenario G-01…G-10 (lihat `docs/05`) | |
| 4.6 Pengujian Video | Tabel skenario V-01…V-05: jumlah objek sebenarnya vs terhitung | |
| 4.7 Pengujian Real-Time | Tabel R-01…R-04 + FPS di laptop | |
| 4.8 Analisis P, R, mAP | Tabel per kelas model terbaik + **confusion matrix** + analisis kelas tersulit (dugaan: `hdd` vs `ssd_sata`, `ram` vs `ssd_m2`) dan penyebabnya | `test_<terbaik>/` |
| 4.9 Analisis Kecepatan | Tabel FPS: Colab T4 vs laptop CPU, imgsz 416/640/800, model n vs s | `fps_colab_T4.csv`, `benchmark_fps.csv` |
| 4.10 Pembahasan | Jawab tiap rumusan masalah; bandingkan dengan penelitian terdahulu (2.1); trade-off akurasi vs kecepatan; keterbatasan | |

**Cara menulis analisis (pola tetap per tabel/gambar):** (1) apa yang ditampilkan, (2) angka terpenting, (3) penjelasan *mengapa*, (4) implikasinya. Contoh:
> Tabel 4.5 menunjukkan bahwa kelas `ssd_sata` memiliki recall terendah, yaitu `[ISI]`. Berdasarkan confusion matrix (Gambar 4.8), `[ISI]`% objek `ssd_sata` salah dikenali sebagai `hdd`. Hal ini terjadi karena keduanya berbentuk balok 2,5" dengan ukuran hampir sama dan label stiker yang mirip bila difoto dari jauh. Implikasinya, perlu ditambah foto jarak dekat yang memperlihatkan ciri pembeda (konektor, ketebalan, lubang sekrup) pada pengembangan selanjutnya.

---

## BAB V — PENUTUP (± 2–3 halaman)

### 5.1 Kesimpulan — **tepat 3 butir**, menjawab 3 rumusan masalah dengan angka:
1. Dataset: `[ISI]` gambar, `[ISI]` instance, 8 kelas, `[ISI]` objek fisik, dibagi 70/20/10 per objek.
2. Model terbaik `[ISI E?]` mencapai Precision `[ISI]`, Recall `[ISI]`, F1 `[ISI]`, mAP@0,5 `[ISI]`, mAP@0,5:0,95 `[ISI]` pada data uji; `[ISI]` FPS di GPU T4 dan `[ISI]` FPS di laptop.
3. Aplikasi HardwareScan berhasil `[ISI: x dari y skenario uji lulus]`.

### 5.2 Saran — konkret & dapat dikerjakan: tambah kelas (motherboard, kartu Wi-Fi), deteksi kerusakan, ekspor ONNX/TFLite ke Android, integrasi basis data inventaris kampus, uji YOLO27 setelah dirilis.

---

## Daftar Pustaka (minimal 15; utamakan 5 tahun terakhir)

Referensi di bawah adalah sumber nyata yang relevan; **buka dan verifikasi setiap referensi sebelum dicantumkan** (judul, penulis, tahun, halaman). Gunakan Mendeley/Zotero dengan gaya APA 7 atau IEEE sesuai ketentuan kampus. Tambahkan 5–8 jurnal nasional dari hasil pencarian 2.1.

1. Ultralytics. (2026). *YOLO26* [Dokumentasi model]. https://docs.ultralytics.com/models/yolo26/
2. Sapkota, R., dkk. (2025). *YOLO26: Key Architectural Enhancements and Performance Benchmarking for Real-Time Object Detection*. arXiv:2509.25164.
3. *YOLO26: An Analysis of NMS-Free End to End Framework for Real-Time Object Detection* (2026). arXiv:2601.12882. (lengkapi nama penulis dari halaman arXiv)
4. Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, Real-Time Object Detection. *CVPR*.
5. Wang, A., dkk. (2024). YOLOv10: Real-Time End-to-End Object Detection. *NeurIPS*. arXiv:2405.14458.
6. Wang, C.-Y., Yeh, I-H., & Liao, H.-Y. M. (2024). YOLOv9: Learning What You Want to Learn Using Programmable Gradient Information. *ECCV*.
7. Tian, Y., Ye, Q., & Doermann, D. (2025). YOLOv12: Attention-Centric Real-Time Object Detectors. arXiv:2502.12524.
8. Terven, J., Córdova-Esparza, D.-M., & Romero-González, J.-A. (2023). A Comprehensive Review of YOLO Architectures in Computer Vision: From YOLOv1 to YOLOv8 and YOLO-NAS. *Machine Learning and Knowledge Extraction, 5*(4), 1680–1716.
9. Zou, Z., Chen, K., Shi, Z., Guo, Y., & Ye, J. (2023). Object Detection in 20 Years: A Survey. *Proceedings of the IEEE, 111*(3).
10. Padilla, R., Netto, S. L., & da Silva, E. A. B. (2020). A Survey on Performance Metrics for Object-Detection Algorithms. *IWSSIP*.
11. Lin, T.-Y., dkk. (2014). Microsoft COCO: Common Objects in Context. *ECCV*.
12. Zhang, Y., dkk. (2022). ByteTrack: Multi-Object Tracking by Associating Every Detection Box. *ECCV*.
13. Shorten, C., & Khoshgoftaar, T. M. (2019). A Survey on Image Data Augmentation for Deep Learning. *Journal of Big Data, 6*, 60.
14. Paszke, A., dkk. (2019). PyTorch: An Imperative Style, High-Performance Deep Learning Library. *NeurIPS*.
15. LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep Learning. *Nature, 521*, 436–444.
16. Russell, S., & Norvig, P. (2021). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.
17. Szeliski, R. (2022). *Computer Vision: Algorithms and Applications* (2nd ed.). Springer.
18. Bradski, G. (2000). The OpenCV Library. *Dr. Dobb's Journal of Software Tools*.

## Lampiran
A. Tabel `catatan_objek.csv` lengkap · B. Contoh foto per kelas & per variasi · C. Source code penting · D. Tabel lengkap hasil pengujian · E. Link GitHub, Roboflow (dataset), Google Drive (model & video demo).
