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
LATAR_P2 = ("Beberapa tahun belakangan, dampak dari kemajuan yang terjadi pada AI telah memasuki banyak "
            "bidang seperti Bisnis, Agrikultur, Kesehatan, Manufaktur, Pendidikan, dan lainnya (Putri & Ardiansyah, 2023).")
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

    OUT.parent.mkdir(exist_ok=True)
    doc.save(OUT)
    print("Tersimpan:", OUT)


if __name__ == "__main__":
    main()
