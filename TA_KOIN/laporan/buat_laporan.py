"""buat_laporan.py: membuat naskah laporan TA (Word) sesuai struktur dan format dokumen tugas.

    pip install python-docx
    python laporan/buat_laporan.py        (dijalankan dari folder TA_KOIN/)

Hasil: laporan/Laporan_TA_Koin_YOLO26.docx
Setelah dibuka di Word: klik kanan Daftar Isi/Gambar/Tabel lalu "Update Field".
Teks berlatar kuning = bagian yang belum diisi atau perlu dicek.
"""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FONT = "Times New Roman"
OUT = Path(__file__).resolve().parent / "Laporan_TA_Koin_YOLO26.docx"
C = WD_ALIGN_PARAGRAPH.CENTER
JUDUL = ("PENGEMBANGAN APLIKASI PENGENALAN NOMINAL DAN PENGHITUNG TOTAL UANG LOGAM RUPIAH "
         "SECARA REAL-TIME MENGGUNAKAN YOLO26")


# ------------------------------------------------------------------ format dasar
def set_font(run, size=12, bold=False, italic=False, kuning=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    if kuning:
        run.font.highlight_color = WD_COLOR_INDEX.YELLOW


def atur_style(doc):
    st = doc.styles["Normal"]
    st.font.name, st.font.size = FONT, Pt(12)
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.25)
    for nama, ukuran, rata in (("Heading 1", 14, C), ("Heading 2", 12, WD_ALIGN_PARAGRAPH.LEFT),
                               ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT)):
        h = doc.styles[nama]
        h.font.name, h.font.size, h.font.bold, h.font.italic = FONT, Pt(ukuran), True, False
        h.font.color.rgb = None
        rf = h.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:eastAsia", "w:ascii", "w:hAnsi"):
            rf.set(qn(a), FONT)
        h.paragraph_format.alignment = rata
        h.paragraph_format.line_spacing = 1.5
        h.paragraph_format.first_line_indent = Cm(0)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(6)
    from docx.enum.style import WD_STYLE_TYPE
    for label in ("Tabel", "Gambar"):
        k = doc.styles.add_style(f"Keterangan {label}", WD_STYLE_TYPE.PARAGRAPH)
        k.base_style = st
        k.paragraph_format.alignment = C
        k.paragraph_format.first_line_indent = Cm(0)
        k.paragraph_format.space_before = Pt(6)
        k.paragraph_format.space_after = Pt(6)
    cap = doc.styles["Caption"]
    cap.font.name, cap.font.size, cap.font.italic, cap.font.bold = FONT, Pt(12), False, False
    cap.font.color.rgb = None


def atur_halaman(section):
    """A4, margin kiri 4, atas 4, kanan 3, bawah 3 cm."""
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin, section.top_margin = Cm(4), Cm(4)
    section.right_margin, section.bottom_margin = Cm(3), Cm(3)


def field(paragraph, instr, tampil="[Klik kanan, Update Field]"):
    run = paragraph.add_run()
    for tag, attr in (("w:fldChar", "begin"), ("w:instrText", instr), ("w:fldChar", "separate")):
        el = OxmlElement(tag)
        if tag == "w:fldChar":
            el.set(qn("w:fldCharType"), attr)
        else:
            el.set(qn("xml:space"), "preserve")
            el.text = attr
        run._r.append(el)
    set_font(paragraph.add_run(tampil))
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    paragraph.add_run()._r.append(end)


def nomor_halaman(section, romawi=False):
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), "lowerRoman" if romawi else "decimal")
    pg.set(qn("w:start"), "1")
    section._sectPr.append(pg)
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = C
    p.paragraph_format.first_line_indent = Cm(0)
    field(p, "PAGE", "1")


def par(doc, teks="", rata=None, tebal=False, ukuran=12, indent=True, kuning=False):
    p = doc.add_paragraph()
    if rata is not None:
        p.alignment = rata
    if not indent:
        p.paragraph_format.first_line_indent = Cm(0)
    if teks:
        set_font(p.add_run(teks), ukuran, tebal, kuning=kuning)
    return p


def isi(doc, teks):
    """Paragraf isi; bagian di antara [[ dan ]] diberi latar kuning (perlu diisi/dicek)."""
    p = doc.add_paragraph()
    bagian = teks.split("[[")
    set_font(p.add_run(bagian[0]))
    for b in bagian[1:]:
        kuning, sisa = b.split("]]", 1)
        set_font(p.add_run("[" + kuning + "]"), kuning=True)
        set_font(p.add_run(sisa))
    return p


def daftar(doc, butir, bernomor=True):
    for i, b in enumerate(butir, 1):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.paragraph_format.left_indent = Cm(0.75)
        set_font(p.add_run(f"{i}.\t" if bernomor else "•\t"))
        set_font(p.add_run(b))


def bab(doc, nomor, nama, baru=True):
    if baru:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    h = doc.add_heading(level=1)
    r = h.add_run(f"BAB {nomor}")
    set_font(r, 14, True)
    r.add_break()
    set_font(h.add_run(nama), 14, True)


def sub(doc, teks, level=2):
    h = doc.add_heading(level=level)
    set_font(h.add_run(teks), 12, True)


def caption(doc, label, nomor, teks):
    """Keterangan bernomor per bab (mis. Tabel 2.1). Gaya terpisah agar Daftar Tabel/Gambar terisi otomatis."""
    p = doc.add_paragraph(style=f"Keterangan {label}")
    set_font(p.add_run(f"{label} {nomor} {teks}"))


def tabel(doc, baris, lebar):
    t = doc.add_table(rows=len(baris), cols=len(baris[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for c, w in enumerate(lebar):
        t.columns[c].width = Cm(w)
    tblW = t._tbl.tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW"); t._tbl.tblPr.append(tblW)
    tblW.set(qn("w:type"), "dxa"); tblW.set(qn("w:w"), str(int(sum(lebar) * 567)))
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); t._tbl.tblPr.append(layout)
    for r, row in enumerate(baris):
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.width = Cm(lebar[c])
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            if "[" in val:
                kiri, kanan = val.split("[", 1)
                set_font(p.add_run(kiri), 11, bold=(r == 0))
                set_font(p.add_run("[" + kanan), 11, kuning=True)
            else:
                set_font(p.add_run(val), 11, bold=(r == 0))
    return t


def placeholder(doc, teks):
    p = par(doc, "")
    set_font(p.add_run(f"[{teks}]"), kuning=True)


# ------------------------------------------------------------------ isi
def sampul(doc):
    par(doc, "TUGAS AKHIR", C, True, 14, False)
    par(doc, "", C, indent=False)
    par(doc, JUDUL, C, True, 14, False)
    for _ in range(4):
        par(doc, "", C, indent=False)
    par(doc, "[LOGO KAMPUS]", C, indent=False, kuning=True)
    for _ in range(4):
        par(doc, "", C, indent=False)
    par(doc, "Disusun oleh:", C, indent=False)
    par(doc, "[NAMA MAHASISWA]", C, True, indent=False, kuning=True)
    par(doc, "[NIM]", C, indent=False, kuning=True)
    for _ in range(3):
        par(doc, "", C, indent=False)
    par(doc, "PROGRAM STUDI TEKNIK INFORMATIKA", C, True, 14, False)
    for t in ("[FAKULTAS]", "[UNIVERSITAS]", "[KOTA]"):
        par(doc, t, C, True, 14, False, kuning=True)
    par(doc, "2026", C, True, 14, False)


def bab1(doc):
    bab(doc, "I", "PENDAHULUAN", baru=False)
    sub(doc, "1.1 Latar Belakang")
    isi(doc, "Uang logam masih digunakan dalam transaksi harian bernilai kecil, misalnya pada kasir toko, "
             "warung, dan pengelola kotak amal. Penghitungan sejumlah koin dengan nominal berbeda biasanya "
             "dilakukan secara manual: koin dipisahkan per nominal, dihitung, lalu nilainya dijumlahkan. Cara ini "
             "memerlukan waktu dan bergantung pada ketelitian orang yang menghitung. Kesulitan bertambah karena "
             "koin Rupiah yang beredar berasal dari beberapa emisi dengan desain berbeda untuk nominal yang sama, "
             "dan beberapa nominal memiliki warna serta ukuran yang mirip.")
    isi(doc, "Kecerdasan buatan, khususnya deep learning untuk computer vision, memungkinkan komputer mengenali "
             "objek dari citra dengan mempelajari pola visual langsung dari data, tanpa aturan ciri yang ditulis "
             "secara manual (LeCun dkk., 2015). Salah satu tugas utama computer vision adalah deteksi objek, yaitu "
             "menentukan jenis objek sekaligus letaknya pada citra dalam bentuk kotak pembatas (Zou dkk., 2023). "
             "Kemampuan ini sesuai untuk penghitungan koin, karena sistem perlu menemukan setiap koin dalam satu "
             "bingkai, mengenali nominalnya, lalu menjumlahkan nilainya.")
    isi(doc, "Algoritma YOLO (You Only Look Once) dipilih karena memproses seluruh citra dalam satu kali "
             "perhitungan jaringan, sehingga cepat dan cocok untuk deteksi real-time (Redmon dkk., 2016). "
             "Keluarga YOLO terus dikembangkan dengan peningkatan akurasi dan kecepatan pada setiap versi "
             "(Terven dkk., 2023). Penelitian ini menggunakan YOLO26 dari Ultralytics, yang menerapkan inferensi "
             "end-to-end tanpa tahap Non-Maximum Suppression (NMS) (Jocher dkk., 2026; Sapkota dkk., 2025). "
             "Varian yang digunakan adalah YOLO26s (small).")
    isi(doc, "Penelitian deteksi mata uang Rupiah dengan deep learning sebagian besar membahas uang kertas, "
             "misalnya untuk membantu penyandang low vision (Azhar dkk., 2021), perbandingan Faster R-CNN dan "
             "YOLOv5 (Hanif dkk., 2024), serta evaluasi beberapa versi YOLO pada uang kertas emisi 2022 "
             "(Charleen dkk., 2024). Penelitian yang membahas uang logam jumlahnya lebih sedikit, antara lain "
             "klasifikasi uang kertas dan uang logam menggunakan CNN (Rewina dkk., 2024) dan deteksi koin "
             "Indonesia seri 2016 menggunakan YOLOv8 dengan transfer learning (Hadisukmana dkk., [[tahun]]). "
             "Penelitian ini berbeda pada tiga hal: (1) mencakup koin Rp100, Rp200, Rp500, dan Rp1000 dari "
             "beberapa emisi dengan tahun cetak 1999 ke atas; (2) aplikasi tidak hanya mengenali nominal, tetapi "
             "juga menghitung total nilai koin yang terlihat pada kamera; dan (3) data uji berasal dari koin fisik "
             "yang tidak digunakan pada pelatihan, untuk mencegah kebocoran data yang dapat membuat hasil evaluasi "
             "tampak lebih baik dari kenyataan (Kapoor & Narayanan, 2023).")
    isi(doc, "Sistem yang dikembangkan bermanfaat untuk mempercepat penghitungan koin dan mengurangi kesalahan "
             "hitung. Selain itu, penelitian ini menyajikan dataset koin Rupiah buatan sendiri beserta prosedur "
             "pembagian data per koin fisik yang dapat digunakan ulang pada penelitian sejenis.")

    sub(doc, "1.2 Rumusan Masalah")
    isi(doc, "Berdasarkan latar belakang tersebut, rumusan masalah penelitian ini adalah sebagai berikut.")
    daftar(doc, [
        "Bagaimana mengembangkan aplikasi yang mengenali nominal koin Rp100, Rp200, Rp500, dan Rp1000 serta "
        "menghitung total nilainya secara real-time menggunakan YOLO26s?",
        "Bagaimana kinerja model YOLO26s, diukur dengan precision, recall, F1-score, dan mAP, pada data uji "
        "berupa koin fisik yang tidak digunakan saat pelatihan?",
        "Bagaimana pengaruh augmentasi data dan ukuran citra masukan (640 dan 960 piksel) terhadap kinerja "
        "model?",
        "Berapa kecepatan deteksi aplikasi, diukur dalam frame per second (FPS), saat digunakan dengan kamera "
        "langsung?",
    ])

    sub(doc, "1.3 Batasan Masalah")
    isi(doc, "Agar penelitian terarah, batasan masalah ditetapkan sebagai berikut.")
    daftar(doc, [
        "Objek penelitian adalah koin Rupiah nominal Rp100, Rp200, Rp500, dan Rp1000 dengan tahun cetak 1999 "
        "ke atas milik peneliti, sebanyak 22 koin: Rp100 5 koin, Rp200 5 koin, Rp500 6 koin, dan Rp1000 6 koin.",
        "Model yang digunakan adalah YOLO26s dari pustaka Ultralytics dengan empat kelas: rp100, rp1000, "
        "rp200, dan rp500.",
        "Dataset dibuat sendiri dari rekaman video koin yang diekstrak menjadi citra, lalu dibagi 70% data "
        "latih, 20% data validasi, dan 10% data uji berdasarkan koin fisik.",
        "Koin diletakkan terpisah di atas alas putih dan tidak bertumpuk, paling banyak 10 koin dalam satu "
        "bingkai.",
        "Kamera diarahkan tegak lurus dari atas dengan jarak sekitar 15 cm dan pencahayaan putih. Sebagian "
        "video menggunakan zoom yang bervariasi.",
        "Nominal dikenali dari tampilan visual koin (angka, gambar, dan warna). Ukuran fisik koin tidak "
        "dijadikan penentu nominal, karena ukuran pada citra bergantung pada jarak kamera dan zoom.",
        "Sisi Garuda pada koin Rp100, Rp200, dan Rp500 seri 2003 sampai 2005 memiliki tampilan yang hampir sama "
        "antarnominal. Kinerja pada sisi ini dievaluasi dan dilaporkan terpisah dari sisi nominal.",
        "Total yang dihitung adalah jumlah nilai koin yang terdeteksi dalam satu bingkai pada saat itu, bukan "
        "akumulasi dari bingkai sebelumnya.",
        "Uang kertas, koin asing, koin dengan tahun cetak sebelum 1999, koin bertumpuk, dan deteksi koin palsu "
        "tidak termasuk dalam penelitian ini.",
    ])

    sub(doc, "1.4 Tujuan Penelitian")
    isi(doc, "Tujuan penelitian ini adalah sebagai berikut.")
    daftar(doc, [
        "Mengembangkan aplikasi yang mengenali nominal koin Rp100, Rp200, Rp500, dan Rp1000 serta menghitung "
        "total nilainya secara real-time menggunakan YOLO26s.",
        "Mengukur kinerja model YOLO26s dengan precision, recall, F1-score, dan mAP pada data uji berupa koin "
        "fisik yang tidak digunakan saat pelatihan.",
        "Membandingkan pengaruh augmentasi data dan ukuran citra masukan 640 dan 960 piksel terhadap kinerja "
        "model.",
        "Mengukur kecepatan deteksi aplikasi dalam FPS saat digunakan dengan kamera langsung.",
    ])

    sub(doc, "1.5 Manfaat Penelitian")
    isi(doc, "Manfaat penelitian ini adalah sebagai berikut.")
    daftar(doc, [
        "Bagi pengguna, aplikasi membantu menghitung total nilai sejumlah koin dengan lebih cepat dibanding "
        "penghitungan manual.",
        "Bagi bidang akademik, penelitian ini memberikan contoh penerapan YOLO26 pada objek uang logam Rupiah "
        "beserta evaluasi pada data uji yang terpisah per koin fisik.",
        "Bagi peneliti, penelitian ini menjadi sarana penerapan pengetahuan computer vision dan deep learning "
        "dari tahap pengumpulan data sampai pengembangan aplikasi.",
    ])

    sub(doc, "1.6 Sistematika Penulisan")
    isi(doc, "Laporan ini disusun dalam lima bab dengan isi sebagai berikut.")
    for judul, teks in (
        ("BAB I PENDAHULUAN", "Berisi latar belakang, rumusan masalah, batasan masalah, tujuan penelitian, "
                              "manfaat penelitian, dan sistematika penulisan."),
        ("BAB II TINJAUAN PUSTAKA", "Berisi penelitian terdahulu dan teori yang mendasari penelitian, yaitu "
                                    "artificial intelligence, machine learning, deep learning, computer vision, "
                                    "algoritma YOLO, dataset dan anotasi, tools dan framework, serta metode "
                                    "evaluasi model."),
        ("BAB III METODOLOGI PENELITIAN", "Berisi tahapan penelitian, analisis kebutuhan sistem, pengumpulan, "
                                          "pembagian, preprocessing, dan anotasi dataset, implementasi dan "
                                          "pelatihan YOLO, pengembangan aplikasi, skenario pengujian, serta "
                                          "metode evaluasi."),
        ("BAB IV HASIL DAN PEMBAHASAN", "Berisi implementasi sistem, hasil pelatihan, hasil pengujian dengan "
                                        "gambar, video, dan kamera real-time, analisis precision, recall, mAP, "
                                        "dan kecepatan deteksi, serta pembahasan hasil."),
        ("BAB V PENUTUP", "Berisi kesimpulan dan saran pengembangan."),
    ):
        p = doc.add_paragraph()
        set_font(p.add_run(judul + ": "), bold=True)
        set_font(p.add_run(teks))


PENELITIAN = [
    ["No", "Peneliti (tahun)", "Objek", "Metode", "Hasil/temuan utama", "Perbedaan dengan penelitian ini"],
    ["1", "Azhar, Santoso, & Soetrisno (2021)", "Uang kertas Rupiah", "CNN dan YOLO",
     "Sistem mendeteksi uang kertas pada citra bergerak untuk membantu penyandang low vision. [cek nilai mAP di naskah asli]",
     "Objek uang kertas; tanpa penghitung total"],
    ["2", "Joshi dkk. (2022)", "Koin India (3 nominal)", "Perbandingan beberapa jaringan deep learning",
     "Klasifikasi tiga nominal koin India dari kamera ponsel. [cek hasil di naskah asli]",
     "Klasifikasi, bukan deteksi; koin India"],
    ["3", "Hanif dkk. (2024)", "Uang kertas Rupiah", "Faster R-CNN (ResNet-50) dan YOLOv5",
     "Membandingkan dua algoritma pada 1.120 citra, 8 kelas. [cek hasil di naskah asli]",
     "Objek uang kertas; YOLO versi lama"],
    ["4", "Charleen dkk. (2024)", "Uang kertas Rupiah emisi 2022", "YOLOv5n, YOLOv7-tiny, YOLOv8n, EfficientDet-d0",
     "Membandingkan beberapa model deteksi pada dataset buatan sendiri. [cek model terbaik dan nilai mAP di naskah asli]",
     "Objek uang kertas; YOLO versi lama"],
    ["5", "Rewina dkk. (2024)", "Uang kertas dan uang logam", "CNN (klasifikasi)",
     "Mengklasifikasi uang kertas dan uang logam pada dataset kecil. [cek jumlah citra dan akurasi di naskah asli]",
     "Klasifikasi jenis uang, bukan nominal koin"],
    ["6", "Ghanem dkk. (2025)", "Uang kertas Mesir", "YOLOv8, YOLOv9, YOLOv10",
     "Membandingkan tiga versi YOLO pada dataset uang kertas Mesir. [cek hasil di naskah asli]",
     "Objek uang kertas negara lain"],
    ["7", "Hadisukmana, Wahyu, & Qiu ([tahun])", "Koin Indonesia seri 2016", "YOLOv8 dengan transfer learning (backbone dibekukan)",
     "Deteksi koin real-time; kinerja menurun pada silau, cahaya rendah, oklusi, dan koin aus.",
     "Hanya seri 2016; tanpa penghitung total; YOLOv8"],
]

PUSTAKA = [
    "Azhar, K., Santoso, I., & Soetrisno, Y. (2021). Implementasi deep learning menggunakan metode convolutional neural network dan algoritma YOLO dalam sistem pendeteksi uang kertas rupiah bagi penyandang low vision. Transient: Jurnal Ilmiah Teknik Elektro, 10(3). [[cek halaman]]",
    "Charleen, C., [[nama penulis lain]]. (2024). Evaluation of deep learning models for detection of Indonesian Rupiah. International Journal of Computing and Digital Systems, 16(1). https://doi.org/10.12785/ijcds/160125",
    "Ghanem, A. M., Youness, H. A., Wahba, M., & Abdelaal, H. M. (2025). Recognizing Egyptian currency for people with visual impairment using deep learning models. Scientific Reports, 15, [[nomor artikel]]. https://doi.org/10.1038/s41598-025-20646-x",
    "Hadisukmana, N., Wahyu, R. B., & Qiu, S. ([[tahun]]). A transfer learning approach for real-time detection and classification of Indonesian coins. Indonesian Journal of Electrical Engineering and Computer Science, 42(3), 856–864. [[DOI]]",
    "Hanif, M. Z., Saputra, W. A., Choo, Y. H., & Yunus, A. P. (2024). Rupiah banknotes detection: Comparison of the Faster R-CNN algorithm and YOLOv5. Jurnal Infotel, 16(3), 502–517. https://doi.org/10.20895/infotel.v16i3.1189",
    "Jocher, G., [[nama penulis lain]]. (2026). Ultralytics YOLO26: Unified real-time end-to-end vision models (arXiv:2606.03748). arXiv.",
    "Joshi, K. D., Shah, D., Shah, V., Gandhi, N., Shah, S. J., & Shah, S. B. (2022). Machine vision using cellphone camera: A comparison of deep networks for classifying three challenging denominations of Indian coins. 28th IEEE International Conference on Mechatronics and Machine Vision in Practice (M2VIP). [[halaman/DOI]]",
    "Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. Patterns, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804",
    "LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep learning. Nature, 521(7553), 436–444. https://doi.org/10.1038/nature14539",
    "Lin, T.-Y., Maire, M., Belongie, S., Hays, J., Perona, P., Ramanan, D., Dollár, P., & Zitnick, C. L. (2014). Microsoft COCO: Common objects in context. Dalam European Conference on Computer Vision (ECCV 2014) (hlm. 740–755). Springer.",
    "Padilla, R., Passos, W. L., Dias, T. L. B., Netto, S. L., & da Silva, E. A. B. (2021). A comparative analysis of object detection metrics with a companion open-source toolkit. Electronics, 10(3), 279. https://doi.org/10.3390/electronics10030279",
    "Paszke, A., Gross, S., Massa, F., Lerer, A., Bradbury, J., Chanan, G., [[penulis lain]] & Chintala, S. (2019). PyTorch: An imperative style, high-performance deep learning library. Advances in Neural Information Processing Systems, 32.",
    "Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You only look once: Unified, real-time object detection. Dalam Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR) (hlm. 779–788).",
    "Rewina, A. E., Sulistyowati, Kurniawan, M., Dinarta N, M., & Yunanda, S. F. (2024). Penerapan metode CNN (convolutional neural network) dalam mengklasifikasi uang kertas dan uang logam. Jurnal Terapan Informatika Nusantara, 4(12), 778–785. https://doi.org/10.47065/tin.v4i12.5128",
    "Russell, S., & Norvig, P. (2021). Artificial intelligence: A modern approach (Edisi ke-4). Pearson.",
    "Sapkota, R., [[nama penulis lain]]. (2025). YOLO26: Key architectural enhancements and performance benchmarking for real-time object detection (arXiv:2509.25164). arXiv.",
    "Shorten, C., & Khoshgoftaar, T. M. (2019). A survey on image data augmentation for deep learning. Journal of Big Data, 6, 60. https://doi.org/10.1186/s40537-019-0197-0",
    "Terven, J., Córdova-Esparza, D.-M., & Romero-González, J.-A. (2023). A comprehensive review of YOLO architectures in computer vision: From YOLOv1 to YOLOv8 and YOLO-NAS. Machine Learning and Knowledge Extraction, 5(4), 1680–1716. https://doi.org/10.3390/make5040083",
    "Zou, Z., Chen, K., Shi, Z., Guo, Y., & Ye, J. (2023). Object detection in 20 years: A survey. Proceedings of the IEEE, 111(3), 257–276. https://doi.org/10.1109/JPROC.2023.3238524",
]

BAB2 = ["2.2 Artificial Intelligence", "2.3 Machine Learning dan Deep Learning", "2.4 Computer Vision"]
BAB2_YOLO = ["2.5.1 Pengertian YOLO", "2.5.2 Arsitektur YOLO", "2.5.3 Cara Kerja YOLO",
             "2.5.4 Versi YOLO yang Digunakan", "2.5.5 Kelebihan dan Kekurangan YOLO"]
BAB2_SISA = ["2.6 Dataset dan Anotasi", "2.7 Tools dan Framework yang Digunakan", "2.8 Metode Evaluasi Model"]
BAB3 = ["3.1 Tahapan Penelitian", "3.2 Analisis Kebutuhan Sistem", "3.3 Pengumpulan Dataset",
        "3.4 Pembagian Dataset", "3.5 Preprocessing Data", "3.6 Anotasi Dataset", "3.7 Implementasi Algoritma YOLO",
        "3.8 Proses Training Model", "3.9 Pengembangan Aplikasi", "3.10 Skenario Pengujian", "3.11 Metode Evaluasi"]
BAB4 = ["4.1 Implementasi Sistem", "4.2 Hasil Training Model", "4.3 Hasil Pengujian Dataset",
        "4.4 Hasil Deteksi Objek", "4.5 Pengujian Menggunakan Gambar", "4.6 Pengujian Menggunakan Video",
        "4.7 Pengujian Real-Time", "4.8 Analisis Precision, Recall, dan mAP", "4.9 Analisis Kecepatan Deteksi",
        "4.10 Pembahasan Hasil Penelitian"]
BAB5 = ["5.1 Kesimpulan", "5.2 Saran Pengembangan"]


def bab2(doc):
    bab(doc, "II", "TINJAUAN PUSTAKA")
    sub(doc, "2.1 Penelitian Terdahulu")
    isi(doc, "Tabel 2.1 merangkum tujuh penelitian terdahulu yang berkaitan dengan pengenalan mata uang "
             "menggunakan deep learning. Kolom terakhir menunjukkan perbedaan setiap penelitian dengan penelitian "
             "ini. Bagian berlatar kuning harus dicocokkan dengan naskah asli sebelum laporan dikumpulkan.")
    caption(doc, "Tabel", "2.1", "Penelitian terdahulu")
    tabel(doc, PENELITIAN, [1.0, 2.4, 1.9, 2.4, 3.7, 2.6])
    par(doc, "")
    for s in BAB2:
        sub(doc, s)
        placeholder(doc, "Draf menyusul pada langkah berikutnya")
    sub(doc, "2.5 Algoritma YOLO")
    for s in BAB2_YOLO:
        sub(doc, s, 3)
        placeholder(doc, "Draf menyusul pada langkah berikutnya")
    for s in BAB2_SISA:
        sub(doc, s)
        placeholder(doc, "Draf menyusul pada langkah berikutnya")


def bab_kosong(doc, nomor, nama, daftar_sub, catatan):
    bab(doc, nomor, nama)
    for s in daftar_sub:
        sub(doc, s)
        placeholder(doc, catatan)


def akhir(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    par(doc, "DAFTAR PUSTAKA", C, True, 14, False)
    for ref in PUSTAKA:
        p = isi(doc, ref)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.left_indent = Cm(1.0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for judul in ("LAMPIRAN DATASET", "LAMPIRAN SOURCE CODE", "DOKUMENTASI PENGUJIAN"):
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        par(doc, judul, C, True, 14, False)
        placeholder(doc, "Diisi setelah tahap terkait selesai")


def main():
    doc = Document()
    atur_style(doc)
    atur_halaman(doc.sections[0])
    sampul(doc)

    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    atur_halaman(sec)
    nomor_halaman(sec, romawi=True)
    for i, (judul, instr) in enumerate((("DAFTAR ISI", 'TOC \\o "1-3" \\h \\z \\u'),
                                        ("DAFTAR GAMBAR", 'TOC \\h \\z \\t "Keterangan Gambar,1"'),
                                        ("DAFTAR TABEL", 'TOC \\h \\z \\t "Keterangan Tabel,1"'))):
        if i:
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        par(doc, judul, C, True, 14, False)
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        field(p, instr)

    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    atur_halaman(sec)
    nomor_halaman(sec)
    bab1(doc)
    bab2(doc)
    bab_kosong(doc, "III", "METODOLOGI PENELITIAN", BAB3, "Draf menyusul setelah BAB II")
    bab_kosong(doc, "IV", "HASIL DAN PEMBAHASAN", BAB4, "Diisi setelah training dan pengujian selesai")
    bab_kosong(doc, "V", "PENUTUP", BAB5, "Diisi setelah BAB IV selesai")
    akhir(doc)
    doc.save(OUT)
    print("Tersimpan:", OUT)


if __name__ == "__main__":
    main()
