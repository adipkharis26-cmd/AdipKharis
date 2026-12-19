# Catatan keputusan dan percakapan (ringkasan)

Dokumen ini merekam keputusan proyek beserta alasannya, supaya bisa dijelaskan ulang ke dosen.
Tanggal sesi: 2026-12-08.

## 1. Keputusan proyek

| Hal | Keputusan | Alasan |
|---|---|---|
| Topik | Pengenalan nominal dan total uang logam Rupiah | Data mudah dan murah dibuat sendiri; berbeda dari topik teman (TV/lampu, plat nomor, kecepatan, buah, make-up, alat tulis, sampah) |
| Judul | Pengembangan Aplikasi Pengenalan Nominal dan Penghitung Total Uang Logam Rupiah Secara Real-Time Menggunakan YOLOv13 | Memuat objek, fungsi, mode (real-time), dan model |
| Model | **YOLOv13-S** | Versi yang tersedia bagi peneliti (keputusan 2026-12-10). Karya akademik iMoonLab (arXiv:2506.17733, Juni 2025), bukan rilis resmi Ultralytics; terbit lebih lama daripada YOLO26. Risiko ketentuan E.2 dicatat. |
| Output utama | Kamera langsung; cadangan mode foto | Sesuai saran dan menyerupai pemindai barcode kasir |
| Kelas | 5: rp100, rp1000, rp200, rp500, **sisi_garuda** (revisi 2026-12-11) | Sisi Garuda Rp100/200/500 nyaris identik, pembedanya hanya ukuran, dan ukuran ditolak dosen. Kelas `sisi_garuda` tidak dijumlahkan; aplikasi menampilkan "balik koin" (reject option) |
| Cakupan | Rp100, Rp200, Rp500, Rp1000; **desain** koin beredar sejak 1999 (diatur per Tahun Emisi), milik peneliti | Revisi 2026-12-11: tahun yang tercetak di koin tidak sama dengan jumlah desain (Rp100: tahun 1999 sampai 2005 satu desain kakatua). Yang dibedakan model adalah desain, bukan angka tahun. Daftar Tahun Emisi per desain perlu diverifikasi ke halaman Histori situs BI |
| Di luar cakupan | Koin bertumpuk, uang kertas, koin asing, koin dengan desain sebelum 1999, deteksi palsu, lebih dari 10 koin | Menghindari celah |
| Pembagian data | 70/20/10 **per keping fisik**, per nominal, seed 42 | Mencegah kebocoran data (ketentuan E.5) |
| Eksperimen | E1 bawaan 640 · E2 + augmentasi rotasi/flip · E3 ukuran citra 960 | Satu variabel diubah per eksperimen |
| Pengambilan data | **Rekam video, 1 video = 1 keping**, lalu frame diekstrak tiap 1,5 dtk dengan OpenCV | Lebih ringan daripada memotret ratusan foto |
| Anotasi | Roboflow (alat menggambar kotak saja); pembagian dan augmentasi tidak memakai fitur Roboflow | Kontrol penuh atas pembagian dan eksperimen |

## 2. Konsep yang sudah dijelaskan

- **Data** = foto koin buatan sendiri (koin tunggal ±480, campuran ±200, tanpa koin ±60 pada rencana awal; dengan video jumlah hasil ±600–800).
- **Cara kerja:** AI mengenali nominal tiap koin; kode biasa mengalikan dan menjumlahkan; layar menampilkan total. Yang dihitung adalah koin yang sedang terlihat, bukan akumulasi.
- **Mengapa butuh banyak koin:** AI harus belajar dari beberapa koin berbeda dan diuji pada koin yang belum pernah dilihat. Minimum 10 per nominal; ideal 20–25. Jalan darurat: 5 per nominal (3/1/1) dengan catatan keterbatasan di BAB V.
- **Koin didapat dengan** menukar di minimarket/warung, meminjam dari keluarga dan teman, atau celengan. Total nilai 10 koin per nominal hanya Rp18.000.
- **Dilarang:** memakai satu koin yang sama untuk latih dan uji; merekam koin bertumpuk atau tertutup.

## 3. Status dan langkah berikut

Sudah: presentasi 20% (rancangan, 16 slide), folder `TA_KOIN/` (protokol, skrip pembagi koin, ambil foto, video ke foto, cek jumlah).

Berikutnya (urut):
1. Hitung koin per nominal dan cari tambahan hingga ±10 per nominal.
2. Beri ID tiap keping dan isi `dataset/catatan_koin.csv` (tahun cetak dibaca dari koin).
3. `python scripts/bagi_koin.py dataset/catatan_koin.csv`, lalu pisahkan koin fisik ke wadah TRAIN/VAL/TEST.
4. Rekam video, ubah jadi foto, anotasi, unggah ke Drive.
5. Training YOLOv13-S di Colab, lalu aplikasi live (setelah dataset selesai).

## 4. Pertanyaan untuk dosen

1. Apakah YOLOv13 (karya akademik iMoonLab, bukan rilis resmi Ultralytics) dapat diterima untuk ketentuan E.2 (YOLO terbaru yang sudah dirilis)?
2. Apakah pengujian video (4.6) tetap wajib selain pengujian real-time (4.7)?
3. Apakah batasan koin (nominal dan tahun cetak) dapat diterima?

## 5. Hal yang belum diverifikasi

- Spesifikasi fisik koin Rp500 (diameter dan berat) belum dicek ke sumber BI.
- Daftar penelitian terkait (minimal 15 referensi, sebagian besar 5 tahun terakhir) harus diverifikasi sebelum masuk BAB II.
- Skrip `ambil_foto.py` belum diuji dengan kamera sungguhan; `video_ke_foto.py` baru diuji dengan video buatan.

## 6. Pembaruan sesi 2026-12-08 (inventaris koin)

- Koin Rp500 dan Rp1000 sudah 10 keping. Rp100 5 keping. Rp200 2 keping (dicari tambahan, minimal 5).
- Koin di luar cakupan, disimpan terpisah: Rp100 rumah gadang (1978) dan Rp1000 bimetal kelapa sawit (1993).
- Rp200 dibagi terpisah setelah jumlahnya cukup (`dataset/catatan_koin_r200.csv`), lalu barisnya digabung ke `catatan_koin.csv`.
  Jika Rp200 tidak mencapai 5 keping, Rp200 dikeluarkan dari cakupan (jadi 3 kelas) dan dicatat di batasan masalah.
- Rp100 dengan 5 keping memakai jalur darurat (3/1/1); keterbatasannya ditulis di BAB V.
- Desain per keping dicatat di kolom `catatan` agar bisa dilaporkan.
- Pembagian dijalankan bertahap per nominal (seed 42): Rp100 dan Rp1000 lebih dulu (2026-12-08). Rp500 menunggu tahun 4 koin; Rp200 menunggu jumlah cukup. Hasil split dicatat di `catatan_koin.csv` sebagai bukti.
- Celah dosen (sisi Garuda mirip antar nominal): dicatat di `docs/04_draft_batasan_masalah.md`. Ditangani dengan batasan masalah, warna, cahaya putih seragam, augmentasi tanpa ubah warna, dan evaluasi per sisi. Belum diputuskan: 4 atau 8 kelas, dan jarak kamera tetap atau bervariasi.
- Keputusan 2026-12-10: tetap 4 kelas; jarak kamera sekitar 15 cm (sebagian video zoom bervariasi). Interval foto 6 detik menunggu konfirmasi.
- Usulan 2026-12-10: aturan rekam final di `docs/05_aturan_rekam_final.md` (8 foto per video lewat `--jumlah 8`, video 45 sampai 60 detik, rekam ulang mulai dari R100-01). Menunggu persetujuan.
- Keputusan 2026-12-10: koin dikurangi ke batas aman 22 (Rp100: 5, Rp200: 5, Rp500: 6, Rp1000: 6). Koin tidak dipakai disimpan di `dataset/catatan_koin_cadangan.csv` (bisa jadi koin uji tambahan nanti). Rp1000 dibagi ulang (belum ada foto): train R1000-01/03/06/07, val R1000-02, test R1000-05 (desain 2010). Rp100 tetap. Rp500 menunggu tahun cetak R500-07 dan R500-08; Rp200 menunggu tambahan 3 koin.

- Keputusan 2026-12-10: model diganti menjadi YOLOv13-S karena YOLOv13 adalah versi yang tersedia bagi peneliti. Yang perlu dicek: instalasi dari repo iMoonLab di Colab (Flash Attention, versi PyTorch), lisensi, dan alasan pemilihan versi untuk BAB I.

- Keputusan 2026-12-11: sisi Garuda tidak dipakai untuk menentukan nominal. Sumber BI/Wikipedia: Rp200 dan Rp500 TE 2003 sama-sama Garuda Pancasila, tahun, BANK INDONESIA; diameter Rp500 27 mm, Rp200 25 mm, Rp100 sekitar 20 mm (belum pasti, ukur sendiri). Ukuran tidak boleh jadi pembeda (ditolak dosen). Rancangan: kelas ke-5 `sisi_garuda` untuk sisi Garuda Rp100/200/500 (Rp1000 tetap rp1000 karena sisi Garuda-nya bernomor 1000), tidak dijumlahkan, aplikasi meminta koin dibalik. Eksperimen pembanding tambahan: model 4 kelas (dipaksa menebak) vs 5 kelas, laporkan juga cakupan (persen koin yang langsung dihitung). Rujukan: selective classification / reject option (Chow 1970; Geifman & El-Yaniv 2017), BELUM diverifikasi. Perlu dikonfirmasi ke dosen.

- Keputusan 2026-12-11 (pilihan A): 2 koin Rp500 melati kuning (R500-05 tahun 2000, R500-06 tahun 2003; dugaan TE 1997, dicabut BI 1 Des 2023) dikeluarkan ke `catatan_koin_cadangan.csv`. Penggantinya R500-03 dan R500-04 (2016). Dua melati perak (R500-07, R500-08, tahun 2003; dugaan TE 2003 aluminium) tetap. Dugaan emisi berdasar warna dan belum diverifikasi ke BI.
- Pembagian Rp500 dijalankan terpisah (seed 42, hanya Rp500; Rp100 dan Rp1000 tidak diubah): train R500-01, 02, 03, 08; val R500-07; test R500-04. Test berdesain 2016, val berdesain melati 2003. Catatan: desain melati hanya 1 koin di train, 1 di val.

- Keputusan 2026-12-12: Rp200 punya 5 koin. Jatah ditetapkan manual oleh peneliti, sebelum merekam: R200-01 val, R200-02 test, R200-03/04/05 train. Alasan: 3/1/1 sama dengan Rp100; bukan pengacakan seed. Risiko: R200-01 dan 02 sama-sama Jalak Bali 2003; jika R200-03..05 bukan Jalak Bali, train tidak punya desain itu. Tahun dan desain R200-03..05 belum diisi; cek begitu datanya ada.

- Keputusan 2026-12-12 (menggantikan jatah Rp200 sebelumnya): Rp200 hanya 2 koin (R200-01 dan R200-02, Jalak Bali 2003). Jatah manual: R200-01 train, R200-02 test, tanpa val. Total koin 19 (Rp100: 5, Rp200: 2, Rp500: 6, Rp1000: 6). Foto duplikat dari koin yang sama dan foto internet TIDAK dipakai (kebocoran data dan ketentuan dataset buatan sendiri). Keterbatasan BAB V: Rp200 hanya 2 koin, 1 koin latih dan 1 koin uji, satu desain, tanpa validasi; hasil Rp200 tidak dapat digeneralisasi. Jangan jalankan `bagi_koin.py` lagi pada CSV ini (minimal 3 koin per nominal; Rp200 hanya 2).

- Keputusan 2026-12-12: video `R100-05_G` dibiarkan apa adanya sesuai keinginan peneliti. File di folder itu (`phdjrh.mp4`, 159.860.095 byte) berukuran sama dengan video `R100-01_G`, jadi diduga video yang sama. R100-01 ada di train dan R100-05 di val, sehingga frame yang sama berpotensi muncul di dua split (kebocoran data) dan nilai validasi Rp100 bisa terlalu optimis. Wajib ditulis sebagai keterbatasan di BAB V. Begitu juga `R100-02_A` dan `R100-02_G` yang berisi file sama (koin sama, split sama, jadi hanya foto kembar). `R100-01_A` memakai video lama tanggal 9 Des.
- PENGINGAT untuk tahap akhir: minta peneliti membuat video proses (alur kerja dari rekam video, ekstraksi foto, anotasi, latih model, sampai aplikasi jalan) supaya alurnya jelas dan bisa dilampirkan. Catatan ini juga ada di `docs/07_peta_pekerjaan.md` (G5).

- Keputusan 2026-12-12 (Roboflow): proyek `ta-koin-yolov13` (object detection). 302 foto diunggah lewat zip Drive berstruktur `train/valid/test` (train 190, valid 48, test 64). Anotasi awal lewat Auto Label (SAM3 polygon, pengecualian satu objek per foto) per kelompok kelas, lalu WAJIB direview dan di-approve oleh peneliti sendiri. Ekspor tanpa augmentasi; augmentasi dilakukan saat latih di Colab.
- Koreksi aturan label 2026-12-12: Rp500 emisi 2016 (R500-01..04) sisi `_G` adalah sisi tokoh, jadi labelnya `rp500`, BUKAN `sisi_garuda`. Auto Label awal salah menerapkan aturan Garuda ke 32 foto ini (kesalahan penerapan aturan, ditemukan peneliti lewat tangkapan layar) dan sudah diganti ke `rp500`. Hasil akhir: rp100 39, rp200 16, rp500 80, rp1000 96, sisi_garuda 71 (total 302). Isi sisi_garuda: R100 `_G` 39, R200 `_G` 16, R500-07/08 `_G` 16. Sisi `_G` R100 kakatua diasumsikan Garuda, belum diverifikasi visual (cek sampel saat review).
- Catatan BAB V tambahan: R100-03 hanya 7 foto per sisi; kualitas garis SAM3 belum diperiksa visual sebelum review peneliti.

- Koreksi 2026-12-12 (hasil cek visual): foto `R100-05_G` BUKAN salinan `R100-01_G`. Koin di foto tertulis tahun 2005 (sesuai R100-05 di CSV), sedangkan R100-04_G tertulis 2002 (sesuai). Dugaan kebocoran data R100-05_G vs R100-01_G pada catatan sebelumnya gugur untuk foto yang dipakai. Namun ke-8 foto R100-05_G berbeda gaya: tegak 721x1280 (resolusi rendah, kemungkinan video terkompresi), zoom bervariasi (koin 120 sampai 600 piksel), dan latar ada kardus berlabel/barcode. Ini koin validasi, jadi dicatat sebagai variasi kondisi di BAB V (bisa menurunkan nilai validasi Rp100 sisi Garuda).
- Hasil cek menyeluruh Roboflow 2026-12-12: 302/302 foto tepat 1 kotak; semua label sesuai aturan per nama file (rp100 = R100 `_A`, rp200 = R200 `_A`, rp500 = R500 `_A` + R500-01..04 `_G`, rp1000 = semua R1000, sisi_garuda = R100/R200 `_G` + R500-07/08 `_G`); split sesuai CSV (train 190, valid 48, test 64). Kelas kosong `koin-rupiah` masih tercantum di daftar kelas proyek; pastikan tidak ikut di data.yaml hasil ekspor (urutan harus rp100, rp1000, rp200, rp500, sisi_garuda).

- Keputusan 2026-12-12 (Roboflow selesai): peneliti memerintahkan approve; enam job (rp100 39, rp200 16, rp500 48, rp500-sisi-tokoh 32, rp1000 96, sisi_garuda 71) di-approve dan dimasukkan ke dataset dengan mode `preset` (split mengikuti folder). Diverifikasi: 302 foto, train 190, valid 48, test 64, tidak ada koin di split yang salah. Catatan jujur: approve dilakukan tanpa review visual foto per foto oleh peneliti; pemeriksaan dilakukan lewat data (nama file vs kelas vs split) dan 3 sampel visual. Versi dataset v1: hanya auto-orient, TANPA resize dan TANPA augmentasi (augmentasi dilakukan saat latih di Colab).
- Pertanyaan terbuka (koin di luar data): model 5 kelas tidak punya kelas "tidak dikenal", sehingga koin asing atau desain lama bisa ditebak ke salah satu kelas. Rencana: ambang keyakinan di aplikasi, lalu uji dengan set "di luar data" kecil dari koin cadangan (R500-05/06 kuning, koin lama) dan foto latar kosong. Peneliti memutuskan untuk melihat hasilnya saat pengujian. Tanyakan ke dosen apakah pengujian penolakan ini perlu.

- Keputusan 2026-12-12 (notebook latih): `notebooks/Latih_YOLOv13_Koin_Colab.ipynb`, satu notebook untuk E1/E2/E3 (pilih di sel 1). E1: 640, batch 16, bawaan. E2: E1 + `degrees=180` (rotasi; flip kiri-kanan sudah termasuk bawaan). E3: 960, batch 8. Umum: 100 epoch, patience 30, seed 42, deterministic, bobot awal `yolov13s.pt`. Dataset diunduh dari Roboflow v1 (kunci di Colab Secrets) lalu dicek otomatis (kelas per nama file, split per koin, 1 kotak per foto); notebook berhenti bila ada yang tidak sesuai. Hasil disimpan di Drive `TA_KOIN_Dataset/04_model/<E>`.
- Temuan teknis 2026-12-12: rotasi pada label kotak membuat kotak melebar (diuji: rata-rata 24%, maksimal 41%). Solusi: kotak diubah menjadi poligon elips 32 titik di dalam kotak (koin berbentuk lingkaran), sehingga setelah rotasi kotak tetap pas (diuji: 0,995). Untuk E1/E3 tidak ada bedanya (kotak dari poligon sama persis). Akibat sampingan: `copy_paste` bawaan YOLOv13 (0,1) menjadi aktif bila ada poligon, jadi diset 0 di semua eksperimen agar E1 tetap setara dengan latih memakai kotak. Ini ditulis di BAB III sebagai bagian metode.
- Catatan terbuka: `fliplr=0.5` bawaan membuat tulisan koin tampil terbalik seperti di cermin (tidak realistis). Dipertahankan karena E1 = bawaan; diuji bila hasil kelas tertentu buruk.

- Hasil E1 (2026-12-12, T4, imgsz 640, 100 epoch maks, data Roboflow v1): validasi mAP50 0,986 (P 0,971, R 0,951); UJI mAP50 0,771 (P 0,860, R 0,685). Per kelas (uji): rp100 R 0,75 mAP50 0,794; rp1000 0,969; rp200 R 0,00 mAP50 0,279; rp500 0,926; sisi_garuda 0,889 (P 0,547). Confusion matrix uji: 7 dari 8 foto Rp200 sisi nominal diprediksi `sisi_garuda` (1 lagi rp100); 4 dari 8 foto Rp100 diprediksi `sisi_garuda`. Dugaan penyebab: Rp200 hanya 1 koin latih (8 foto) dan `sisi_garuda` punya 39 foto latih; belum diuji. Dampak aplikasi: Rp200 bisa selalu diminta dibalik. Perlu dicek sebelum dipakai di laporan: mAP50 dan mAP50-95 hampir identik di semua baris (tidak lazim, diperiksa sebelum dilaporkan). Berkas hasil di Drive `04_model/E1/`.

- Hasil E2 (2026-12-12, rotasi `degrees=180`, imgsz 640, 100 epoch selesai dalam 0,32 jam di T4): validasi mAP50 0,971 (E1 0,986); UJI mAP50 0,726 (E1 0,771), P 0,592 (E1 0,860), R 0,662 (E1 0,685). Per kelas uji (mAP50 E1 -> E2): rp100 0,794 -> 0,584; rp1000 0,969 -> 0,947; rp200 0,279 -> 0,532 (recall 0 -> 0,25); rp500 0,926 -> 0,874; sisi_garuda 0,889 -> 0,692. Rotasi tidak memperbaiki hasil uji secara keseluruhan; hanya Rp200 membaik. Satu kali latih per eksperimen (seed 42) dan data uji kecil (8 foto per koin), jadi selisih kecil belum tentu bermakna; jangan disimpulkan sebagai "rotasi buruk" tanpa pengulangan. mAP50 dan mAP50-95 masih identik di semua baris (belum dijelaskan).

- Hasil E3 (2026-12-12, imgsz 960, batch 8, 100 epoch maks): validasi mAP50 0,971; UJI mAP50 0,843 (P 0,694, R 0,850), tertinggi dari tiga eksperimen. Ringkasan uji mAP50 E1 / E2 / E3: semua 0,771 / 0,726 / 0,843; rp100 0,794 / 0,584 / 0,744; rp1000 0,969 / 0,947 / 0,982; rp200 0,279 / 0,532 / 0,624; rp500 0,926 / 0,874 / 0,929; sisi_garuda 0,889 / 0,692 / 0,937. Catatan: pemilihan model final HARUS berdasarkan validasi (E1 0,986 > E2 0,971 = E3 0,971), bukan uji (ketentuan E.5); pilihan belum diputuskan dan menunggu pembahasan. Satu kali latih per eksperimen, data uji kecil. Rp200 recall uji E3 0,473; rp100 precision uji 0,443.

- Keputusan 2026-12-12 (aplikasi real-time): `app/app_koin.py`, OpenCV tanpa Streamlit agar pemasangan di laptop lain ringan. Aturan hitung: koin dijumlahkan bila keyakinan >= 0,50 (`--conf`, belum ditentukan berdasarkan uji); `sisi_garuda` tidak dijumlahkan (ditampilkan "BALIK koin"); keyakinan 0,25 sampai 0,50 ditampilkan abu-abu "ragu"; lebih dari 10 koin diberi peringatan. Penindihan kotak lintas kelas (agnostic NMS) diaktifkan karena satu kotak = satu koin; tanpa itu satu koin bisa terhitung dua kali. Hasil dihaluskan dengan median 5 frame. Kamera dibaca di thread sendiri agar selalu memakai frame terbaru (kamera jaringan). Model aplikasi sementara E3; belum diuji dengan bobot asli karena berkas 19,7 MB melebihi batas unduh konektor Drive.

- Uji pertama aplikasi di laptop peneliti (2026-12-12, model E3, mode foto, 7 foto HP): koin tunggal di kertas putih benar (Rp100 0,62; Rp100 sisi Garuda "BALIK"), tetapi ada 2 kotak palsu di kardus/barcode. Koin di alas mouse gelap bergambar (1 koin Rp200, 1 koin Rp500 2016 sisi tokoh, dan 3 foto berisi 5 sampai 10 koin) GAGAL: model memberi satu kotak seukuran seluruh foto ("Rp500"), atau "ragu". Penyebab yang paling mungkin: SEMUA 302 foto dataset berlatar kertas putih/kardus dan berisi tepat 1 koin, sehingga model belum pernah melihat latar gelap/bergambar maupun banyak koin dalam satu foto. Koreksi atas penjelasan awal kepada peneliti ("koin memenuhi foto"): setelah melihat foto dataset, koin di dataset justru kecil (sekitar 14% lebar foto), jadi penyebab utamanya latar dan jumlah koin, bukan ukuran. Nilai mAP E1 sampai E3 hanya mewakili foto 1 koin berlatar putih. Wajib dibahas di BAB IV dan BAB V.
- Koin di foto uji yang TIDAK ada di dataset (tidak bisa diharapkan benar, ditulis sebagai keterbatasan): Rp500 kuning melati, Rp1000 bimetal kelapa sawit, Rp100 lama (rumah gadang/Bank Indonesia besar).
- Keputusan 2026-12-12 (E4, tanpa memotret ulang sesuai permintaan peneliti): data sintetis banyak-koin (copy-paste augmentation). Setiap koin dipotong dari fotonya (elips sesuai kotak label, tepi dihaluskan), lalu 1 sampai 8 koin ditempel ke latar dengan ukuran 8 sampai 35% sisi pendek (maks 2,5x pembesaran), sudut putar 0 sampai 360, kecerahan acak, tanpa saling menumpuk, diberi bayangan. Latar: 35% potongan foto asli di luar koin, 65% latar acak (warna polos, gradasi, pola warna, kotak/garis/tulisan) dengan kejenuhan dan terang seluruh foto diacak. 10% foto tanpa koin (contoh negatif). Jumlah: train 800, valid 160, uji sintetis 200. Koin dan latar hanya dari split yang sama (tidak ada kebocoran). Foto asli tetap dipakai; uji asli tidak diubah agar bisa dibandingkan dengan E1 sampai E3; uji sintetis dilaporkan terpisah. E4 = pengaturan E1 (640) + data sintetis, satu variabel berubah. Keterbatasan: data sintetis bukan foto nyata; tetap hanya 1 koin Rp200 di data latih.
- Uji nyata untuk laporan: aplikasi punya mode `--folder` dengan `--kunci` (CSV nama_file,total_benar) yang menghitung persentase foto dengan total tepat. Foto HP peneliti (termasuk 7 foto di atas) dipakai HANYA sebagai uji nyata, tidak untuk latih.

- Laporan 2026-12-13: naskah lengkap BAB I sampai V, daftar pustaka, dan lampiran dibuat oleh `laporan/buat_laporan.py` (Word + PDF). Semua angka dibaca dari `laporan/data/` (salinan metrik, ringkasan, dan results.csv E1 sampai E3 dari Drive). 23 referensi jurnal 2021 sampai 2026, semuanya dicek ke Crossref/arXiv (judul, penulis, volume, halaman, DOI); isi yang dikutip hanya yang tertulis di abstrak atau naskah. Koreksi dari draf lama: Hanif dkk. (2024) menurut abstrak YOLOv5 RGB terbaik (angka 0,986 dihapus); Hadisukmana dkk. (2026) tidak lagi disebut "YOLOv8 seri 2016" karena tidak ada di abstrak. Pembagian 62,9/15,9/21,2 (bukan 70/20/10) ditulis terbuka beserta alasannya di 3.4. Bagian berlatar kuning = data belum ada: hasil E4, FPS, uji video, uji real-time, uji folder, spesifikasi laptop, model final.
- Temuan dari data: E3 berhenti dini di epoch 92 (terbaik epoch 62, 43 menit); E1 dan E2 100 epoch (terbaik 73 dan 83, sekitar 20 menit). Uji foto awal dijalankan dengan imgsz bawaan aplikasi 640, padahal E3 dilatih 960.

- Keputusan 2026-12-19 (peneliti, atas permintaan sendiri): sisi Garuda Rp100/Rp200/Rp500 dibaca nominalnya lewat UKURAN koin pada jarak kamera yang sama, dan data internet dipakai secukupnya untuk Rp200 dan Rp500. Ini menggantikan keputusan 11 Des (ukuran ditolak dosen) dan 12 Des (foto internet tidak dipakai). PERLU DIKONFIRMASI KE DOSEN; tulis alasannya di BAB III dan keterbatasannya di BAB V.
  Dasar dari data sendiri (kotak label foto Roboflow v1, jarak "jauh" = lebar kotak < 0,18 lebar foto, sekitar 60% foto): median lebar koin Rp100 0,116, Rp200 0,126, Rp500 0,136, Rp1000 0,120. Rasio Rp200:Rp500 = 0,926 sama dengan 25 mm : 27 mm. Rasio Rp100:Rp500 = 0,85 (sekitar 23 mm, bukan 20 mm; ukur ulang). Foto "dekat" (mendekat di 10 detik terakhir atau zoom) berlebar 0,25 sampai 0,42, sehingga petunjuk ukuran hilang.
  Temuan: sintetis E4 menempelkan koin berukuran ACAK (8 sampai 35% sisi pendek, sampai 2,5 kali), sehingga menghapus petunjuk ukuran. Ini kemungkinan ikut menjelaskan E4 lebih buruk daripada E1 di uji (rp100 0,488, rp200 0,746).
  E5 (`notebooks/Latih_YOLOv13_Koin_Colab_E5.ipynb`): E1 + 120 citra internet sisi Garuda (Chandras, Roboflow Universe, kelas e1999/e2003; 40 koin dipilih manual dari 225) yang latar, warna, dan cahayanya disamakan dengan foto sendiri dan berskala tetap (rasio di atas), TANPA sintetis acak E4, dan foto latih close-up sisi Garuda dibuang (18 foto). Val dan uji tetap foto sendiri. Berkas: `dataset/internet_garuda/garuda_secukupnya.zip`, dibuat oleh `scripts/samakan_data_internet.py`.
  Keterbatasan: selisih ukuran hanya sekitar 8%; hanya benar pada jarak kamera yang sama dan tanpa zoom (sekitar 15 cm); Rp500 Garuda internet hanya 6 koin bersih; sebagian foto internet berwatermark situs lain; E5 belum dilatih.
  Temuan tambahan 2026-12-19: semua latihan E1 sampai E4 memakai augmentasi bawaan YOLO `scale=0.5` (ukuran gambar diacak 50 sampai 150%), yang menghapus petunjuk ukuran antar nominal (selisih hanya sekitar 8%). E5 memakai `scale=0.05`. Bila E5 tidak lebih baik dari E1 di uji, bandingkan juga E1 dengan `scale=0.05` saja untuk memisahkan pengaruh data internet dan pengaruh skala.
- Keputusan 2026-12-19 (peneliti ingin akurat di SEMUA jarak kamera): ukuran hanya bermakna bila skala foto diketahui. Dibuat penanda skala ArUco 40 mm (`app/marka_skala.png`, cetak A4 100%) dan modul `app/skala.py`: skala piksel per mm dihitung per foto, diameter tiap koin dalam mm digabung dengan peluang model (Bayes). Uji tiruan: skala 2,5 sampai 12 piksel per mm, Rp100/Rp200/Rp500 sisi Garuda terbaca benar semua. E6 (`notebooks/Latih_YOLOv13_Koin_Colab_E6.ipynb`): 5 kelas (sisi_garuda sendiri), augmentasi bawaan, semua foto dipakai; nominal sisi Garuda diputuskan aplikasi dari ukuran. Tanpa penanda: sisi Garuda "BALIK koin". E5 (skala tetap, tanpa penanda) hanya untuk jarak kamera yang sama.
  Belum diuji pada foto nyata (hanya gambar tiruan). Diameter di `skala.py` (23/25/27 mm) harus diukur dengan jangka sorong. Penanda harus utuh dan rata di foto; koin terpotong tepi bingkai tidak dikoreksi. Ukuran tetap dikonfirmasi ke dosen (keputusan 11 Des menolaknya).

