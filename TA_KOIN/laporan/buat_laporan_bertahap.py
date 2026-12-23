"""buat_laporan_bertahap.py: laporan TA yang disusun pelan-pelan, satu paragraf per persetujuan.

Dijalankan dari folder TA_KOIN/:   python laporan/buat_laporan_bertahap.py
Hasil: laporan/draf/Laporan_TA_Koin_bertahap.docx  (berkas kerja; BUKAN berkas akhir)

Aturan isi:
- Kutipan jurnal ditempel PERSIS seperti yang di-stabilo di PDF jurnal, tanpa parafrase.
  Parafrase hanya dilakukan setelah peneliti memerintahkannya.
- 1 paragraf = 1 jurnal = 1 sitasi di akhir paragraf.
Format (margin, font, spasi, sampul) memakai fungsi dari buat_laporan.py.
"""
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buat_laporan as bl  # noqa: E402

bl.JUDUL = ("PENGEMBANGAN APLIKASI PENGENALAN NOMINAL DAN PENGHITUNG TOTAL UANG LOGAM RUPIAH "
            "PADA GAMBAR DAN VIDEO MENGGUNAKAN YOLOv13")
OUT = Path(__file__).resolve().parent / "draf" / "Laporan_TA_Koin_bertahap.docx"

# Paragraf 1.1 (jurnal: Utomo, 2022, hlm. 189, bagian 1 Pendahuluan, paragraf pertama).
# Tiga kalimat pertama = stabilo jurnal/Utomo2022_stabilo.pdf; dua kalimat berikutnya (Wibawa & Saputri, 2026,
# hlm. 6585, 1 Pendahuluan, paragraf pertama) = stabilo jurnal/Wibawa2026_stabilo.pdf. Paragraf 1 memakai 2 jurnal.
# Paragraf 1.1 pertama: PARAFRASE atas perintah peneliti. Sumber kalimat asli (stabilo): jurnal/Utomo2022_stabilo.pdf [1] dan
# jurnal/Wibawa2026_stabilo.pdf [2]. Sitasi APA di akhir kalimat.
LATAR_P1 = ("Penghitungan jumlah objek secara manual, misalnya di dunia industri dan penelitian biologi sel, "
            "memerlukan waktu yang lama. Pekerjaan ini juga rentan salah karena manusia dapat mengalami kelelahan. "
            "Kesalahan hitung tersebut dapat menyebabkan jumlah produksi dalam pembukuan tidak konsisten, hasil "
            "analisis tidak akurat, dan kerugian lainnya (Utomo, 2022). "
            "Kemampuan mengenali nilai uang dengan cepat dan tepat sangat penting, terutama pada transaksi yang "
            "dilakukan langsung dalam waktu singkat. Kesulitan ini lebih terasa bagi penyandang keterbatasan "
            "penglihatan, karena penglihatan yang kurang membuat nilai uang lebih sulit dikenali (Wibawa & Saputri, 2026).")

# Paragraf 1.1 kedua-keempat: PARAFRASE atas perintah peneliti. Kalimat asli persis ada pada berkas stabilo:
# P2 jurnal/Ananda2025_stabilo.pdf [3] (hlm. 50, Hasil dan Pembahasan); P3 jurnal/Kinanti2024_stabilo.pdf [4]
# (hlm. 412, Metode Penelitian); P4 jurnal/Sihombing2024_stabilo.pdf [5] (hlm. 5904, Kesimpulan dan Saran).
# Sitasi APA di akhir paragraf. Singkatan: kepanjangan dahulu, lalu singkatan (YOLO didefinisikan pada P2).
# Paragraf 1.1 kedua (pentingnya AI): KUTIPAN PERSIS dari Putri & Ardiansyah (2023), Jurnal Sains dan Informatika 9(2), 137-146,
# doi 10.34128/jsi.v9i2.649, PDF hlm. 2 (hlm. jurnal 138), 1 Pendahuluan, dua kalimat pertama. Aturan dilonggarkan peneliti:
# sitasi penulis lain di dalam kalimat (angka [1]-[7]) dibuang dari teks, sumber yang dibaca langsung = Putri & Ardiansyah.
# Ejaan "Kecerdasaan" mengikuti sumber. Bukti: jurnal/Putri2023_stabilo.pdf. Pengganti Ananda dkk. (2025) yang tidak tentang AI.
LATAR_P2 = ("Beberapa tahun belakangan, kemajuan kecerdasan buatan atau _/artificial intelligence_/ (AI) telah berdampak "
            "pada banyak bidang seperti bisnis, pertanian, kesehatan, manufaktur, pendidikan, dan lainnya (Putri & Ardiansyah, 2023).")
# 2.2 Artificial Intelligence (SEMENTARA, kuning): kalimat definisi Putri & Ardiansyah (2023), kalimat 1 Pendahuluan, persis.
AI_P1 = ("Kecerdasaan buatan/_/Artificial Intelligence_/ (AI) merupakan sistem _/Machine-Based_/ yang mampu membuat sebuah "
         "rekomendasi, prediksi, diagnosa yang sama seperti manusia (Putri & Ardiansyah, 2023).")

LATAR_P3 = ("Citra pada penelitian terdahulu diambil dengan kamera peneliti menggunakan pengaturan yang sama sehingga "
            "tidak memerlukan tahap _/preprocessing_/. Kondisi ini sekaligus menunjukkan kelebihan _/deep learning_/ "
            "(DL) dan YOLO, yaitu ekstraksi fitur yang biasanya dilakukan pada tahap _/preprocessing_/ sudah "
            "dikerjakan otomatis oleh model (Kinanti dkk., 2024).")

LATAR_P4 = ("Model YOLOv8 yang diusulkan pada penelitian terdahulu mampu mengenali uang kertas dengan presisi, nilai "
            "F1, dan _/recall_/ yang tinggi. Tingkat keakuratan model ini juga tinggi pada pengujian gambar (Sihombing dkk., 2024).")


# 1.2 Rumusan Masalah: satu paragraf (bukan daftar nomor), diambil dari judul dan latar belakang; tanpa sitasi.
RUMUSAN = ("Berdasarkan latar belakang tersebut, rumusan masalah dalam penelitian ini adalah bagaimana mengembangkan "
           "aplikasi yang dapat mengenali nominal uang logam rupiah pada gambar dan video menggunakan YOLO versi 13 "
           "(YOLOv13), bagaimana aplikasi tersebut menghitung total nilai uang logam yang terdeteksi, dan seberapa "
           "baik kinerja model YOLOv13 dalam mengenali nominal uang logam berdasarkan metrik evaluasi _/precision_/, "
           "_/recall_/, dan _/mean average precision_/ (mAP).")


# 1.3 Batasan Masalah: daftar bernomor, didahului kalimat yang diakhiri ":" (aturan penulisan). Isi mengikuti
# catatan keputusan proyek (docs/00_catatan_keputusan.md) dan butir lama buat_laporan.py.
BATASAN_PEMBUKA = "Agar penelitian terarah, batasan masalah ditetapkan sebagai berikut:"
BATASAN = [
    "Penelitian dibatasi pada 19 koin rupiah milik peneliti, yaitu Rp100, Rp200, Rp500, dan Rp1000.",
    "Model yang digunakan adalah YOLOv13-S dengan lima kelas, yaitu rp100, rp1000, rp200, rp500, dan sisi_garuda.",
    "Data dibuat sendiri dari rekaman video kamera ponsel dengan satu koin di atas kertas HVS putih dan kamera "
    "menghadap tegak lurus ke bawah pada jarak sekitar 15 cm.",
    "Nominal dikenali dari tampilan visual koin, bukan dari ukurannya.",
    "Sisi Garuda pada koin Rp100, Rp200, dan Rp500 desain lama tidak memuat angka nominal, sehingga dikenali sebagai "
    "kelas sisi_garuda, tidak dijumlahkan, dan pengguna diminta membalik koin.",
    "Total yang dihitung adalah jumlah nilai koin yang terdeteksi pada satu bingkai dengan jumlah koin 1 sampai 3.",
    "Uang kertas, koin asing, koin dengan desain di luar data penelitian, koin bertumpuk, dan deteksi koin palsu "
    "tidak termasuk dalam penelitian ini.",
]

# 1.4 Tujuan, 1.5 Manfaat, 1.6 Sistematika: tulisan sendiri (tanpa sitasi), disinkronkan dengan judul dan 1.2 Rumusan Masalah.
# Daftar memakai penomoran otomatis Word (bukan ketikan angka). 1.3 dan 1.4 masih SEMENTARA sampai aplikasi final.
TUJUAN_PEMBUKA = "Tujuan dari penelitian ini adalah sebagai berikut:"
TUJUAN = [
    "Mengembangkan aplikasi yang dapat mengenali nominal uang logam rupiah pada gambar dan video menggunakan YOLOv13.",
    "Menghitung total nilai uang logam rupiah yang terdeteksi oleh aplikasi.",
    "Mengetahui kinerja model YOLOv13 dalam mengenali nominal uang logam rupiah berdasarkan _/precision_/, "
    "_/recall_/, dan _/mean average precision_/ (mAP).",
]

MANFAAT_PEMBUKA = "Manfaat dari penelitian ini adalah sebagai berikut:"
MANFAAT = [
    "Bagi pengguna, aplikasi membantu mengenali nominal dan menghitung total nilai uang logam dengan lebih cepat "
    "daripada penghitungan manual.",
    "Bagi bidang akademik, penelitian ini menjadi contoh penerapan YOLOv13 pada pengenalan uang logam rupiah "
    "beserta hasil evaluasinya.",
    "Bagi peneliti, penelitian ini menjadi sarana menerapkan pengetahuan _/computer vision_/ dan _/deep learning_/ "
    "mulai dari pengumpulan data sampai pengembangan aplikasi.",
]

SISTEMATIKA_PEMBUKA = "Laporan ini disusun dalam lima bab dengan sistematika sebagai berikut:"
SISTEMATIKA = [
    ("BAB I PENDAHULUAN", "Berisi latar belakang, rumusan masalah, batasan masalah, tujuan, manfaat, dan sistematika "
                          "penulisan."),
    ("BAB II TINJAUAN PUSTAKA", "Berisi penelitian terdahulu dan teori yang mendasari penelitian."),
    ("BAB III METODOLOGI PENELITIAN", "Berisi tahapan penelitian, pengumpulan dan pengolahan dataset, pelatihan "
                                      "model YOLOv13, pengembangan aplikasi, dan metode pengujian."),
    ("BAB IV HASIL DAN PEMBAHASAN", "Berisi hasil pelatihan, hasil pengujian model dan aplikasi pada gambar dan "
                                    "video, serta pembahasannya."),
    ("BAB V PENUTUP", "Berisi kesimpulan dan saran."),
]


def daftar_otomatis(doc, butir, judul_tebal=False):
    """Daftar bernomor dengan penomoran otomatis Word; tiap daftar dimulai lagi dari 1."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm
    st = doc.styles["List Number"]
    num_id = st.element.pPr.numPr.numId.val
    numbering = doc.part.numbering_part.element
    abs_id = next(n for n in numbering.findall(qn("w:num")) if n.get(qn("w:numId")) == str(num_id)) \
        .find(qn("w:abstractNumId")).get(qn("w:val"))
    baru = max(int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))) + 1
    num = OxmlElement("w:num"); num.set(qn("w:numId"), str(baru))
    a = OxmlElement("w:abstractNumId"); a.set(qn("w:val"), abs_id); num.append(a)
    ov = OxmlElement("w:lvlOverride"); ov.set(qn("w:ilvl"), "0")
    so = OxmlElement("w:startOverride"); so.set(qn("w:val"), "1"); ov.append(so); num.append(ov)
    numbering.append(num)
    for b in butir:
        p = doc.add_paragraph(style="List Number")
        pPr = p._p.get_or_add_pPr()
        np_ = OxmlElement("w:numPr")
        il = OxmlElement("w:ilvl"); il.set(qn("w:val"), "0"); np_.append(il)
        ni = OxmlElement("w:numId"); ni.set(qn("w:val"), str(baru)); np_.append(ni)
        pPr.append(np_)
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.alignment = bl.J if hasattr(bl, "J") else p.alignment
        if isinstance(b, tuple):
            bl.set_font(p.add_run(b[0] + ": "), bold=True)
            bl.tulis(p, b[1])
        else:
            bl.tulis(p, b)


# BAB II 2.1 Penelitian Terdahulu: sel tabel disalin PERSIS dari paper (bukan parafrase); istilah asing diberi markup miring.
# Baris 1: Ananda dkk. (2025), Metode = hlm. 4 (3 Metode Penelitian), Hasil = hlm. 6 (Kesimpulan). Bukti: jurnal/Ananda2025.pdf.
TERDAHULU_KOLOM = ["No", "Judul", "Peneliti", "Metode", "Hasil"]
TERDAHULU = [
    ["1", "Sistem Deteksi Nominal Uang Rupiah untuk Tunanetra Berbasis YOLOv8 dan Streamlit",
     "Ananda dkk. (2025)",
     "Model YOLOv8 yang digunakan berasal dari implementasi resmi Ultralytics (repositori GitHub/package ultralytics), "
     "dengan berkas konfigurasi (.yaml) yang disesuaikan untuk tujuh kelas nominal Rupiah dari Rp1.000 hingga "
     "Rp100.000 dan total 129 lapisan konvolusional. Pada tahap pelatihan, citra diubah ke ukuran 640×640 piksel, "
     "jumlah _/epoch_/ ditetapkan 100, dan _/batch size_/ 16 disesuaikan dengan kapasitas perangkat.",
     "Penelitian ini menyimpulkan bahwa sistem pendeteksi nominal uang Rupiah berbasis YOLOv8 yang dikembangkan, "
     "dengan alur kerja mulai dari pengumpulan dan pelabelan dataset Rupiah emisi 2022 di Roboflow hingga "
     "implementasi antarmuka web menggunakan Streamlit dengan output suara, mampu mendeteksi dan mengklasifikasikan "
     "nominal uang kertas secara otomatis dan _/real-time_/ dengan kinerja yang baik berdasarkan metrik "
     "_/precision_/, _/recall_/, F1-_/score_/, dan _/mean Average Precision_/ (mAP), sehingga layak dipertimbangkan "
     "sebagai prototipe alat bantu pengenalan uang bagi penyandang disabilitas netra."],
    # Baris 2: Sihombing dkk. (2024); Metode = PDF hlm. 2 (3 Metode Penelitian), Hasil = PDF hlm. 5 (5 Kesimpulan dan Saran).
    # Bukti: jurnal/Sihombing2024_tabel_stabilo.pdf (ejaan "Tingkat" mengikuti sumber).
    ["2", "Implementasi YOLO V8 untuk Mendeteksi Mata Uang Rupiah Emisi Tahun 2022 Ber-output Audio",
     "Sihombing dkk. (2024)",
     "Model YOLOv8 yang dipilih terdiri dari 214 lapisan konvolusional. Pada dataset terdapat 350 gambar yang "
     "terbagi menjadi tujuh folder, yaitu folder setiap mata uang.",
     "Model YOLOv8 yang telah diajukan mampu mengidentifikasi uang kertas dengan Tingkat presisi, nilai F-1 dan "
     "_/recall_/ yang tinggi. Kinerja model ini mencapai Tingkat keakuratan yang tinggi pada pengujian gambar."],
    # Baris 3: Wibawa & Saputri (2026); Metode = PDF hlm. 5-6 (3.4 dan 4.1), Hasil = PDF hlm. 7-8 (4.3 dan 4.4).
    # Bukti: jurnal/Wibawa2026_tabel_stabilo.pdf. Catatan: penelitian ini klasifikasi (bukan deteksi objek), data uji internal.
    ["3", "Analisis Performa Arsitektur _/Vision Transformer_/ dalam Deteksi Nominal Mata Uang Rupiah",
     "Wibawa & Saputri (2026)",
     "Dalam penelitian ini, model _/Vision Transformer_/ diterapkan menggunakan pendekatan _/transfer learning_/ untuk "
     "membuat proses pelatihan lebih efisien dan memungkinkan model beradaptasi dengan lebih baik terhadap dataset "
     "penelitian. Dataset ini terdiri dari 1.400 gambar yang dikelompokkan ke dalam 7 kelas nominal, yakni Rp1.000, "
     "Rp2.000, Rp5.000, Rp10.000, Rp20.000, Rp50.000, dan Rp100.000. Model dilatih selama 10 _/epoch_/.",
     "Angka _/accuracy_/, _/precision_/, _/recall_/, dan F1-_/score_/ masing-masing mencapai 1,0000. Hasil ini "
     "menunjukkan bahwa pada data pengujian internal, model mampu mengklasifikasikan semua citra ke dalam kategori "
     "yang tepat. Temuan ini krusial karena menunjukkan bahwa meskipun performa model sangat baik dalam evaluasi "
     "internal, model tetap memiliki keterbatasan ketika menghadapi citra dengan kondisi visual yang kurang ideal."],
    # Baris 4: Utomo (2022); Metode = PDF hlm. 4, Hasil = PDF hlm. 8-9. Bukti: jurnal/Utomo2022_tabel_stabilo.pdf.
    # Catatan: koin NTD (bukan rupiah), tanpa deep learning (intensitas cahaya baris).
    ["4", "Penghitung Jumlah Tumpukan dan Penentu Tipe Koin Berdasarkan Intensitas Cahaya Baris",
     "Utomo (2022)",
     "Data citra yang dikumpulkan sebanyak 70 file dan isi setiap file adalah citra pemotongan tumpukan koin dari 1 "
     "hingga 20 koin jenis 1 NTD, 5 NTD, dan 10 NTD. Ada juga 1 hingga 10 koin dalam jenis 50 NTD. Data percobaan "
     "dibuat dengan mengambil gambar melalui kamera 3 MP.",
     "Nilai dari tumpukan koin dapat dideteksi dengan akurasi 98,9%. Hasil yang terbaik dicapai dengan menggunakan "
     "Prob(DISTANCE)*Prob(G-B) yang menghasilkan akurasi sebesar 88,6%."],
    # Baris 5: Kinanti dkk. (2024); Metode = PDF hlm. 2 dan 7, Hasil = PDF hlm. 8 (Kesimpulan). Bukti: jurnal/Kinanti2024_tabel_stabilo.pdf.
    # Penulis pertama mengikuti halaman judul PDF (Alicia Kinanti); metadata situs menaruh Mas Aly Afandi lebih dulu, perlu dipastikan.
    ["5", "Deteksi Objek Bahasa Isyarat Alfabet BISINDO Menggunakan _/Deep Learning_/ dan Arsitektur YOLO",
     "Kinanti dkk. (2024)",
     "Pada penelitian ini dataset diperoleh dari Kaggle dan foto pribadi yang diambil dengan menggunakan kamera "
     "Android. Pada penelitian ini, proses pengujian dilakukan sebanyak 78 kali, dimana masing-masing alfabet akan "
     "diuji 3 kali untuk tiap hurufnya.",
     "Berdasarkan data hasil dari penelitian yang dilakukan, didapatkan kesimpulan bahwa arsitektur YOLOv4 dapat "
     "digunakan untuk mengidentifikasi gambar alfabet huruf BISINDO dengan baik. Pada penelitian ini model yang "
     "dibangun berdasarkan konsep _/deep learning_/ dan pemanfaatan YOLOv4 mampu untuk mendeteksi alfabet BISINDO "
     "dengan baik dan akurat sehingga dapat digunakan untuk membantu kelompok kaum tuna wicara dalam berkomunikasi "
     "dengan kaum dengar."],
    # Baris 6: Utami dkk. (2024), Techno.Com 23(2), 350-361, doi 10.62411/tc.v23i2.10317; Metode = PDF hlm. 2 dan 4, Hasil = PDF hlm. 10.
    # Bukti: jurnal/Utami2024_tabel_stabilo.pdf.
    ["6", "Pengenalan Objek Menggunakan YOLO pada Alat Bantu Tunanetra Berbasis Raspberry Pi",
     "Utami dkk. (2024)",
     "Penelitian ini dikembangkan menggunakan algoritma YOLOv4 dan YOLOv4-Tiny yang sudah dilatih hingga menjadi "
     "sebuah model yang diletakkan ke dalam Raspberry Pi 4b. Pada saat pelatihan, total dataset yang digunakan "
     "adalah 1682 dataset yang terdiri dari 841 dataset gambar dan 841 dataset berisi titik koordinat objek yang "
     "ada pada gambar.",
     "Pengenalan objek menggunakan algoritma YOLO melalui _/webcam_/ dapat dilakukan dengan baik. Hasil akurasi "
     "menggunakan mAP yang didapatkan setelah pelatihan pada model YOLOv4 yaitu sebesar 99,74%, sedangkan pada model "
     "YOLOv4-Tiny didapatkan nilai mAP sebesar 67,78%."],
]




# 2.3 Machine Learning dan Deep Learning, paragraf 1: KUTIPAN PERSIS dari Indraswari dkk. (2022), Techno.Com 21(2), 378-389,
# doi 10.33633/tc.v21i2.6162; PDF hlm. 6 (jurnal hlm. 383), bagian 2.3 Transfer Learning, paragraf pertama (seluruh paragraf tanpa
# sitasi penulis lain). Bukti: jurnal/Indraswari2022_stabilo.pdf.
DL_P1 = ("Secara umum, metode _/deep learning_/ memiliki kelemahan yaitu membutuhkan _/dataset_/ berukuran besar agar "
         "dapat memberikan performa yang baik. Hal ini karena apabila menggunakan _/dataset_/ berukuran kecil, metode "
         "_/deep learning_/ kesulitan untuk mendapatkan informasi yang cukup mengenai variasi data dan tidak dapat "
         "mempelajari fitur yang membedakan kelas-kelas pada data (Indraswari dkk., 2022).")


# 2.2 Artificial Intelligence: DITARIK sementara. Kalimat 'AI adalah cabang ilmu komputer...' (Wajdi & Hajiri, 2024) disandarkan ke Putri & Ardiansyah (2023), tetapi TIDAK ditemukan di paper Putri (jurnal/Putri2023.pdf). Menunggu keputusan peneliti.


# 2.6 Dataset dan Anotasi: KUTIPAN PERSIS, Saputro dkk. (2026), Techno.Com 25(3), 1042-1152, doi 10.62411/tc.v25i3.16979,
# PDF hlm. 5-6 (3.2 Hasil Anotasi dan Pre-processing Dataset), kalimat 1 dan 3; paragraf sumber tanpa sitasi penulis lain.
# Bukti: jurnal/Saputro2026_stabilo.pdf.
DATA_P1 = ("Tahap anotasi dan _/pre-processing_/ dilakukan untuk menghasilkan _/dataset_/ yang siap digunakan pada proses "
           "pelatihan model YOLO. Hasil anotasi disimpan dalam format YOLO (.txt) yang memuat informasi _/class ID_/, "
           "koordinat titik tengah objek (_/x-center_/ dan _/y- center_/), serta ukuran _/bounding box_/ (_/width_/ dan "
           "_/height_/) dalam bentuk koordinat yang telah dinormalisasi (Saputro dkk., 2026).")

# 2.7 Tools dan Framework: KUTIPAN PERSIS, Sopian dkk. (2024), Jurnal Teknologi Informatika dan Komputer MH. Thamrin 10(2),
# 720-733, doi 10.37012/jtik.v10i2.2395, PDF hlm. 5; paragraf sumber tanpa sitasi (sitasi Zulkhaidi 2019 ada di paragraf
# SEBELUMNYA, terpisah). Aplikasi TA memakai OpenCV (app/app_koin.py: import cv2). Bukti: jurnal/Sopian2024_stabilo.pdf.
TOOLS_P1 = ("OpenCV adalah pustaka _/open-source_/ yang sangat populer untuk _/computer vision_/. Pustaka ini menyediakan "
            "berbagai fungsi untuk pemrosesan gambar, deteksi objek, dan analisis video, yang membuatnya ideal untuk "
            "aplikasi deteksi _/real-time_/ (Sopian dkk., 2024).")

# 2.8 Metode Evaluasi Model. Tiap paragraf = 1 jurnal, KUTIPAN PERSIS, paragraf sumber tanpa sitasi penulis lain.
# P1: Dharmasaputra & Hartato (2025), JAIC 9(5), 2310-2319, doi 10.30871/jaic.v9i5.10873, PDF hlm. 5 (hlm. 2314), kalimat 2-4.
#     Judul di PDF berbahasa Inggris; judul Crossref "Pengujian YOLOv8 dan Centroid Tracking ..."; isi berbahasa Indonesia.
# P2: Aprilyanto & Rahmadewi (2025), JATI 9(3), 5430-5437, doi 10.36040/jati.v9i3.13605, PDF hlm. 5, 3.6 d. F1 Score,
#     kalimat 2-4 (kalimat 1 merujuk "Persamaan 4" sehingga tidak dipakai; butir Precision/Recall bersitasi [17], tidak dipakai).
# P3: Bhaskoro dkk. (2024), JTRM 6(1), 13-28, doi 10.48182/jtrm.v6i1.114, PDF hlm. 11 (3.2.3). Judul PDF "Sistem Pemeriksaan
#     Jumlah Fisik Botol Kaca Berbasis Citra pada Proses Pengepakan Manufaktur Industri" (Crossref memuat judul lain).
EVAL_P1 = ("Evaluasi dilakukan menggunakan beberapa metrik utama, yaitu _/Precision_/ (P), _/Recall_/ (R), _/F1-Score_/, "
           "mAP@0.5, dan mAP@0.5–0.95. _/Precision_/ menggambarkan tingkat ketepatan model dalam melakukan prediksi positif "
           "yang benar, atau seberapa banyak dari semua deteksi kendaraan yang benar-benar akurat, sedangkan _/Recall_/ "
           "mengukur seberapa besar proporsi kendaraan yang berhasil terdeteksi dari keseluruhan objek yang seharusnya "
           "terdeteksi dalam data. Sedangkan _/F1-Score_/, yang menggabungkan _/Precision_/ dan _/Recall_/, menilai "
           "keseimbangan antara ketepatan dan kemampuan deteksi (Dharmasaputra & Hartato, 2025).")
EVAL_P2 = ("_/F1 Score_/ mencapai nilai optimal apabila model memiliki _/precision_/ dan _/recall_/ yang tinggi. Nilai terbaik "
           "_/F1 Score_/ adalah 1.0, sedangkan nilai terendahnya adalah 0.0. _/F1 Score_/ sering digunakan pada _/dataset_/ "
           "yang menghadapi masalah ketidakseimbangan, yaitu ketika jumlah _/False Negative_/ (FN) dan _/False Positive_/ "
           "(FP) tidak sebanding (Aprilyanto & Rahmadewi, 2025).")
EVAL_P3 = ("FPS adalah jumlah banyaknya _/frame_/ yang dimuat dalam satu detik. Proses deteksi objek pada video "
           "memperhatikan banyaknya FPS dikarenakan video merupakan kumpulan _/frame_/ yang disatukan, sehingga apabila "
           "FPS dari video tinggi maka hasil pemutaran video akan berjalan lancar dan tidak mengganggu proses perhitungan "
           "objek karena posisi dari titik x pada _/bounding box_/ per _/frame_/ sangat mempengaruhi hasil perhitungan pada "
           "sistem alat ini (Bhaskoro dkk., 2024).")


# BAB III METODOLOGI PENELITIAN: tulisan sendiri (tanpa sitasi), angka hanya dari data proyek (docs/ dan jawaban peneliti).
# 3.2 P1 perangkat keras: Colab T4 (docs/00_catatan_keputusan.md), laptop Intel Core i5 gen 10 + MX330 + 8 GB (peneliti, 2026-12-22),
# Redmi Note 14 untuk merekam (peneliti).
KEB_P1 = ("Penelitian ini memakai dua perangkat keras. Pelatihan model dilakukan di _/Google Colab_/ dengan GPU NVIDIA T4. "
          "Aplikasi dikembangkan dan diuji di laptop berprosesor Intel Core i5 generasi ke-10 dengan GPU NVIDIA MX330 dan "
          "memori 8 GB. Video untuk data penelitian direkam dengan ponsel Redmi Note 14.")

# 3.3 P1: tulisan sendiri; 19 koin (Rp100 5, Rp200 2, Rp500 6, Rp1000 6) dan 38 video (dataset/pembagian_70_20_10.csv, 2 video per koin);
# definisi sisi: docs/09_istilah_sisi.md. Durasi video sengaja tidak ditulis (angka lama dinyatakan tidak benar oleh peneliti).
DATA3_P1 = ("Dataset dikumpulkan sendiri dari 19 koin rupiah milik peneliti, yaitu 5 koin Rp100, 2 koin Rp200, 6 koin Rp500, "
            "dan 6 koin Rp1000. Setiap koin direkam dalam dua video, satu untuk sisi nominal (sisi yang memuat angka nominal) "
            "dan satu untuk sisi sebaliknya. Sisi sebaliknya berupa sisi Garuda (lambang Garuda dan tulisan BANK INDONESIA) "
            "pada koin Rp100, Rp200, dan Rp500 emisi 2003, atau gambar tokoh dan angklung pada koin lainnya. Dengan demikian "
            "terkumpul 38 video.")

# Penanda tempat gambar dokumentasi (latar kuning di docx = gambar BELUM ada, tunggu dari peneliti / dibuat kemudian).
GAMBAR3 = {
    "3.1": ["Gambar 3.1. Diagram alur tahapan penelitian (dibuat dari tahapan yang sudah disetujui)"],
    "3.3": ["Gambar 3.2. Foto susunan perekaman: ponsel, kertas HVS putih, lampu, dan koin",
            "Gambar 3.3. Contoh koin sisi nominal dan sisi Garuda pada dataset",
            "Gambar 3.4. Contoh frame hasil ekstraksi video"],
    "3.6": ["Gambar 3.5. Contoh anotasi kotak pembatas pada koin di Roboflow"],
    "3.8": ["Gambar 3.6. Tangkapan layar proses pelatihan model di Google Colab"],
    "3.9": ["Gambar 3.7. Diagram alur aplikasi (kamera/gambar/video, deteksi, penjumlahan nominal)"],
    "3.10": ["Gambar 3.8. Foto susunan pengujian aplikasi dengan kamera"],
}
TABEL3 = {"3.4": "Tabel 3.1. Pembagian dataset per koin (data pembagian final dari peneliti, belum dimasukkan)"}

# 3.3 P2 dan P3: kondisi rekam dari peneliti (2026-12-22): HVS putih, 15 cm, kamera tetap, lampu putih di atas, koin dipindah
# tiap 5 detik (tengah, atas, kanan, bawah, kiri, tengah) lalu diputar 360 derajat. P3: scripts/video_ke_foto.py (OpenCV, frame buram
# dilewati lewat Laplacian); 302 foto, 1 koin per foto (docs/00_catatan_keputusan.md, cek Roboflow).
DATA3_P2 = ("Setiap video merekam satu koin yang diletakkan di atas kertas HVS putih. Kamera ponsel dipasang tetap dan diarahkan "
            "tegak lurus ke bawah dari jarak sekitar 15 cm, dengan lampu putih di atas koin. Koin dipindahkan setiap 5 detik ke "
            "posisi yang berbeda, yaitu tengah, atas, kanan, bawah, kiri, lalu kembali ke tengah, kemudian diputar 360 derajat. "
            "Koin tidak bertumpuk dan tidak tertutup jari. Kedua sisi koin direkam dengan cara yang sama.")
DATA3_P3 = ("Foto diambil dari video dengan program Python yang memakai pustaka _/OpenCV_/. Program menyimpan gambar diam "
            "(_/frame_/) dari setiap video dan melewati _/frame_/ yang buram, yang dinilai dari ketajaman Laplacian. Dari 38 video "
            "diperoleh 302 foto, dan setiap foto memuat satu koin.")

# 3.4: pembagian per koin 12/3/4 dan 190/48/64 foto (Roboflow v1, catatan keputusan; folder test di Drive terverifikasi 64 foto dari R100-04, R200-02, R500-04, R1000-05)
SPLIT3_P1 = ("Dataset dibagi menjadi data latih (_/train_/), data validasi (_/valid_/), dan data uji (_/test_/) dengan target "
             "70%, 20%, dan 10%. Pembagian dilakukan per koin, bukan per foto, sehingga foto dari satu koin yang sama tidak masuk "
             "ke dua bagian yang berbeda. Cara ini mencegah model diuji dengan koin yang sudah dikenalnya saat dilatih.")
SPLIT3_P2 = ("Karena koin yang tersedia hanya 19, persentase target tidak dapat dicapai tepat. Hasil pembagian adalah 12 koin "
             "latih, 3 koin validasi, dan 4 koin uji, atau 190, 48, dan 64 foto (62,9%, 15,9%, dan 21,2%). Koin Rp200 hanya "
             "berjumlah dua, sehingga satu koin menjadi data latih, satu koin menjadi data uji, dan Rp200 tidak memiliki data validasi.")

BAB3 = ["3.1 Tahapan Penelitian", "3.2 Analisis Kebutuhan Sistem", "3.3 Pengumpulan Dataset", "3.4 Pembagian Dataset",
        "3.5 Preprocessing Data", "3.6 Anotasi Dataset", "3.7 Implementasi Algoritma YOLO", "3.8 Proses Training Model",
        "3.9 Pengembangan Aplikasi", "3.10 Skenario Pengujian", "3.11 Metode Evaluasi"]


def main():
    doc = Document()
    bl.atur_style(doc)
    bl.atur_halaman(doc.sections[0])
    bl.sampul(doc)

    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    bl.atur_halaman(sec)
    bl.nomor_halaman(sec)
    bl.bab(doc, "I", "PENDAHULUAN", baru=False)
    bl.sub(doc, "1.1 Latar Belakang")
    bl.isi(doc, LATAR_P1)
    from docx.enum.text import WD_COLOR_INDEX
    p2 = bl.isi(doc, LATAR_P2)  # SEMENTARA: distabilo kuning di laporan (sumber asli Manongga 2022 ditarik; cari pengganti)
    for r in p2.runs:
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    # (riwayat) 1.1 P2 KOSONG: Putri (sumber asli ditarik) dan Wajdi (paragraf penuh sitasi Siddhi dkk.) ditolak. Menunggu sumber bersih.
    # (riwayat) 1.1 P2 lama DICABUT: kalimat Putri & Ardiansyah (2023) milik penulis lain (Chen dkk.; Manongga dkk. 2022 = ditarik). Menunggu sumber baru.
    bl.isi(doc, LATAR_P3)
    bl.isi(doc, LATAR_P4)
    bl.sub(doc, "1.2 Rumusan Masalah")
    bl.isi(doc, RUMUSAN)
    bl.sub(doc, "1.3 Batasan Masalah")
    bl.isi(doc, BATASAN_PEMBUKA)
    daftar_otomatis(doc, BATASAN)
    bl.sub(doc, "1.4 Tujuan Penelitian")
    bl.isi(doc, TUJUAN_PEMBUKA)
    daftar_otomatis(doc, TUJUAN)
    bl.sub(doc, "1.5 Manfaat Penelitian")
    bl.isi(doc, MANFAAT_PEMBUKA)
    daftar_otomatis(doc, MANFAAT)
    bl.sub(doc, "1.6 Sistematika Penulisan")
    bl.isi(doc, SISTEMATIKA_PEMBUKA)
    daftar_otomatis(doc, SISTEMATIKA)

    bl.bab(doc, "II", "TINJAUAN PUSTAKA")
    bl.sub(doc, "2.1 Penelitian Terdahulu")
    bl.caption(doc, "Tabel", "2.1", "Penelitian terdahulu")
    bl.tabel(doc, [TERDAHULU_KOLOM] + TERDAHULU, [1.0, 3.4, 2.4, 3.6, 3.6], ukuran=10, tengah_dari=None)
    # 2.4 menunggu sumber (paragraf Wibawa 2.2 dicabut karena disandarkan ke [9], [10], [11]).
    bl.sub(doc, "2.2 Artificial Intelligence")
    from docx.enum.text import WD_COLOR_INDEX as _C
    for r in bl.isi(doc, AI_P1).runs:  # SEMENTARA: kuning (sumber asli Putri ditarik)
        r.font.highlight_color = _C.YELLOW
    bl.sub(doc, "2.3 Machine Learning dan Deep Learning")
    bl.isi(doc, DL_P1)
    bl.sub(doc, "2.4 Computer Vision")  # KOSONG: belum ada sumber bersih
    bl.sub(doc, "2.5 Algoritma YOLO")    # KOSONG: belum ada sumber bersih untuk semua butir
    for b in ("2.5.1 Pengertian YOLO", "2.5.2 Arsitektur YOLO", "2.5.3 Cara Kerja YOLO",
              "2.5.4 Versi YOLO yang Digunakan", "2.5.5 Kelebihan dan Kekurangan YOLO"):
        bl.sub(doc, b)
    bl.sub(doc, "2.6 Dataset dan Anotasi")
    bl.isi(doc, DATA_P1)
    bl.sub(doc, "2.7 Tools dan Framework yang Digunakan")
    bl.isi(doc, TOOLS_P1)
    bl.sub(doc, "2.8 Metode Evaluasi Model")
    bl.isi(doc, EVAL_P1)
    bl.isi(doc, EVAL_P2)
    bl.isi(doc, EVAL_P3)

    bl.bab(doc, "III", "METODOLOGI PENELITIAN")
    for jd in BAB3:
        bl.sub(doc, jd)
        no = jd.split()[0]
        if no == "3.2":
            bl.isi(doc, KEB_P1)
        if no == "3.3":
            bl.isi(doc, DATA3_P1)
            bl.isi(doc, DATA3_P2)
            bl.isi(doc, DATA3_P3)
        if no == "3.4":
            bl.isi(doc, SPLIT3_P1)
            bl.isi(doc, SPLIT3_P2)
        for g in GAMBAR3.get(no, []):
            bl.isi(doc, "[[" + g + "]]")
        if no in TABEL3:
            bl.isi(doc, "[[" + TABEL3[no] + "]]")

    OUT.parent.mkdir(exist_ok=True)
    doc.save(OUT)
    print("Tersimpan:", OUT)


if __name__ == "__main__":
    main()
