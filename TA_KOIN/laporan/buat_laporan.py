import re
"""buat_laporan.py: membuat naskah laporan TA (Word) sesuai sistematika dan format dari dosen.

    pip install python-docx pillow matplotlib
    python laporan/buat_diagram.py       (sekali, membuat diagram alur)
    python laporan/buat_laporan.py       (dijalankan dari folder TA_KOIN/)

Hasil: laporan/Laporan_TA_Koin_YOLOv13.docx
Teks berlatar kuning = data yang BELUM ADA (misalnya hasil E4, FPS, uji video). Isi setelah pengujian,
lalu hapus latar kuningnya. Setelah dibuka di Word, tekan Ctrl+A lalu F9 untuk memperbarui daftar isi.

Semua angka hasil dibaca dari laporan/data/ (salinan berkas hasil training di Google Drive).
"""
import csv
import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FONT = "Times New Roman"
DIR = Path(__file__).resolve().parent
OUT = DIR / "Laporan_TA_Koin_YOLOv13.docx"
GB = DIR / "gambar"
DATA = DIR / "data"
C = WD_ALIGN_PARAGRAPH.CENTER
L = WD_ALIGN_PARAGRAPH.LEFT
JUDUL = ("PENGEMBANGAN APLIKASI PENGENALAN NOMINAL DAN PENGHITUNG TOTAL UANG LOGAM RUPIAH "
         "SECARA REAL-TIME MENGGUNAKAN YOLOv13")
NAMA, NIM = "Adip Kharis Sofan", "20124501"


# ------------------------------------------------------------------ data hasil
def baca_metrik(e):
    hasil = {}
    with open(DATA / f"metrik_{e}.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            hasil[(r["split"], r["kelas"])] = {k: float(r[k]) for k in ("precision", "recall", "mAP50", "mAP50-95")}
    return hasil


def baca_ringkasan(e):
    return json.loads((DATA / f"ringkasan_{e}.json").read_text(encoding="utf-8"))


def baca_training(e):
    with open(DATA / f"{e}_results.csv", encoding="utf-8") as f:
        rows = [{k.strip(): v for k, v in r.items()} for r in csv.DictReader(f)]
    # epoch terbaik = fitness Ultralytics (0,1 x mAP50 + 0,9 x mAP50-95) tertinggi
    best = max(rows, key=lambda r: 0.1 * float(r["metrics/mAP50(B)"]) + 0.9 * float(r["metrics/mAP50-95(B)"]))
    return dict(epoch=len(rows), best=int(float(best["epoch"])), detik=float(rows[-1]["time"]))


EKS = ["E1", "E2", "E3"]
MET = {e: baca_metrik(e) for e in EKS}
RING = {e: baca_ringkasan(e) for e in EKS}
TRN = {e: baca_training(e) for e in EKS}
KELAS = ["rp100", "rp200", "rp500", "rp1000", "sisi_garuda"]


def f1(p, r):
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def angka(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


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
    for nama, ukuran, rata in (("Heading 1", 14, C), ("Heading 2", 12, L), ("Heading 3", 12, L)):
        h = doc.styles[nama]
        h.font.name, h.font.size, h.font.bold, h.font.italic = FONT, Pt(ukuran), True, False
        h.font.color.rgb = None
        rf = h.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:eastAsia", "w:ascii", "w:hAnsi", "w:cs"):
            rf.set(qn(a), FONT)
        h.paragraph_format.alignment = rata
        h.paragraph_format.line_spacing = 1.5
        h.paragraph_format.first_line_indent = Cm(0)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
    for label in ("Tabel", "Gambar"):
        k = doc.styles.add_style(f"Keterangan {label}", WD_STYLE_TYPE.PARAGRAPH)
        k.base_style = st
        k.paragraph_format.alignment = C
        k.paragraph_format.first_line_indent = Cm(0)
        k.paragraph_format.space_before = Pt(6)
        k.paragraph_format.space_after = Pt(6)
        k.paragraph_format.line_spacing = 1.0
        if label == "Tabel":
            k.paragraph_format.keep_with_next = True


def atur_halaman(section):
    """A4, margin kiri 4, atas 4, kanan 3, bawah 3 cm."""
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin, section.top_margin = Cm(4), Cm(4)
    section.right_margin, section.bottom_margin = Cm(3), Cm(3)


def field(paragraph, instr, tampil="Tekan Ctrl+A lalu F9 untuk memperbarui"):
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


def tulis(p, teks, ukuran=12, tebal=False, polos=False):
    """Menulis teks ke paragraf. [[...]] = latar kuning (belum ada datanya), _..._ = miring (istilah asing)."""
    bagian = teks.split("[[")
    _miring(p, bagian[0], ukuran, tebal)
    for b in bagian[1:]:
        kuning, sisa = b.split("]]", 1)
        set_font(p.add_run("[" + kuning + "]"), ukuran, tebal, kuning=not polos)
        _miring(p, sisa, ukuran, tebal)
    return p


def _miring(p, teks, ukuran, tebal):
    for i, s in enumerate(teks.split("_/")):
        if s:
            set_font(p.add_run(s), ukuran, tebal, italic=(i % 2 == 1))


def isi(doc, teks):
    return tulis(doc.add_paragraph(), teks)


def daftar(doc, butir, bernomor=True, huruf=False):
    for i, b in enumerate(butir, 1):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.paragraph_format.left_indent = Cm(0.75)
        tanda = f"{chr(96 + i)}." if huruf else (f"{i}." if bernomor else "•")
        set_font(p.add_run(tanda + "\t"))
        tulis(p, b)


def rumus(doc, teks, nomor):
    from docx.enum.text import WD_TAB_ALIGNMENT
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.alignment = L
    p.paragraph_format.tab_stops.add_tab_stop(Cm(7), WD_TAB_ALIGNMENT.CENTER)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(14), WD_TAB_ALIGNMENT.RIGHT)
    set_font(p.add_run("\t" + teks))
    set_font(p.add_run(f"\t({nomor})"))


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
    p = doc.add_paragraph(style=f"Keterangan {label}")
    tulis(p, f"{label} {nomor} {teks}")
    return p


def tabel(doc, baris, lebar, ukuran=10, tengah_dari=1):
    t = doc.add_table(rows=len(baris), cols=len(baris[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblW = t._tbl.tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        t._tbl.tblPr.append(tblW)
    tblW.set(qn("w:type"), "dxa")
    tblW.set(qn("w:w"), str(int(sum(lebar) * 567)))
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(layout)
    for c, w in enumerate(lebar):
        t.columns[c].width = Cm(w)
    for r, row in enumerate(baris):
        if r == 0:  # baris judul diulang di halaman berikutnya
            trPr = t.rows[0]._tr.get_or_add_trPr()
            h = OxmlElement("w:tblHeader")
            h.set(qn("w:val"), "true")
            trPr.append(h)
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.width = Cm(lebar[c])
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = C if (r == 0 or (tengah_dari is not None and c >= tengah_dari)) else L
            tulis(p, str(val), ukuran, tebal=(r == 0), polos=True)
    sesudah = doc.add_paragraph()
    sesudah.paragraph_format.first_line_indent = Cm(0)
    sesudah.paragraph_format.line_spacing = 1.0
    return t


def gambar(doc, berkas, lebar_cm=None, tinggi_cm=None):
    p = doc.add_paragraph()
    p.alignment = C
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(GB / berkas), width=Cm(lebar_cm) if lebar_cm else None,
                            height=Cm(tinggi_cm) if tinggi_cm else None)


def gambar_jajar(doc, berkas, tinggi_cm, label=None):
    """Beberapa gambar berdampingan dalam tabel tanpa garis; label (a), (b), ... di bawah tiap gambar."""
    t = doc.add_table(rows=2 if label else 1, cols=len(berkas))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, b in enumerate(berkas):
        p = t.cell(0, i).paragraphs[0]
        p.alignment = C
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(GB / b), height=Cm(tinggi_cm))
        if label:
            q = t.cell(1, i).paragraphs[0]
            q.alignment = C
            q.paragraph_format.first_line_indent = Cm(0)
            q.paragraph_format.keep_with_next = True
            set_font(q.add_run(label[i]), 11)


def kosong(doc, n):
    for _ in range(n):
        par(doc, "", C, indent=False)


# ------------------------------------------------------------------ sampul (mengikuti berkas sampul dari peneliti)
def sampul(doc):
    par(doc, JUDUL, C, True, 14, False)
    kosong(doc, 1)
    par(doc, "LAPORAN TUGAS AKHIR", C, True, 14, False)
    kosong(doc, 2)
    p = par(doc, "", C, indent=False)
    p.add_run().add_picture(str(GB / "logo.png"), width=Cm(5.03))
    kosong(doc, 2)
    par(doc, "Disusun Oleh:", C, indent=False)
    kosong(doc, 1)
    par(doc, NAMA, C, indent=False)
    par(doc, NIM, C, indent=False)
    kosong(doc, 3)
    for t in ("PROGRAM STUDI TEKNIK INFORMATIKA", "FAKULTAS KOMPUTER DESAIN", "UNIVERSITAS SELAMAT SRI",
              "KENDAL", "2026"):
        par(doc, t, C, True, 14, False)


# ------------------------------------------------------------------ BAB I
def bab1(doc):
    bab(doc, "I", "PENDAHULUAN", baru=False)
    sub(doc, "1.1 Latar Belakang")
    # Susunan mengikuti template dosen (TA_AI_.pdf): permasalahan, pentingnya AI, alasan YOLO, manfaat sistem.
    # Setiap paragraf memakai 1 jurnal yang sudah dibaca isinya; kutipan langsung ditulis persis dengan halaman.
    isi(doc, "Permasalahan yang akan diselesaikan dalam penelitian ini adalah penghitungan total uang logam yang "
             "masih bergantung pada pengamatan dan perhitungan manusia. Penghitungan objek secara manual memerlukan "
             "waktu yang banyak dan mudah salah karena manusia dapat mengalami keletihan (Utomo, 2022). Kondisi yang "
             "sama dapat terjadi pada penghitungan uang logam dalam jumlah banyak. Kesulitan ini bertambah karena "
             "pada koin yang dikumpulkan dalam penelitian ini, seluruh nominal berwarna perak serta nominal Rp500 dan "
             "Rp1000 masing-masing memiliki dua desain, sehingga penghitung harus mengenali nominal setiap koin "
             "terlebih dahulu sebelum menjumlahkannya. Oleh karena itu, diperlukan aplikasi yang mampu mengenali "
             "nominal koin Rupiah dan menghitung total nilainya secara otomatis dan _/real-time_/.")
    isi(doc, "Menurut Xu dkk. (2021), kecerdasan buatan atau _/Artificial Intelligence_/ (AI) merupakan simulasi "
             "kecerdasan manusia oleh suatu sistem atau mesin, dengan tujuan menghasilkan mesin yang mampu berpikir dan "
             "meniru perilaku manusia, seperti mengamati, menalar, belajar, merencanakan, dan memprediksi. Mereka juga "
             "menjelaskan bahwa salah satu tahap perkembangan AI adalah kecerdasan persepsi, yaitu kemampuan dasar mesin "
             "dalam melihat, mendengar, dan meraba seperti manusia, serta bahwa penerapan AI semakin menyatu dengan "
             "industri manufaktur, kehidupan manusia, dan tata kelola sosial sehingga memberikan dampak besar pada cara "
             "kerja dan gaya hidup manusia. Pada permasalahan penghitungan uang logam, kemampuan melihat tersebut dapat "
             "dimanfaatkan agar komputer mengenali nominal setiap koin dari citra kamera, sehingga penghitungan tidak "
             "lagi bergantung pada ketelitian dan daya tahan manusia.")
    isi(doc, "Menurut Dharmasaputra dan Hartato (2025), _/You Only Look Once_/ (YOLO) adalah algoritma deteksi objek "
             "berbasis _/Convolutional Neural Network_/ (CNN) yang dikenal karena kecepatan dan ketepatannya. Keduanya "
             "juga menyebutkan bahwa kelebihan YOLO versi YOLOv8 meliputi kecepatan inferensi yang tinggi, kemampuan "
             "deteksi secara _/real-time_/, dan dukungan terhadap berbagai _/backbone_/. Keunggulan kecepatan dan "
             "ketepatan tersebut sesuai dengan kebutuhan penelitian ini, yaitu mengenali nominal setiap koin dan "
             "menghitung totalnya secara _/real-time_/ dari kamera. Oleh karena itu, penelitian ini menggunakan YOLOv13, "
             "salah satu versi YOLO terbaru.")
    isi(doc, "Sistem yang dikembangkan dalam penelitian ini diharapkan memberikan beberapa manfaat. Bagi pengguna, "
             "aplikasi dapat mengenali nominal koin Rp100, Rp200, Rp500, dan Rp1000 serta menampilkan total nilainya "
             "secara langsung hanya dengan mengarahkan kamera ke kumpulan koin, sehingga penghitungan menjadi lebih "
             "cepat dan tidak bergantung pada ketelitian manusia. Aplikasi juga memberi tanda pada koin yang terbalik "
             "(sisi Garuda) dan koin yang belum dikenali dengan yakin, sehingga pengguna mengetahui koin mana yang perlu "
             "dibalik atau diperiksa ulang. Bagi bidang keilmuan, penelitian ini memberikan gambaran kinerja YOLOv13 "
             "dalam mengenali koin Rupiah yang berwarna sama dan memiliki lebih dari satu desain, termasuk pengaruh "
             "augmentasi rotasi, ukuran citra masukan, dan penambahan data sintetis terhadap kinerja model.")

    sub(doc, "1.2 Rumusan Masalah")
    isi(doc, "Berdasarkan latar belakang tersebut, rumusan masalah penelitian ini adalah sebagai berikut.")
    daftar(doc, [
        "Bagaimana mengembangkan aplikasi yang mengenali nominal koin Rp100, Rp200, Rp500, dan Rp1000 serta "
        "menghitung total nilainya secara _/real-time_/ menggunakan YOLOv13-S?",
        "Berapa nilai _/precision_/, _/recall_/, F1-_/score_/, dan mAP model YOLOv13-S pada data uji yang berasal "
        "dari koin fisik yang tidak digunakan saat pelatihan?",
        "Bagaimana pengaruh augmentasi rotasi, ukuran citra masukan (640 dan 960 piksel), dan penambahan data "
        "sintetis banyak koin terhadap kinerja model?",
        "Berapa kecepatan deteksi aplikasi, dinyatakan dalam _/frame per second_/ (FPS), saat dijalankan pada "
        "laptop?",
    ])

    sub(doc, "1.3 Batasan Masalah")
    isi(doc, "Agar penelitian terarah, batasan masalah ditetapkan sebagai berikut.")
    daftar(doc, [
        "Objek penelitian adalah 19 koin milik peneliti: Rp100 sebanyak 5 koin, Rp200 sebanyak 2 koin, Rp500 "
        "sebanyak 6 koin, dan Rp1000 sebanyak 6 koin. Desain yang dicakup adalah Rp100 kakatua, Rp200 Jalak Bali, "
        "Rp500 melati berwarna perak, Rp500 desain 2016, Rp1000 desain 2010 (angklung), dan Rp1000 desain 2016.",
        "Model yang digunakan adalah YOLOv13-S dengan lima kelas: rp100, rp1000, rp200, rp500, dan sisi_garuda.",
        "Dataset dibuat sendiri dari rekaman video kamera ponsel. Setiap video berisi satu koin di atas kertas HVS "
        "putih dengan kamera menghadap tegak lurus ke bawah pada jarak sekitar 15 cm.",
        "Dataset dibagi sekitar 70% data latih, 20% data validasi, dan 10% data uji. Pembagian dilakukan per "
        "video, sehingga semua citra dari satu sisi koin hanya muncul pada satu bagian data.",
        "Nominal dikenali dari tampilan visual koin (angka, gambar, dan warna). Ukuran koin tidak digunakan "
        "sebagai penentu nominal, karena ukuran koin pada citra bergantung pada jarak kamera dan _/zoom_/.",
        "Sisi Garuda pada koin Rp100, Rp200, dan Rp500 desain lama tidak memuat angka nominal dan tampilannya "
        "hampir sama antarnominal. Sisi ini dikenali sebagai kelas sisi_garuda, tidak dijumlahkan, dan aplikasi "
        "meminta pengguna membalik koin.",
        "Total yang dihitung adalah jumlah nilai koin yang terdeteksi pada bingkai saat itu, bukan akumulasi dari "
        "bingkai sebelumnya.",
        "Jumlah koin dalam satu bingkai adalah 1 sampai 3 koin. Aplikasi memberi peringatan bila terdeteksi lebih "
        "dari 3 koin.",
        "Uang kertas, koin asing, koin dengan desain di luar butir 1 (misalnya Rp500 melati kuning, Rp1000 bimetal, "
        "dan Rp100 desain sebelum 1999), koin bertumpuk, serta deteksi koin palsu tidak termasuk dalam penelitian "
        "ini.",
    ])

    sub(doc, "1.4 Tujuan Penelitian")
    isi(doc, "Tujuan penelitian ini adalah sebagai berikut.")
    daftar(doc, [
        "Mengembangkan aplikasi yang mengenali nominal koin Rp100, Rp200, Rp500, dan Rp1000 serta menghitung "
        "total nilainya secara _/real-time_/ menggunakan YOLOv13-S.",
        "Mengukur _/precision_/, _/recall_/, F1-_/score_/, dan mAP model YOLOv13-S pada data uji yang berasal dari "
        "koin fisik yang tidak digunakan saat pelatihan.",
        "Membandingkan pengaruh augmentasi rotasi, ukuran citra masukan 640 dan 960 piksel, dan penambahan data "
        "sintetis banyak koin terhadap kinerja model.",
        "Mengukur kecepatan deteksi aplikasi dalam FPS saat dijalankan pada laptop.",
    ])

    sub(doc, "1.5 Manfaat Penelitian")
    isi(doc, "Manfaat penelitian ini adalah sebagai berikut.")
    daftar(doc, [
        "Bagi pengguna, aplikasi membantu menghitung total nilai sejumlah koin dengan lebih cepat daripada "
        "penghitungan manual.",
        "Bagi bidang akademik, penelitian ini memberikan contoh penerapan YOLOv13 pada uang logam Rupiah beserta "
        "evaluasi pada data uji yang dipisahkan per koin fisik.",
        "Bagi peneliti, penelitian ini menjadi sarana menerapkan pengetahuan _/computer vision_/ dan _/deep "
        "learning_/ dari tahap pengumpulan data sampai pengembangan aplikasi.",
    ])

    sub(doc, "1.6 Sistematika Penulisan")
    isi(doc, "Laporan ini disusun dalam lima bab dengan isi sebagai berikut.")
    for judul, teks in (
        ("BAB I PENDAHULUAN", "Berisi latar belakang, rumusan masalah, batasan masalah, tujuan penelitian, "
                              "manfaat penelitian, dan sistematika penulisan."),
        ("BAB II TINJAUAN PUSTAKA", "Berisi penelitian terdahulu dan teori yang mendasari penelitian, yaitu "
                                    "_/artificial intelligence_/, _/machine learning_/, _/deep learning_/, _/computer "
                                    "vision_/, algoritma YOLO, dataset dan anotasi, _/tools_/ dan _/framework_/, serta "
                                    "metode evaluasi model."),
        ("BAB III METODOLOGI PENELITIAN", "Berisi tahapan penelitian, analisis kebutuhan sistem, pengumpulan, "
                                          "pembagian, _/preprocessing_/, dan anotasi dataset, implementasi dan "
                                          "_/training_/ YOLO, pengembangan aplikasi, skenario pengujian, serta metode "
                                          "evaluasi."),
        ("BAB IV HASIL DAN PEMBAHASAN", "Berisi implementasi sistem, hasil _/training_/, hasil pengujian dataset, "
                                        "hasil pengujian dengan gambar, video, dan kamera _/real-time_/, analisis "
                                        "_/precision_/, _/recall_/, mAP, dan kecepatan deteksi, serta pembahasan."),
        ("BAB V PENUTUP", "Berisi kesimpulan dan saran pengembangan."),
    ):
        p = doc.add_paragraph()
        set_font(p.add_run(judul + ": "), bold=True)
        tulis(p, teks)


# ------------------------------------------------------------------ BAB II
PENELITIAN = [
    ["No", "Peneliti (tahun)", "Objek", "Metode", "Hasil utama", "Perbedaan dengan penelitian ini"],
    ["1", "Azhar dkk. (2021)", "Uang kertas Rupiah", "CNN dan YOLO",
     "1.260 citra latih, 7.000 iterasi; mAP 97,65% (latih), 97,5% (140 citra uji), dan 88% pada variasi kondisi uang.",
     "Objek uang kertas; tidak menghitung total"],
    ["2", "Joshi dkk. (2022)", "Koin India tiga nominal", "Perbandingan beberapa jaringan _/deep learning_/",
     "Membandingkan jaringan _/deep learning_/ untuk mengklasifikasi tiga nominal koin India dari kamera ponsel.",
     "Klasifikasi, bukan deteksi; koin India"],
    ["3", "Hanif dkk. (2024)", "Uang kertas Rupiah", "Faster R-CNN (ResNet-50) dan YOLOv5",
     "1.120 citra, 8 kelas; YOLOv5 dengan data RGB memberi hasil terbaik.",
     "Objek uang kertas; YOLO versi lama"],
    ["4", "Charleen & Kusuma (2024)", "Uang kertas Rupiah emisi 2022", "YOLOv5n, YOLOv7-tiny, YOLOv8n, EfficientDet-d0",
     "YOLOv8 terbaik dengan mAP@0,5 0,995 dan mAP@0,5:0,95 0,994 pada data uji.",
     "Objek uang kertas; YOLO versi lama"],
    ["5", "Rewina dkk. (2024)", "Uang kertas dan uang logam", "CNN (klasifikasi)",
     "29 sampel uang kertas dan 31 sampel uang logam, 2 kelas (kertas dan logam); akurasi rata-rata 98%.",
     "Mengklasifikasi jenis uang, bukan nominal koin"],
    ["6", "Ghanem dkk. (2025)", "Uang kertas Mesir", "YOLOv8, YOLOv9, YOLOv10",
     "2.000 citra; YOLOv10 terbaik dengan _/precision_/ 0,9678, F1 0,9715, dan mAP@0,5 0,9934.",
     "Objek uang kertas negara lain"],
    ["7", "Hadisukmana dkk. (2026)", "Koin Indonesia", "_/Transfer learning_/ dengan _/backbone_/ dibekukan",
     "Deteksi koin _/real-time_/ pada data uji yang tidak dilihat saat latih; kinerja terbatas pada silau, cahaya "
     "rendah, oklusi, dan koin aus.", "Tidak menghitung total; tanpa kelas penolak sisi tanpa nominal"],
]


def bab2(doc):
    # Sub bab yang wajib memakai jurnal dikosongkan dulu (judul saja), menunggu jurnal yang sah
    bab(doc, "II", "TINJAUAN PUSTAKA")
    for j in ["2.1 Penelitian Terdahulu", "2.2 Artificial Intelligence", "2.3 Machine Learning dan Deep Learning",
              "2.4 Computer Vision", "2.5 Algoritma YOLO"]:
        sub(doc, j)
    for j in ["2.5.1 Pengertian YOLO", "2.5.2 Arsitektur YOLO", "2.5.3 Cara Kerja YOLO",
              "2.5.4 Versi YOLO yang Digunakan", "2.5.5 Kelebihan dan Kekurangan YOLO"]:
        sub(doc, j, 3)
    for j in ["2.6 Dataset dan Anotasi", "2.7 Tools dan Framework yang Digunakan", "2.8 Metode Evaluasi Model"]:
        sub(doc, j)


def bab2_lama(doc):  # isi lama, disimpan untuk referensi; belum dipakai
    bab(doc, "II", "TINJAUAN PUSTAKA")
    sub(doc, "2.1 Penelitian Terdahulu")
    isi(doc, "Tabel 2.1 merangkum tujuh penelitian terdahulu tentang pengenalan mata uang menggunakan _/deep "
             "learning_/. Isi kolom hasil diambil dari abstrak atau naskah lengkap masing-masing artikel. Kolom "
             "terakhir menunjukkan perbedaan setiap penelitian dengan penelitian ini.")
    caption(doc, "Tabel", "2.1", "Penelitian terdahulu")
    tabel(doc, PENELITIAN, [0.8, 2.3, 2.0, 2.4, 3.9, 2.6], ukuran=9, tengah_dari=None)
    isi(doc, "Berdasarkan Tabel 2.1, lima dari tujuh penelitian membahas uang kertas, satu penelitian "
             "mengklasifikasi koin tanpa menentukan letaknya, dan satu penelitian mendeteksi koin Indonesia tanpa "
             "menghitung total nilainya. Belum ada penelitian dalam tabel tersebut yang menggabungkan deteksi "
             "nominal koin Rupiah dari beberapa desain dengan penghitungan total nilai secara _/real-time_/.")

    sub(doc, "2.2 Artificial Intelligence")
    isi(doc, "_/Artificial intelligence_/ (AI) adalah kemampuan sistem untuk mengidentifikasi, menafsirkan, membuat "
             "inferensi, dan belajar dari data untuk mencapai tujuan yang telah ditetapkan (Collins dkk., 2021). "
             "Pada penelitian ini, tujuan tersebut adalah mengenali nominal koin pada citra. AI mencakup banyak "
             "pendekatan; pendekatan yang digunakan pada penelitian ini adalah _/machine learning_/, khususnya _/deep "
             "learning_/, yang dijelaskan pada subbab 2.3.")

    sub(doc, "2.3 Machine Learning dan Deep Learning")
    isi(doc, "_/Machine learning_/ adalah bagian dari AI yang membuat sistem belajar dari data tanpa diprogram "
             "secara eksplisit untuk setiap kasus. Berdasarkan cara belajarnya, _/machine learning_/ dibagi menjadi "
             "_/supervised learning_/, _/unsupervised learning_/, _/semi-supervised learning_/, dan _/reinforcement "
             "learning_/ (Sarker, 2021a). Penelitian ini menggunakan _/supervised learning_/, karena setiap citra "
             "latih disertai label kelas dan letak koin.")
    isi(doc, "_/Deep learning_/ adalah bagian dari _/machine learning_/ yang menggunakan jaringan saraf tiruan "
             "berlapis banyak untuk mempelajari representasi data secara bertingkat (Sarker, 2021b). Arsitektur "
             "_/deep learning_/ yang paling banyak digunakan untuk citra adalah _/convolutional neural network_/ "
             "(CNN). CNN tersusun atas lapisan konvolusi yang mengekstraksi ciri lokal, lapisan _/pooling_/ yang "
             "memperkecil ukuran peta ciri, dan lapisan _/fully connected_/ yang menghasilkan keluaran akhir "
             "(Alzubaidi dkk., 2021). YOLO yang digunakan pada penelitian ini dibangun dari lapisan-lapisan "
             "konvolusi tersebut.")

    sub(doc, "2.4 Computer Vision")
    isi(doc, "_/Computer vision_/ adalah bidang yang membuat komputer memperoleh informasi dari citra atau video. "
             "Tugas utamanya meliputi klasifikasi citra, deteksi objek, dan segmentasi; _/deep learning_/ menjadi "
             "pendekatan utama untuk tugas-tugas tersebut (Chai dkk., 2021). Perbedaan ketiganya adalah sebagai "
             "berikut. Klasifikasi citra memberi satu label untuk seluruh citra. Deteksi objek memberi label sekaligus "
             "kotak pembatas untuk setiap objek. Segmentasi memberi label untuk setiap piksel. Penghitung koin "
             "memerlukan deteksi objek, karena satu citra dapat berisi beberapa koin dengan nominal berbeda dan "
             "setiap koin harus dihitung satu kali.")
    isi(doc, "Detektor objek berbasis _/deep learning_/ dikelompokkan menjadi detektor dua tahap dan detektor satu "
             "tahap. Detektor dua tahap, seperti keluarga R-CNN, terlebih dahulu mengusulkan daerah kandidat lalu "
             "mengklasifikasikannya. Detektor satu tahap, seperti YOLO, memprediksi kelas dan kotak secara langsung "
             "dalam satu proses (Zou dkk., 2023).")

    sub(doc, "2.5 Algoritma YOLO")
    sub(doc, "2.5.1 Pengertian YOLO", 3)
    isi(doc, "YOLO (_/You Only Look Once_/) adalah keluarga detektor objek satu tahap yang memandang deteksi sebagai "
             "satu masalah regresi: jaringan menerima seluruh citra dan langsung menghasilkan kotak pembatas beserta "
             "kelas dan skor keyakinannya (Terven dkk., 2023). Nama YOLO menunjukkan bahwa citra hanya diproses "
             "satu kali oleh jaringan.")
    sub(doc, "2.5.2 Arsitektur YOLO", 3)
    isi(doc, "Arsitektur YOLO modern terdiri atas tiga bagian (Terven dkk., 2023). _/Backbone_/ mengekstraksi peta "
             "ciri dari citra masukan pada beberapa skala. _/Neck_/ menggabungkan peta ciri dari skala yang berbeda "
             "agar objek kecil dan besar sama-sama dapat dikenali. _/Head_/ menghasilkan prediksi kotak, kelas, dan "
             "skor keyakinan.")
    isi(doc, "YOLOv13 menambahkan dua komponen pada arsitektur tersebut (Lei dkk., 2025). Komponen pertama adalah "
             "HyperACE (_/Hypergraph-based Adaptive Correlation Enhancement_/), yang memodelkan hubungan antarbanyak "
             "lokasi dan antarskala ciri menggunakan _/hypergraph_/. Komponen kedua adalah FullPAD (_/Full-Pipeline "
             "Aggregation-and-Distribution_/), yang menyalurkan ciri hasil HyperACE ke seluruh bagian jaringan, "
             "dari _/backbone_/ sampai _/head_/. YOLOv13 juga mengganti konvolusi berkernel besar dengan konvolusi "
             "_/depthwise separable_/ untuk mengurangi jumlah parameter dan beban komputasi.")
    sub(doc, "2.5.3 Cara Kerja YOLO", 3)
    isi(doc, "Cara kerja YOLO pada tahap prediksi adalah sebagai berikut (Hussain, 2023; Terven dkk., 2023).")
    daftar(doc, [
        "Citra masukan diubah ukurannya ke ukuran tetap, misalnya 640 x 640 piksel.",
        "Jaringan menghasilkan banyak calon kotak. Setiap calon kotak memiliki koordinat, kelas, dan skor keyakinan.",
        "Calon kotak dengan skor keyakinan di bawah ambang batas dibuang.",
        "_/Non-maximum suppression_/ (NMS) menghapus kotak yang saling bertumpuk untuk objek yang sama, sehingga "
        "tersisa satu kotak dengan skor tertinggi untuk setiap objek.",
    ])
    isi(doc, "Pada tahap pelatihan, jaringan membandingkan prediksinya dengan label menggunakan fungsi _/loss_/. "
             "Pada pustaka Ultralytics yang digunakan YOLOv13, _/loss_/ terdiri atas _/box loss_/ (kesalahan letak "
             "kotak), _/classification loss_/ (kesalahan kelas), dan _/distribution focal loss_/ (DFL). Ketiga nilai "
             "ini ditampilkan pada grafik hasil _/training_/ di BAB IV.")
    sub(doc, "2.5.4 Versi YOLO yang Digunakan", 3)
    isi(doc, "Penelitian ini menggunakan YOLOv13 yang dikembangkan oleh iMoonLab dan dipublikasikan pada Juni 2025 "
             "(Lei dkk., 2025). Versi sebelumnya, YOLOv12, memperkenalkan mekanisme _/attention_/ pada detektor "
             "_/real-time_/; YOLOv12-N mencapai mAP 40,6% dengan waktu inferensi 1,64 ms pada GPU T4 "
             "(Tian dkk., 2025). Varian YOLOv13 yang digunakan adalah "
             "YOLOv13-S dengan bobot pralatih yolov13s.pt. Kode YOLOv13 merupakan turunan pustaka Ultralytics versi "
             "8.3.63 dan berlisensi AGPL-3.0.")
    sub(doc, "2.5.5 Kelebihan dan Kekurangan YOLO", 3)
    isi(doc, "Kelebihan YOLO adalah waktu inferensinya singkat karena seluruh citra diproses dalam satu tahap, "
             "sehingga sesuai untuk aplikasi _/real-time_/ (Hussain, 2023). Selain itu, bobot pralatih YOLO dapat "
             "dilatih ulang (_/fine-tuning_/) dengan dataset kecil untuk kelas baru.")
    isi(doc, "Kekurangan YOLO adalah ketelitiannya bergantung pada kemiripan data latih dengan kondisi pemakaian. "
             "Seperti model _/deep learning_/ lain, YOLO hanya mengenali kelas yang ada pada data latih; objek di luar "
             "kelas tersebut tetap dapat diprediksi sebagai salah satu kelas yang ada. Detektor satu tahap juga "
             "secara historis kurang teliti daripada detektor dua tahap, walaupun selisihnya mengecil pada versi "
             "yang lebih baru (Zou dkk., 2023).")

    sub(doc, "2.6 Dataset dan Anotasi")
    isi(doc, "Dataset untuk deteksi objek terdiri atas citra dan anotasi. Anotasi berisi kelas dan letak setiap "
             "objek. Pada format YOLO, setiap citra memiliki satu berkas teks; setiap baris berisi nomor kelas dan "
             "koordinat kotak (titik tengah x, titik tengah y, lebar, tinggi) yang dinormalisasi terhadap ukuran "
             "citra sehingga bernilai 0 sampai 1.")
    isi(doc, "Dataset dibagi menjadi data latih (_/train_/), data validasi (_/validation_/), dan data uji (_/test_/). "
             "Data latih digunakan untuk memperbarui bobot model. Data validasi digunakan untuk memantau pelatihan "
             "dan memilih model. Data uji hanya digunakan sekali di akhir untuk mengukur kinerja. Bila objek yang "
             "sama muncul di data latih dan data uji, terjadi kebocoran data dan nilai evaluasi menjadi lebih tinggi "
             "daripada kinerja sebenarnya (Kapoor & Narayanan, 2023).")
    isi(doc, "Augmentasi data adalah teknik menambah variasi data latih dengan mengubah citra yang ada, misalnya "
             "rotasi, pembalikan, dan perubahan kecerahan (Mumuni & Mumuni, 2022). Salah satu bentuknya adalah "
             "_/copy-paste augmentation_/, yaitu menempelkan objek dari satu citra ke citra lain secara acak; teknik "
             "sederhana ini terbukti efektif pada segmentasi objek (Ghiasi dkk., 2021).")
    isi(doc, "Anotasi dapat dipercepat dengan model segmentasi. SAM 3 (_/Segment Anything Model_/ 3) adalah model "
             "yang mendeteksi, menyegmentasi, dan melacak objek berdasarkan perintah konsep berupa frasa pendek atau "
             "contoh gambar (Carion dkk., 2025). Hasil anotasi otomatis tetap harus diperiksa oleh manusia.")

    sub(doc, "2.7 Tools dan Framework yang Digunakan")
    isi(doc, "Perangkat lunak yang digunakan dalam penelitian ini ditunjukkan pada Tabel 2.2.")
    caption(doc, "Tabel", "2.2", "Tools dan framework yang digunakan")
    tabel(doc, [
        ["No", "Nama", "Versi", "Kegunaan"],
        ["1", "Python", "3.12 (laptop), 3.12 (Colab)", "Bahasa pemrograman utama"],
        ["2", "PyTorch", "2.14.1 (Colab)", "_/Framework deep learning_/ untuk pelatihan dan inferensi (Ansel dkk., 2024)"],
        ["3", "YOLOv13 (iMoonLab)", "Turunan Ultralytics 8.3.63", "Arsitektur, pelatihan, dan evaluasi model"],
        ["4", "OpenCV", "opencv-python", "Membaca kamera, video, dan citra; menggambar hasil deteksi"],
        ["5", "Roboflow", "Layanan web", "Anotasi (Auto Label SAM 3), pemeriksaan label, dan ekspor dataset"],
        ["6", "Google Colab", "GPU NVIDIA Tesla T4", "Lingkungan pelatihan model"],
        ["7", "Google Drive", "Layanan web", "Penyimpanan dataset, bobot model, dan hasil evaluasi"],
    ], [1.0, 3.2, 3.8, 6.0], tengah_dari=None)

    sub(doc, "2.8 Metode Evaluasi Model")
    isi(doc, "Evaluasi deteksi objek dimulai dengan menentukan apakah sebuah prediksi benar. Prediksi dianggap benar "
             "(_/true positive_/, TP) bila kelasnya sama dengan label dan _/Intersection over Union_/ (IoU) antara "
             "kotak prediksi dan kotak label mencapai ambang tertentu (Padilla dkk., 2021). IoU dihitung dengan "
             "persamaan (1), yaitu luas irisan kotak prediksi dan kotak label dibagi luas gabungan keduanya. Prediksi yang tidak memenuhi syarat tersebut adalah _/false positive_/ (FP), dan label "
             "yang tidak terdeteksi adalah _/false negative_/ (FN).")
    rumus(doc, "IoU = Luas irisan / Luas gabungan", 1)
    isi(doc, "_/Precision_/ adalah proporsi prediksi yang benar dari seluruh prediksi (persamaan 2). _/Recall_/ "
             "adalah proporsi objek yang berhasil terdeteksi dari seluruh objek (persamaan 3). F1-_/score_/ adalah "
             "rata-rata harmonik _/precision_/ dan _/recall_/ (persamaan 4).")
    rumus(doc, "Precision = TP / (TP + FP)", 2)
    rumus(doc, "Recall = TP / (TP + FN)", 3)
    rumus(doc, "F1 = 2 x Precision x Recall / (Precision + Recall)", 4)
    isi(doc, "_/Average precision_/ (AP) adalah luas daerah di bawah kurva _/precision-recall_/ untuk satu kelas. "
             "_/Mean average precision_/ (mAP) adalah rata-rata AP seluruh kelas (persamaan 5), dengan N adalah "
             "jumlah kelas (Padilla dkk., 2021). mAP50 dihitung dengan ambang IoU 0,50. mAP50-95 adalah rata-rata "
             "mAP pada sepuluh ambang IoU, yaitu 0,50 sampai 0,95 dengan selisih 0,05.")
    rumus(doc, "mAP = (AP1 + AP2 + ... + APN) / N", 5)
    isi(doc, "Kecepatan deteksi diukur dengan _/frame per second_/ (FPS), yaitu jumlah bingkai yang selesai diproses "
             "dibagi waktu yang diperlukan (persamaan 6).")
    rumus(doc, "FPS = Jumlah bingkai yang diproses / Waktu proses (detik)", 6)


# ------------------------------------------------------------------ BAB III
KOIN = [
    ["No", "ID koin", "Nominal", "Desain", "Tahun tercetak", "Sisi nominal (_A)", "Sisi lain (_G)"],
    ["1", "R100-01", "Rp100", "Kakatua", "1999", "Latih", "Latih"],
    ["2", "R100-02", "Rp100", "Kakatua", "1999", "Latih", "Latih"],
    ["3", "R100-03", "Rp100", "Kakatua", "2000", "Uji", "Latih"],
    ["4", "R100-04", "Rp100", "Kakatua", "2002", "Latih", "Latih"],
    ["5", "R100-05", "Rp100", "Kakatua", "2005", "Validasi", "Validasi"],
    ["6", "R200-01", "Rp200", "Jalak Bali", "2003", "Latih", "Latih"],
    ["7", "R200-02", "Rp200", "Jalak Bali", "2003", "Uji", "Uji"],
    ["8", "R500-01", "Rp500", "Desain 2016", "2016", "Latih", "Latih"],
    ["9", "R500-02", "Rp500", "Desain 2016", "2016", "Latih", "Latih"],
    ["10", "R500-03", "Rp500", "Desain 2016", "2016", "Latih", "Latih"],
    ["11", "R500-04", "Rp500", "Desain 2016", "2016", "Uji", "Validasi"],
    ["12", "R500-07", "Rp500", "Melati perak", "2003", "Validasi", "Validasi"],
    ["13", "R500-08", "Rp500", "Melati perak", "2003", "Latih", "Latih"],
    ["14", "R1000-01", "Rp1000", "Desain 2016", "2016", "Latih", "Latih"],
    ["15", "R1000-02", "Rp1000", "Desain 2016", "2016", "Validasi", "Validasi"],
    ["16", "R1000-03", "Rp1000", "Desain 2016", "2016", "Latih", "Latih"],
    ["17", "R1000-05", "Rp1000", "Desain 2010 (angklung)", "2010", "Uji", "Latih"],
    ["18", "R1000-06", "Rp1000", "Desain 2010 (angklung)", "2010", "Latih", "Latih"],
    ["19", "R1000-07", "Rp1000", "Desain 2010 (angklung)", "2010", "Latih", "Latih"],
]


def bab3(doc):
    bab(doc, "III", "METODOLOGI PENELITIAN")
    sub(doc, "3.1 Tahapan Penelitian")
    isi(doc, "Tahapan penelitian ditunjukkan pada Gambar 3.1. Penelitian dimulai dengan studi literatur dan analisis "
             "kebutuhan, dilanjutkan dengan pembuatan dataset, pelatihan dan evaluasi model, pengembangan aplikasi, "
             "pengujian, dan penarikan kesimpulan.")
    gambar(doc, "alur_penelitian.png", tinggi_cm=16.5)
    caption(doc, "Gambar", "3.1", "Tahapan penelitian")

    sub(doc, "3.2 Analisis Kebutuhan Sistem")
    isi(doc, "Kebutuhan fungsional aplikasi adalah sebagai berikut.")
    daftar(doc, [
        "Aplikasi menerima masukan dari kamera, berkas video, satu foto, atau satu folder foto.",
        "Aplikasi mendeteksi setiap koin dan menampilkan kotak serta nominalnya.",
        "Aplikasi menjumlahkan nilai koin yang terdeteksi dengan keyakinan minimal 0,50 dan menampilkan totalnya.",
        "Aplikasi tidak menjumlahkan koin kelas sisi_garuda dan menampilkan pesan agar koin dibalik.",
        "Aplikasi menampilkan koin dengan keyakinan 0,25 sampai di bawah 0,50 sebagai “ragu” tanpa "
        "menjumlahkannya.",
        "Aplikasi menampilkan FPS dan dapat menyimpan tangkapan layar serta catatan total per detik.",
    ])
    isi(doc, "Kebutuhan nonfungsional aplikasi adalah dapat dipasang dan dijalankan pada laptop Windows tanpa GPU, "
             "dan tidak memerlukan koneksi internet setelah terpasang. Kebutuhan perangkat ditunjukkan pada "
             "Tabel 3.1.")
    caption(doc, "Tabel", "3.1", "Kebutuhan perangkat keras dan perangkat lunak")
    tabel(doc, [
        ["Perangkat", "Pelatihan model", "Menjalankan aplikasi"],
        ["Perangkat keras", "Google Colab, GPU NVIDIA Tesla T4",
         "Laptop peneliti: [[isi prosesor, RAM, dan GPU bila ada]]"],
        ["Sistem operasi", "Linux (Colab)", "Windows"],
        ["Perangkat lunak", "Python, PyTorch 2.14.1, YOLOv13 (Ultralytics 8.3.63)",
         "Python 3.12.10, YOLOv13 (Ultralytics 8.3.63), OpenCV"],
        ["Kamera", "Kamera ponsel (perekaman dataset)", "Kamera laptop, kamera ponsel, atau berkas video"],
    ], [3.0, 5.5, 5.5], tengah_dari=None)

    sub(doc, "3.3 Pengumpulan Dataset")
    isi(doc, "Dataset dibuat sendiri dari 19 koin milik peneliti. Setiap koin diberi ID tetap dan disimpan di wadah "
             "berlabel; koin tidak ditempeli stiker atau ditulisi agar tanda tersebut tidak ikut terekam. Daftar "
             "koin ditunjukkan pada Tabel 3.2.")
    caption(doc, "Tabel", "3.2", "Daftar koin dan pembagian data setiap sisi")
    tabel(doc, KOIN, [0.8, 1.9, 1.6, 3.2, 1.7, 2.1, 2.1], ukuran=9)
    isi(doc, "Setiap koin direkam dalam dua video menggunakan kamera ponsel: satu video untuk sisi nominal (kode "
             "berkas _A) dan satu video untuk sisi lainnya (kode berkas _G). Koin diletakkan di atas kertas HVS putih "
             "dengan lampu putih, dan kamera diarahkan tegak lurus ke bawah pada jarak sekitar 15 cm. Selama "
             "perekaman, koin digeser ke tengah, kiri, kanan, atas, dan bawah bingkai, lalu diputar 360 derajat.")
    isi(doc, "Dari setiap video diambil 8 _/frame_/ yang tersebar merata sepanjang durasi video menggunakan skrip "
             "Python (video_ke_foto.py) berbasis OpenCV. Hasilnya adalah 302 citra: 18 koin x 2 sisi x 8 citra, "
             "ditambah koin R100-03 yang menghasilkan 7 citra per sisi. Sebagian besar citra berukuran 1920 x 1080 "
             "piksel. Delapan citra R100-05 sisi _G berukuran 721 x 1280 piksel dan sebagian memperlihatkan kardus "
             "berlabel di latar belakang.")

    sub(doc, "3.4 Pembagian Dataset")
    isi(doc, "Dataset dibagi menjadi tiga bagian sesuai ketentuan tugas, yaitu sekitar 70% data latih (_/training_/), "
             "20% data validasi (_/validation_/), dan 10% data uji (_/testing_/). Data latih dipakai model untuk belajar, "
             "data validasi dipakai untuk memantau dan memilih model terbaik selama pelatihan, dan data uji dipakai "
             "untuk menilai model di akhir.")
    isi(doc, "Pembagian dilakukan per video, bukan per citra. Satu video berisi satu sisi dari satu koin, dan "
             "kedelapan citra dari video yang sama selalu masuk ke bagian yang sama. Cara ini dipilih karena citra "
             "dari satu video sangat mirip satu sama lain. Bila citra dari video yang sama tersebar ke data latih dan "
             "data uji, model seolah-olah diuji dengan citra yang sudah pernah dilihatnya, sehingga hasil uji menjadi "
             "terlalu tinggi. Dengan pembagian per video, sisi koin pada data uji tidak pernah dilihat model saat "
             "pelatihan, sesuai ketentuan bahwa pengujian harus memakai data yang tidak digunakan dalam pelatihan.")
    isi(doc, "Video untuk data uji dan data validasi dipilih agar setiap kelas terwakili. Data uji berisi satu video "
             "untuk setiap kelas, yaitu 5 video. Data validasi berisi 7 video. Koin R200-02 dan R500-04 sama sekali "
             "tidak dipakai dalam pelatihan, karena kedua sisinya masuk ke data uji atau data validasi. Pembagian "
             "setiap sisi koin ditunjukkan pada dua kolom terakhir Tabel 3.2, dan jumlahnya pada Tabel 3.3.")
    caption(doc, "Tabel", "3.3", "Pembagian dataset")
    tabel(doc, [
        ["Bagian", "Jumlah video", "Jumlah citra", "Persentase", "Ketentuan"],
        ["Data latih", "26", "207", "68,5%", "70%"],
        ["Data validasi", "7", "56", "18,5%", "20%"],
        ["Data uji", "5", "39", "12,9%", "10%"],
        ["Jumlah", "38", "302", "100%", "100%"],
    ], [3.2, 2.4, 2.4, 2.4, 2.4])
    isi(doc, "Persentase pada Tabel 3.3 tidak tepat 70%, 20%, dan 10%, karena citra dalam satu video (7 atau 8 citra) tidak "
             "boleh dipisah, dan data uji harus memuat kelima kelas. Selisihnya paling besar 2,9 poin persen. "
             "Jumlah citra setiap kelas ditunjukkan pada Tabel 3.4. Setiap citra berisi tepat satu koin, sehingga "
             "jumlah label sama dengan jumlah citra. Data validasi tidak berisi kelas rp200, karena Rp200 hanya "
             "memiliki 2 koin: sisi nominal koin pertama dipakai untuk data latih dan sisi nominal koin kedua untuk "
             "data uji.")
    caption(doc, "Tabel", "3.4", "Jumlah citra per kelas")
    tabel(doc, [
        ["Kelas", "Data latih", "Data validasi", "Data uji", "Jumlah"],
        ["rp100", "24", "8", "7", "39"],
        ["rp200", "8", "0", "8", "16"],
        ["rp500", "56", "16", "8", "80"],
        ["rp1000", "72", "16", "8", "96"],
        ["sisi_garuda", "47", "16", "8", "71"],
        ["Jumlah", "207", "56", "39", "302"],
    ], [3.5, 2.2, 2.2, 2.2, 2.2])

    sub(doc, "3.5 Preprocessing Data")
    isi(doc, "Tahap _/preprocessing_/ yang dilakukan adalah sebagai berikut.")
    daftar(doc, [
        "Ekspor dataset dari Roboflow versi 1 hanya menggunakan _/auto-orient_/ (menyesuaikan arah citra dengan "
        "data EXIF). Roboflow tidak digunakan untuk mengubah ukuran citra maupun augmentasi.",
        "Pengubahan ukuran ke 640 atau 960 piksel dilakukan otomatis oleh YOLOv13 saat pelatihan.",
        "Kotak label diubah menjadi poligon elips 32 titik yang tepat berada di dalam kotak. Alasannya, koin "
        "berbentuk lingkaran, dan augmentasi rotasi pada kotak biasa membuat kotak hasil rotasi melebar (pada uji "
        "awal rata-rata 24% dan paling besar 41%), sedangkan rotasi poligon elips menghasilkan kotak yang tetap "
        "pas. Tanpa rotasi, kotak yang dihitung dari poligon sama dengan kotak asal.",
        "Augmentasi _/copy-paste_/ bawaan YOLOv13 menjadi aktif bila label berupa poligon, sehingga nilainya "
        "diatur 0 pada semua eksperimen agar hanya variabel yang diuji yang berubah.",
        "Sebelum pelatihan, notebook memeriksa secara otomatis bahwa kelas setiap citra sesuai nama berkasnya, "
        "setiap citra berisi satu kotak, dan setiap koin berada pada split yang benar. Pelatihan dihentikan bila "
        "ada ketidaksesuaian.",
    ])

    sub(doc, "3.6 Anotasi Dataset")
    isi(doc, "Anotasi dilakukan di Roboflow dengan lima kelas yang urutannya tetap: rp100 (0), rp1000 (1), rp200 "
             "(2), rp500 (3), dan sisi_garuda (4). Aturan pelabelan ditunjukkan pada Tabel 3.5.")
    caption(doc, "Tabel", "3.5", "Aturan pelabelan kelas")
    tabel(doc, [
        ["Kelas", "Citra yang diberi label"],
        ["rp100", "Sisi nominal Rp100 (kode _A)"],
        ["rp200", "Sisi nominal Rp200 (kode _A)"],
        ["rp500", "Sisi nominal Rp500, ditambah sisi tokoh Rp500 desain 2016 (R500-01 sampai R500-04, kode _G)"],
        ["rp1000", "Kedua sisi Rp1000, karena kedua sisi Rp1000 dapat dibedakan dari nominal lain"],
        ["sisi_garuda", "Sisi Garuda Rp100, Rp200, dan Rp500 melati (kode _G), yang tidak memuat angka nominal"],
    ], [3.0, 11.0], tengah_dari=None)
    isi(doc, "Label awal dibuat dengan fitur Auto Label Roboflow yang menggunakan model SAM 3 (Carion dkk., 2025), "
             "dikerjakan per kelompok kelas. Pemeriksaan menemukan bahwa 32 citra sisi tokoh Rp500 desain 2016 "
             "awalnya diberi kelas sisi_garuda; label tersebut diperbaiki menjadi rp500. Setelah perbaikan, seluruh "
             "302 citra diperiksa secara data: setiap citra berisi tepat satu kotak, kelas sesuai aturan Tabel 3.5 "
             "berdasarkan nama berkas, dan split sesuai Tabel 3.2. Pemeriksaan visual hanya dilakukan pada contoh "
             "citra, bukan pada setiap citra; hal ini dicatat sebagai keterbatasan. Contoh hasil anotasi "
             "ditunjukkan pada Gambar 3.2. Kotak merah adalah kotak label, dan tulisan kuning di atasnya adalah "
             "nama kelas.")
    gambar(doc, "contoh_anotasi.png", lebar_cm=15)
    caption(doc, "Gambar", "3.2", "Contoh hasil anotasi dataset")

    sub(doc, "3.7 Implementasi Algoritma YOLO")
    isi(doc, "YOLOv13 dipasang dari repositori iMoonLab di Google Colab. Model dibangun dari konfigurasi YOLOv13-S "
             "dengan lima kelas dan diinisialisasi dengan bobot pralatih yolov13s.pt (_/transfer learning_/). Dua "
             "penyesuaian teknis diperlukan: fungsi np.trapz pada pustaka diganti dengan np.trapezoid karena "
             "fungsi lama tidak tersedia pada NumPy versi baru, dan pengiriman data analitik pustaka dimatikan "
             "(sync=False).")
    isi(doc, "Empat eksperimen dijalankan. Setiap eksperimen hanya mengubah satu variabel dibandingkan E1 "
             "(Tabel 3.6).")
    caption(doc, "Tabel", "3.6", "Rancangan eksperimen")
    tabel(doc, [
        ["Eksperimen", "Ukuran citra", "Batch", "Variabel yang diubah"],
        ["E1", "640", "16", "Tidak ada (pengaturan bawaan, pembanding)"],
        ["E2", "640", "16", "Augmentasi rotasi acak 0 sampai 180 derajat (degrees=180)"],
        ["E3", "960", "8", "Ukuran citra masukan 960 piksel"],
        ["E4", "640", "16", "Penambahan data sintetis banyak koin (subbab 3.8)"],
    ], [2.4, 2.4, 1.6, 7.6])
    isi(doc, "Pengaturan yang sama untuk semua eksperimen adalah: maksimal 100 _/epoch_/, _/patience_/ 30 (pelatihan "
             "berhenti bila mAP validasi tidak membaik selama 30 _/epoch_/), _/seed_/ 42, mode _/deterministic_/, dan "
             "augmentasi bawaan YOLOv13 lainnya tidak diubah.")

    sub(doc, "3.8 Proses Training Model")
    isi(doc, "Pelatihan dijalankan di Google Colab dengan GPU NVIDIA Tesla T4. Dataset diunduh dari Roboflow, diperiksa "
             "otomatis, lalu dilatih. Bobot terbaik (best.pt), bobot terakhir (last.pt), grafik, dan metrik disimpan "
             "ke Google Drive. Bila sesi Colab terputus, notebook melanjutkan pelatihan dari last.pt.")
    isi(doc, "Pada pengujian awal aplikasi, model E1 sampai E3 gagal pada foto berlatar gelap bergambar dan foto "
             "berisi banyak koin (subbab 4.5). Penyebab yang paling mungkin adalah seluruh citra dataset berlatar "
             "kertas putih dan berisi tepat satu koin. Karena peneliti tidak merekam ulang, E4 menambahkan data "
             "sintetis dengan teknik _/copy-paste_/ (Ghiasi dkk., 2021) dengan aturan berikut.")
    daftar(doc, [
        "Setiap koin dipotong dari citranya menggunakan elips sesuai kotak label, dengan tepi yang dihaluskan.",
        "Satu sampai tiga koin ditempel pada satu latar dengan diameter 8% sampai 35% sisi pendek citra "
        "(pembesaran paling banyak 2,5 kali), diputar 0 sampai 360 derajat, diberi variasi kecerahan dan bayangan, "
        "dan tidak saling menumpuk.",
        "Latar terdiri atas 35% potongan citra asli di luar daerah koin dan 65% latar acak (warna polos, gradasi, "
        "pola warna, serta bentuk dan tulisan). Kecerahan seluruh citra diacak 0,45 sampai 1,15 kali, 20% citra "
        "dikaburkan, dan 10% citra tidak berisi koin sebagai contoh negatif.",
        "Jumlah citra sintetis adalah 800 untuk data latih, 160 untuk data validasi, dan 200 untuk data uji "
        "sintetis. Koin dan latar setiap split hanya diambil dari split yang sama, sehingga tidak terjadi "
        "kebocoran data.",
        "Data uji asli (39 citra) tidak diubah agar hasil E4 dapat dibandingkan dengan E1 sampai E3. Data uji "
        "sintetis dilaporkan terpisah.",
    ])
    gambar(doc, "sintetis.jpg", lebar_cm=13)
    caption(doc, "Gambar", "3.3", "Contoh citra sintetis E4 beserta kotak labelnya")

    sub(doc, "3.9 Pengembangan Aplikasi")
    isi(doc, "Aplikasi dikembangkan dengan Python dan OpenCV dalam satu berkas, app_koin.py, tanpa antarmuka web agar "
             "pemasangan pada laptop ringan. Alur aplikasi ditunjukkan pada Gambar 3.4.")
    gambar(doc, "alur_aplikasi.png", tinggi_cm=13)
    caption(doc, "Gambar", "3.4", "Alur kerja aplikasi penghitung koin")
    isi(doc, "Aturan penghitungan pada aplikasi adalah sebagai berikut.")
    daftar(doc, [
        "Nilai setiap kelas: rp100 = 100, rp200 = 200, rp500 = 500, dan rp1000 = 1.000 rupiah. Kelas sisi_garuda "
        "tidak memiliki nilai.",
        "Koin dijumlahkan bila keyakinannya minimal 0,50. Koin dengan keyakinan 0,25 sampai di bawah 0,50 "
        "ditampilkan sebagai “ragu” dan tidak dijumlahkan.",
        "NMS dijalankan lintas kelas (_/agnostic NMS_/), karena satu kotak mewakili satu koin. Tanpa pengaturan "
        "ini, satu koin dapat memperoleh dua kotak dengan kelas berbeda dan terhitung dua kali.",
        "Pada mode kamera dan video, total yang ditampilkan adalah median dari 5 bingkai terakhir agar angka tidak "
        "berubah-ubah akibat satu bingkai yang salah.",
        "Kamera dibaca pada _/thread_/ terpisah agar bingkai yang diproses selalu bingkai terbaru.",
    ])
    isi(doc, "Mode yang tersedia adalah kamera (--sumber), berkas video (--video), satu foto (--gambar), dan satu "
             "folder foto (--folder). Mode folder dapat diberi berkas kunci jawaban (--kunci) berisi total yang "
             "benar untuk setiap foto, lalu aplikasi menghitung persentase foto yang totalnya tepat.")

    sub(doc, "3.10 Skenario Pengujian")
    isi(doc, "Skenario pengujian ditunjukkan pada Tabel 3.7.")
    caption(doc, "Tabel", "3.7", "Skenario pengujian")
    tabel(doc, [
        ["No", "Pengujian", "Data", "Ukuran keberhasilan"],
        ["1", "Pengujian dataset", "Data uji 39 citra (5 video) yang tidak dilatih; data uji sintetis 200 "
                                   "citra (khusus E4)", "_/Precision_/, _/recall_/, F1, mAP50"],
        ["2", "Pengujian gambar", "Foto ponsel peneliti, 1 sampai 3 koin",
         "Persentase foto dengan total tepat"],
        ["3", "Pengujian video", "Berkas video koin", "Kesesuaian total dengan jumlah sebenarnya; FPS"],
        ["4", "Pengujian _/real-time_/", "Kamera laptop atau ponsel", "Kesesuaian total dengan jumlah sebenarnya; FPS"],
    ], [0.9, 3.0, 6.0, 4.1], tengah_dari=None)
    isi(doc, "Foto dan video untuk pengujian 2 sampai 4 hanya digunakan untuk pengujian dan tidak digunakan untuk "
             "pelatihan. Pengujian 2 sampai 4 hanya menggunakan koin yang termasuk dalam batasan masalah.")

    sub(doc, "3.11 Metode Evaluasi")
    isi(doc, "Evaluasi dataset menggunakan fungsi validasi YOLOv13 pada data validasi dan data uji, dengan ambang IoU "
             "0,50 untuk mAP50. Nilai F1 dihitung dari _/precision_/ dan _/recall_/ dengan rumus F1 pada subbab 2.8. _/Confusion "
             "matrix_/ data uji digunakan untuk melihat kelas yang tertukar. Model final dipilih berdasarkan mAP50 "
             "data validasi, bukan data uji, agar data uji tetap menjadi penilaian akhir yang tidak memengaruhi "
             "pemilihan model.")
    isi(doc, "Evaluasi aplikasi menggunakan persentase foto atau bingkai dengan total yang tepat, yaitu jumlah foto "
             "yang total hitungan aplikasinya sama dengan total sebenarnya dibagi jumlah seluruh foto. Kecepatan "
             "diukur dalam FPS (subbab 2.8) menggunakan opsi --tanpa-jendela dan --maks-frame pada aplikasi.")


# ------------------------------------------------------------------ BAB IV
def tabel_ringkas(split):
    baris = [["Eksperimen", "Precision", "Recall", "F1", "mAP50", "mAP50-95"]]
    for e in EKS:
        m = MET[e][(split, "SEMUA")]
        baris.append([e, angka(m["precision"]), angka(m["recall"]), angka(f1(m["precision"], m["recall"])),
                      angka(m["mAP50"]), angka(m["mAP50-95"])])
    baris.append(["E4", "[[menunggu]]", "[[menunggu]]", "[[menunggu]]", "[[menunggu]]", "[[menunggu]]"])
    return baris


def tabel_kelas():
    baris = [["Kelas", "E1 P", "E1 R", "E1 F1", "E1 mAP50", "E2 mAP50", "E3 P", "E3 R", "E3 F1", "E3 mAP50"]]
    for k in KELAS + ["SEMUA"]:
        r = [k if k != "SEMUA" else "Semua kelas"]
        m1, m2, m3 = (MET[e][("test", k)] for e in EKS)
        r += [angka(m1["precision"]), angka(m1["recall"]), angka(f1(m1["precision"], m1["recall"])),
              angka(m1["mAP50"]), angka(m2["mAP50"]),
              angka(m3["precision"]), angka(m3["recall"]), angka(f1(m3["precision"], m3["recall"])),
              angka(m3["mAP50"])]
        baris.append(r)
    return baris


def bab4(doc):
    bab(doc, "IV", "HASIL DAN PEMBAHASAN")
    sub(doc, "4.1 Implementasi Sistem")
    isi(doc, "Aplikasi dipasang pada laptop Windows peneliti dengan Python 3.12.10 dalam _/virtual environment_/. "
             "YOLOv13 dipasang dari repositori iMoonLab tanpa memasang ulang dependensinya (pip install --no-deps "
             "-e yolov13), karena berkas dependensi repositori mengunci PyTorch 2.2.2 dan Python 3.11. Pemasangan "
             "diverifikasi dengan menampilkan versi pustaka (Ultralytics 8.3.63 dari folder yolov13) dan memuat "
             "model best.pt dengan lima kelas. Gambar 4.1 menunjukkan terminal saat pemasangan selesai.")
    gambar(doc, "instalasi.png", lebar_cm=14)
    caption(doc, "Gambar", "4.1", "Pemasangan pustaka aplikasi pada laptop peneliti")
    isi(doc, "Aplikasi dijalankan dari Command Prompt. Perintah utama adalah python app_koin.py untuk kamera, "
             "python app_koin.py --gambar foto.jpg untuk satu foto, dan python app_koin.py --folder uji_nyata "
             "--kunci uji_nyata/kunci.csv untuk pengujian satu folder. Hasil deteksi digambar di sisi kiri dan "
             "panel total di sisi kanan, seperti pada Gambar 4.8 dan Gambar 4.9.")

    sub(doc, "4.2 Hasil Training Model")
    isi(doc, "Ringkasan pelatihan E1 sampai E3 ditunjukkan pada Tabel 4.1. Epoch terbaik adalah epoch dengan nilai "
             "_/fitness_/ tertinggi pada data validasi, yaitu 0,1 x mAP50 + 0,9 x mAP50-95, yang digunakan "
             "Ultralytics untuk menyimpan best.pt.")
    caption(doc, "Tabel", "4.1", "Ringkasan proses pelatihan")
    baris = [["Eksperimen", "Epoch dijalankan", "Epoch terbaik", "Durasi (menit)", "Keterangan"]]
    for e in EKS:
        t = TRN[e]
        ket = "Berhenti dini (_/patience_/ 30)" if t["epoch"] < 100 else "Mencapai batas 100 epoch"
        baris.append([e, str(t["epoch"]), str(t["best"]), angka(t["detik"] / 60, 1), ket])
    baris.append(["E4", "[[menunggu]]", "[[menunggu]]", "[[menunggu]]",
                  "Terputus pada epoch 99, dilanjutkan bila kuota GPU tersedia"])
    tabel(doc, baris, [2.6, 2.3, 2.1, 2.1, 4.9], ukuran=9)
    isi(doc, "Grafik pelatihan E1, E2, dan E3 ditunjukkan pada Gambar 4.2 sampai Gambar 4.4. Pada ketiga "
             "eksperimen, nilai box_loss, cls_loss, dan dfl_loss data latih menurun sepanjang pelatihan, dan nilai "
             "_/loss_/ data validasi juga menurun. Hal ini menunjukkan bahwa model belajar dari data latih tanpa "
             "tanda _/overfitting_/ yang jelas pada data validasi. Nilai val/cls_loss dan mAP berfluktuasi tajam pada "
             "epoch-epoch awal, lalu cenderung stabil pada paruh kedua pelatihan.")
    for i, e in enumerate(EKS, 2):
        gambar(doc, f"{e}_results.png", lebar_cm=14)
        caption(doc, "Gambar", f"4.{i}", f"Grafik hasil pelatihan {e}")
    isi(doc, "[[Grafik pelatihan E4 (results.png) ditambahkan setelah pelatihan E4 selesai]]")

    sub(doc, "4.3 Hasil Pengujian Dataset")
    isi(doc, "Tabel 4.2 menunjukkan hasil evaluasi pada data validasi dan Tabel 4.3 pada data uji. Data validasi "
             "berisi 48 citra dari 3 koin, dan data uji berisi 64 citra dari 4 koin yang tidak digunakan saat "
             "pelatihan.")
    caption(doc, "Tabel", "4.2", "Hasil evaluasi pada data validasi")
    tabel(doc, tabel_ringkas("val"), [2.4, 2.3, 2.3, 2.3, 2.3, 2.4])
    caption(doc, "Tabel", "4.3", "Hasil evaluasi pada data uji")
    tabel(doc, tabel_ringkas("test"), [2.4, 2.3, 2.3, 2.3, 2.3, 2.4])
    v = {e: MET[e][("val", "SEMUA")]["mAP50"] for e in EKS}
    u = {e: MET[e][("test", "SEMUA")]["mAP50"] for e in EKS}
    isi(doc, f"Pada data validasi, mAP50 tertinggi diperoleh E1 ({angka(v['E1'])}), sedangkan E2 dan E3 sama-sama "
             f"{angka(v['E2'])}. Pada data uji, mAP50 tertinggi diperoleh E3 ({angka(u['E3'])}), diikuti E1 "
             f"({angka(u['E1'])}) dan E2 ({angka(u['E2'])}). Semua eksperimen mengalami penurunan dari data validasi "
             "ke data uji. Penurunan ini dibahas pada subbab 4.10. Data validasi E4 berisi 48 citra asli ditambah 160 "
             "citra sintetis, sehingga nilai validasi E4 tidak dapat dibandingkan langsung dengan E1 sampai E3; "
             "[[laporkan juga nilai E4 pada 48 citra validasi asli saja bila tersedia]].")
    isi(doc, "Hasil per kelas pada data uji ditunjukkan pada Tabel 4.4 (P = _/precision_/, R = _/recall_/).")
    caption(doc, "Tabel", "4.4", "Hasil per kelas pada data uji")
    tabel(doc, tabel_kelas(), [2.2, 1.1, 1.1, 1.1, 1.5, 1.5, 1.1, 1.1, 1.1, 1.5], ukuran=8)
    isi(doc, "Kelas rp1000 dan rp500 memperoleh mAP50 di atas 0,92 pada E1 dan E3. Kelas rp200 memperoleh nilai "
             f"terendah pada semua eksperimen; pada E1, _/recall_/ rp200 adalah {angka(MET['E1'][('test','rp200')]['recall'])}, "
             "yang berarti tidak ada koin Rp200 uji yang terdeteksi sebagai rp200 pada ambang keyakinan yang "
             "digunakan. Kelas sisi_garuda memiliki _/recall_/ 1,000 tetapi _/precision_/ rendah (0,547 pada E1 dan "
             "0,540 pada E3), yang berarti banyak koin dari kelas lain diprediksi sebagai sisi_garuda.")
    isi(doc, "Hasil E4 pada data uji sintetis: [[isi precision, recall, F1, dan mAP50 E4 pada test_sintetis "
             "setelah pelatihan E4 selesai]].")

    sub(doc, "4.4 Hasil Deteksi Objek")
    isi(doc, "_/Confusion matrix_/ data uji E1, E2, dan E3 ditunjukkan pada Gambar 4.5 sampai Gambar 4.7. Sumbu "
             "mendatar adalah kelas sebenarnya (_/True_/) dan sumbu tegak adalah kelas prediksi (_/Predicted_/). Kolom "
             "background menunjukkan prediksi pada daerah yang tidak berisi koin berlabel (_/false positive_/).")
    for i, e in enumerate(EKS, 5):
        gambar(doc, f"{e}_cm_test.png", lebar_cm=11.5)
        caption(doc, "Gambar", f"4.{i}", f"_/Confusion matrix_/ data uji {e}")
    isi(doc, "Berdasarkan Gambar 4.5 sampai Gambar 4.7, kesalahan terbesar terjadi pada koin Rp200 dan Rp100 yang "
             "diprediksi sebagai sisi_garuda. Pada E1, 7 dari 8 citra Rp200 dan 4 dari 8 citra Rp100 diprediksi "
             "sebagai sisi_garuda. Pada E2, seluruh 8 citra Rp200 dan 7 dari 8 citra Rp100 diprediksi sebagai "
             "sisi_garuda. Pada E3, 7 dari 8 citra Rp200 dan 3 dari 8 citra Rp100 diprediksi sebagai sisi_garuda. "
             "Sebaliknya, 14 dari 16 citra Rp1000 dikenali dengan benar pada ketiga eksperimen.")

    sub(doc, "4.5 Pengujian Menggunakan Gambar")
    isi(doc, "Pengujian awal dilakukan dengan 7 foto ponsel peneliti menggunakan model E3 dan pengaturan bawaan "
             "aplikasi (ukuran citra 640 piksel dan ambang penjumlahan 0,50). Ukuran 640 piksel berbeda dengan "
             "ukuran latih E3 (960 piksel). Hasilnya ditunjukkan pada Tabel 4.5.")
    caption(doc, "Tabel", "4.5", "Hasil pengujian awal dengan foto (model E3)")
    tabel(doc, [
        ["No", "Isi foto", "Latar", "Hasil aplikasi", "Penilaian"],
        ["1", "1 koin Rp100, sisi Garuda", "Kertas putih", "BALIK KOIN (0,66), total Rp0", "Sesuai"],
        ["2", "1 koin Rp100, sisi nominal", "Kertas putih dan kardus",
         "Rp100 (0,62), total Rp100; panel juga mencatat 2 koin BALIK dan 2 koin ragu pada daerah kardus dan kertas",
         "Total sesuai; ada 4 deteksi palsu yang tidak dijumlahkan"],
        ["3", "1 koin Rp200", "Alas mouse gelap bergambar", "Satu kotak selebar foto berlabel Rp500", "Tidak sesuai"],
        ["4", "5 sampai 10 koin campuran", "Alas mouse gelap bergambar", "Satu kotak selebar foto berlabel Rp500",
         "Tidak sesuai"],
        ["5", "5 sampai 10 koin campuran", "Alas mouse gelap bergambar", "Satu kotak selebar foto berlabel Rp500",
         "Tidak sesuai"],
        ["6", "5 sampai 10 koin campuran", "Alas mouse gelap bergambar", "Satu kotak selebar foto berlabel Rp500",
         "Tidak sesuai"],
        ["7", "1 koin Rp500 desain 2016, sisi tokoh", "Alas mouse gelap bergambar", "Status ragu, total Rp0",
         "Tidak sesuai"],
    ], [0.8, 3.2, 2.9, 4.2, 2.9], ukuran=9, tengah_dari=None)
    isi(doc, "Model berhasil pada foto berlatar kertas putih yang menyerupai data latih (Gambar 4.8), tetapi gagal "
             "pada foto berlatar gelap bergambar dan foto berisi banyak koin (Gambar 4.9). Foto nomor 4 sampai 6 "
             "juga memuat koin yang tidak termasuk batasan masalah (Rp500 melati kuning, Rp1000 bimetal, dan Rp100 "
             "desain lama), sehingga foto tersebut tidak dapat dinilai sepenuhnya.")
    gambar_jajar(doc, ["uji_22.jpg", "uji_23.jpg"], 8.5, ["(a) Foto 1", "(b) Foto 2"])
    caption(doc, "Gambar", "4.8", "Hasil aplikasi pada foto berlatar kertas putih")
    gambar_jajar(doc, ["uji_24.jpg", "uji_25.jpg"], 8.5, ["(a) Foto 3", "(b) Foto 4"])
    caption(doc, "Gambar", "4.9", "Hasil aplikasi pada foto berlatar gelap bergambar")
    isi(doc, "Pengujian ulang dengan model [[E4 atau model final]] pada [[jumlah]] foto yang hanya berisi koin dalam "
             "batasan masalah menghasilkan [[X dari Y foto (Z%)]] dengan total tepat. Perintah yang digunakan: "
             "python app_koin.py --folder uji_nyata --kunci uji_nyata/kunci.csv. Rincian per foto dilampirkan pada "
             "Dokumentasi Pengujian.")

    sub(doc, "4.6 Pengujian Menggunakan Video")
    isi(doc, "Pengujian video dilakukan dengan perintah python app_koin.py --video uji.mp4 --log hasil_video.csv. "
             "[[Isi: jumlah video, jumlah dan nominal koin pada setiap video, total sebenarnya, total yang "
             "ditampilkan aplikasi, persentase detik dengan total tepat dari berkas log, dan FPS rata-rata]].")

    sub(doc, "4.7 Pengujian Real-Time")
    isi(doc, "Pengujian _/real-time_/ dilakukan dengan kamera [[laptop atau ponsel]] menggunakan perintah python "
             "app_koin.py --log hasil_kamera.csv. [[Isi: skenario (jumlah koin, latar, pencahayaan), total "
             "sebenarnya, total yang ditampilkan, FPS yang tampil di layar, dan tangkapan layar]].")

    sub(doc, "4.8 Analisis Precision, Recall, dan mAP")
    p1, p3 = MET["E1"][("test", "SEMUA")], MET["E3"][("test", "SEMUA")]
    isi(doc, f"Pada data uji, E1 memiliki _/precision_/ {angka(p1['precision'])} dan _/recall_/ {angka(p1['recall'])}, "
             f"sedangkan E3 memiliki _/precision_/ {angka(p3['precision'])} dan _/recall_/ {angka(p3['recall'])}. "
             "Artinya, E1 lebih jarang salah memberi label tetapi lebih banyak melewatkan koin, sedangkan E3 "
             f"menemukan lebih banyak koin dengan lebih banyak kesalahan label. Nilai F1 keduanya hampir sama "
             f"({angka(f1(p1['precision'], p1['recall']))} dan {angka(f1(p3['precision'], p3['recall']))}). "
             "Pada aplikasi penghitung, kedua jenis kesalahan sama-sama membuat total salah, sehingga F1 dan "
             "persentase total tepat lebih relevan daripada salah satu dari _/precision_/ atau _/recall_/ saja.")
    isi(doc, "Nilai mAP50 dan mAP50-95 hampir sama pada semua baris Tabel 4.2 sampai Tabel 4.4, misalnya mAP50 dan "
             f"mAP50-95 data uji E3 sama-sama {angka(p3['mAP50'])}. Hal ini tidak lazim, karena mAP50-95 "
             "menggunakan ambang IoU yang lebih ketat dan biasanya lebih rendah daripada mAP50. Penyebabnya belum "
             "diketahui. Dugaan sementara berkaitan dengan label poligon elips yang menghasilkan kotak yang sangat "
             "pas dengan koin berbentuk lingkaran, tetapi dugaan ini belum diuji. Oleh karena itu, analisis pada "
             "laporan ini menggunakan mAP50, dan nilai mAP50-95 tidak dijadikan dasar kesimpulan.")

    sub(doc, "4.9 Analisis Kecepatan Deteksi")
    isi(doc, "Durasi pelatihan pada GPU Tesla T4 adalah sekitar 20 menit untuk E1 dan E2 (ukuran 640) dan sekitar "
             "43 menit untuk E3 (ukuran 960, berhenti pada epoch 92). Ukuran 960 memerlukan waktu sekitar dua kali "
             "lebih lama walaupun jumlah epochnya lebih sedikit.")
    isi(doc, "Kecepatan aplikasi pada laptop peneliti diukur dengan perintah python app_koin.py --video uji.mp4 "
             "--tanpa-jendela --maks-frame 300. Hasil: [[FPS pada ukuran 640 dan 960, pada CPU laptop]]. "
             "[[Tuliskan apakah FPS tersebut memenuhi syarat real-time, dengan ambang FPS yang disepakati "
             "dengan dosen]].")

    sub(doc, "4.10 Pembahasan Hasil Penelitian")
    isi(doc, "Pembahasan hasil penelitian adalah sebagai berikut.")
    daftar(doc, [
        "Nilai mAP50 data validasi (0,971 sampai 0,986) lebih tinggi daripada data uji (0,726 sampai 0,843). Data "
        "validasi hanya berisi 3 koin dan tidak memuat koin Rp200, sedangkan data uji memuat Rp200. Karena itu, "
        "nilai validasi tidak dapat dianggap mewakili kinerja pada koin baru.",
        "Rp200 adalah kelas terlemah. Data latih hanya memuat 1 koin Rp200 (8 citra sisi nominal), sedangkan "
        "sisi_garuda memiliki 39 citra latih dari tiga nominal berwarna perak. Ketidakseimbangan ini menjadi "
        "dugaan utama mengapa Rp200 dan Rp100 sering diprediksi sebagai sisi_garuda. Dugaan ini belum diuji dengan "
        "data tambahan.",
        "Augmentasi rotasi (E2) menurunkan mAP50 data uji dari 0,771 menjadi 0,726, tetapi menaikkan mAP50 rp200 "
        "dari 0,279 menjadi 0,532. Ukuran citra 960 (E3) menaikkan mAP50 data uji menjadi 0,843. Setiap "
        "eksperimen hanya dilatih satu kali dengan satu _/seed_/ dan data uji hanya berisi 8 sampai 16 citra per "
        "kelas, sehingga selisih kecil antareksperimen belum dapat disimpulkan sebagai pengaruh yang pasti.",
        "Sesuai metode pada subbab 3.11, model final dipilih berdasarkan data validasi. Di antara E1 sampai E3, "
        "mAP50 validasi tertinggi adalah E1. Model final adalah [[isi setelah E4 selesai: E1 atau E4, beserta "
        "alasannya berdasarkan data validasi]].",
        "Pengujian dengan foto ponsel menunjukkan bahwa nilai mAP pada data uji hanya mewakili kondisi yang sama "
        "dengan dataset, yaitu satu koin berlatar putih. Pada latar gelap bergambar dan foto banyak koin, model "
        "E3 gagal. E4 dirancang untuk mengurangi masalah ini dengan data sintetis; hasilnya: [[isi setelah "
        "pengujian ulang]].",
    ])


# ------------------------------------------------------------------ BAB V
def bab5(doc):
    bab(doc, "V", "PENUTUP")
    sub(doc, "5.1 Kesimpulan")
    isi(doc, "Berdasarkan hasil penelitian, kesimpulan yang diperoleh adalah sebagai berikut.")
    p1, p3 = MET["E1"][("test", "SEMUA")], MET["E3"][("test", "SEMUA")]
    daftar(doc, [
        "Aplikasi penghitung total uang logam berbasis YOLOv13-S telah dikembangkan dengan Python dan OpenCV. "
        "Aplikasi mendeteksi koin dari kamera, video, foto, atau folder foto, menjumlahkan koin dengan keyakinan "
        "minimal 0,50, dan meminta pengguna membalik koin yang terdeteksi sebagai sisi_garuda.",
        f"Pada data uji berupa 4 koin yang tidak dilatih, model E1 memperoleh precision {angka(p1['precision'])}, "
        f"recall {angka(p1['recall'])}, F1 {angka(f1(p1['precision'], p1['recall']))}, dan mAP50 {angka(p1['mAP50'])}; "
        f"model E3 memperoleh precision {angka(p3['precision'])}, recall {angka(p3['recall'])}, F1 "
        f"{angka(f1(p3['precision'], p3['recall']))}, dan mAP50 {angka(p3['mAP50'])}. Hasil model final: "
        "[[isi setelah E4 selesai]].",
        "Dibandingkan E1, augmentasi rotasi (E2) menurunkan mAP50 data uji, sedangkan ukuran citra 960 (E3) "
        "menaikkannya. Karena setiap eksperimen hanya dilatih satu kali pada data uji yang kecil, perbedaan ini "
        "belum dapat dipastikan. Pengaruh data sintetis (E4): [[isi setelah E4 selesai]].",
        "Kecepatan aplikasi pada laptop peneliti adalah [[isi FPS]].",
    ])
    sub(doc, "5.2 Saran Pengembangan")
    isi(doc, "Keterbatasan penelitian ini dan saran untuk penelitian berikutnya adalah sebagai berikut.")
    daftar(doc, [
        "Jumlah koin perlu ditambah, terutama Rp200 yang hanya memiliki 1 koin latih dan 1 koin uji serta tidak "
        "memiliki koin validasi. Hasil kelas rp200 pada penelitian ini tidak dapat digeneralisasi.",
        "Dataset perlu memuat foto nyata berisi banyak koin dengan berbagai latar dan pencahayaan, karena seluruh "
        "citra dataset saat ini berlatar putih dan berisi satu koin. Data sintetis E4 bukan pengganti foto nyata.",
        "Setiap eksperimen perlu diulang dengan beberapa _/seed_/ agar perbedaan antareksperimen dapat diuji secara "
        "statistik.",
        "Penyebab nilai mAP50 yang sama dengan mAP50-95 perlu diselidiki, misalnya dengan melatih ulang "
        "menggunakan label kotak biasa.",
        "Model perlu dilengkapi cara menolak koin di luar cakupan (misalnya koin asing atau desain lama), karena "
        "model saat ini selalu memilih salah satu dari lima kelas.",
        "Anotasi otomatis perlu diperiksa secara visual pada setiap citra, bukan hanya pada contoh citra.",
    ])


# ------------------------------------------------------------------ daftar pustaka dan lampiran
PUSTAKA = [
    "Alzubaidi, L., Zhang, J., Humaidi, A. J., Al-Dujaili, A., Duan, Y., Al-Shamma, O., Santamaría, J., Fadhel, M. A., Al-Amidie, M., & Farhan, L. (2021). Review of deep learning: Concepts, CNN architectures, challenges, applications, future directions. _/Journal of Big Data, 8_/(1), 53. https://doi.org/10.1186/s40537-021-00444-8",
    "Ansel, J., Yang, E., He, H., Gimelshein, N., Jain, A., Voznesensky, M., Bao, B., Bell, P., Berard, D., Burovski, E., Chauhan, G., Chourdia, A., dkk. (2024). PyTorch 2: Faster machine learning through dynamic Python bytecode transformation and graph compilation. Dalam _/Proceedings of the 29th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 2_/ (hlm. 929–947). ACM. https://doi.org/10.1145/3620665.3640366",
    "Azhar, K. M., Santoso, I., & Soetrisno, Y. A. A. (2021). Implementasi deep learning menggunakan metode convolutional neural network dan algoritma YOLO dalam sistem pendeteksi uang kertas rupiah bagi penyandang low vision. _/Transient: Jurnal Ilmiah Teknik Elektro, 10_/(3), 502–509. https://doi.org/10.14710/transient.v10i3.502-509",
    "Carion, N., Gustafson, L., Hu, Y.-T., Debnath, S., Hu, R., Suris, D., Ryali, C., Alwala, K. V., dkk. (2025). _/SAM 3: Segment anything with concepts_/ (arXiv:2511.16719). arXiv. https://doi.org/10.48550/arXiv.2511.16719",
    "Chai, J., Zeng, H., Li, A., & Ngai, E. W. T. (2021). Deep learning in computer vision: A critical review of emerging techniques and application scenarios. _/Machine Learning with Applications, 6_/, 100134. https://doi.org/10.1016/j.mlwa.2021.100134",
    "Charleen, C., & Kusuma, G. P. (2024). Evaluation of deep learning models for detection of Indonesian Rupiah. _/International Journal of Computing and Digital Systems, 16_/(1), 315–327. https://doi.org/10.12785/ijcds/160125",
    "Collins, C., Dennehy, D., Conboy, K., & Mikalef, P. (2021). Artificial intelligence in information systems research: A systematic literature review and research agenda. _/International Journal of Information Management, 60_/, 102383. https://doi.org/10.1016/j.ijinfomgt.2021.102383",
    "Dharmasaputra, K. D., & Hartato, B. P. (2025). Evaluation of YOLOv8 and centroid tracking in vehicle detection, classification, and counting system. _/Journal of Applied Informatics and Computing, 9_/(5), 2310–2319. https://doi.org/10.30871/jaic.v9i5.10873",
    "Ghanem, A. M., Youness, H. A., Wahba, M., & Abdelaal, H. M. (2025). Recognizing Egyptian currency for people with visual impairment using deep learning models. _/Scientific Reports, 15_/, 34288. https://doi.org/10.1038/s41598-025-20646-x",
    "Ghiasi, G., Cui, Y., Srinivas, A., Qian, R., Lin, T.-Y., Cubuk, E. D., Le, Q. V., & Zoph, B. (2021). Simple copy-paste is a strong data augmentation method for instance segmentation. Dalam _/2021 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)_/ (hlm. 2917–2927). IEEE. https://doi.org/10.1109/CVPR46437.2021.00294",
    "Hadisukmana, N., Wahyu, R. B., & Qiu, S. (2026). A transfer learning approach for real-time detection and classification of Indonesian coins. _/Indonesian Journal of Electrical Engineering and Computer Science, 42_/(3), 856–864. https://doi.org/10.11591/ijeecs.v42.i3.pp856-864",
    "Hanif, M. Z., Saputra, W. A., Choo, Y. H., & Yunus, A. P. (2024). Rupiah banknotes detection comparison of the Faster R-CNN algorithm and YOLOv5. _/Jurnal Infotel, 16_/(3), 502–517. https://doi.org/10.20895/infotel.v16i3.1189",
    "Hussain, M. (2023). YOLO-v1 to YOLO-v8, the rise of YOLO and its complementary nature toward digital manufacturing and industrial defect detection. _/Machines, 11_/(7), 677. https://doi.org/10.3390/machines11070677",
    "Joshi, K. D., Shah, D., Shah, V., Gandhi, N., Shah, S. J., & Shah, S. B. (2022). Machine vision using cellphone camera: A comparison of deep networks for classifying three challenging denominations of Indian coins. Dalam _/2022 28th International Conference on Mechatronics and Machine Vision in Practice (M2VIP)_/ (hlm. 1–6). IEEE. https://doi.org/10.1109/M2VIP55626.2022.10041089",
    "Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. _/Patterns, 4_/(9), 100804. https://doi.org/10.1016/j.patter.2023.100804",
    "Lei, M., Li, S., Wu, Y., Hu, H., Zhou, Y., Zheng, X., Ding, G., Du, S., Wu, Z., & Gao, Y. (2025). _/YOLOv13: Real-time object detection with hypergraph-enhanced adaptive visual perception_/ (arXiv:2506.17733). arXiv. https://doi.org/10.48550/arXiv.2506.17733",
    "Mumuni, A., & Mumuni, F. (2022). Data augmentation: A comprehensive survey of modern approaches. _/Array, 16_/, 100258. https://doi.org/10.1016/j.array.2022.100258",
    "Padilla, R., Passos, W. L., Dias, T. L. B., Netto, S. L., & da Silva, E. A. B. (2021). A comparative analysis of object detection metrics with a companion open-source toolkit. _/Electronics, 10_/(3), 279. https://doi.org/10.3390/electronics10030279",
    "Rewina, A. E., Sulistyowati, S., Kurniawan, M., N, M. D., & Yunanda, S. F. (2024). Penerapan metode CNN (convolutional neural network) dalam mengklasifikasi uang kertas dan uang logam. _/TIN: Terapan Informatika Nusantara, 4_/(12), 778–785. https://doi.org/10.47065/tin.v4i12.5128",
    "Sarker, I. H. (2021a). Machine learning: Algorithms, real-world applications and research directions. _/SN Computer Science, 2_/(3), 160. https://doi.org/10.1007/s42979-021-00592-x",
    "Sarker, I. H. (2021b). Deep learning: A comprehensive overview on techniques, taxonomy, applications and research directions. _/SN Computer Science, 2_/(6), 420. https://doi.org/10.1007/s42979-021-00815-1",
    "Terven, J., Córdova-Esparza, D.-M., & Romero-González, J.-A. (2023). A comprehensive review of YOLO architectures in computer vision: From YOLOv1 to YOLOv8 and YOLO-NAS. _/Machine Learning and Knowledge Extraction, 5_/(4), 1680–1716. https://doi.org/10.3390/make5040083",
    "Tian, Y., Ye, Q., & Doermann, D. (2025). _/YOLOv12: Attention-centric real-time object detectors_/ (arXiv:2502.12524). arXiv. https://doi.org/10.48550/arXiv.2502.12524",
    "Utomo, D. (2022). Penghitung jumlah tumpukan dan penentu tipe koin berdasarkan intensitas cahaya baris. _/Techné: Jurnal Ilmiah Elektroteknika, 21_/(2), 189–198. https://doi.org/10.31358/techne.v21i2.318",
    "Xu, Y., Liu, X., Cao, X., Huang, C., Liu, E., Qian, S., Liu, X., Wu, Y., Dong, F., Qiu, C. W., Qiu, J., Hua, K., Su, W., Wu, J., Xu, H., Han, Y., Fu, C., Yin, Z., Liu, M., . . . Zhang, J. (2021). Artificial intelligence: A powerful paradigm for scientific research. _/The Innovation, 2_/(4), Article 100179. https://doi.org/10.1016/j.xinn.2021.100179",
    "Zou, Z., Chen, K., Shi, Z., Guo, Y., & Ye, J. (2023). Object detection in 20 years: A survey. _/Proceedings of the IEEE, 111_/(3), 257–276. https://doi.org/10.1109/JPROC.2023.3238524",
]

SUMBER_PL = [
    "iMoonLab. (t.t.). _/YOLOv13_/ [Kode sumber, lisensi AGPL-3.0]. GitHub. Diakses 12 Desember 2026, dari https://github.com/iMoonLab/yolov13",
    "OpenCV. (t.t.). _/OpenCV: Open source computer vision library_/ [Perangkat lunak]. Diakses 12 Desember 2026, dari https://opencv.org",
    "Roboflow. (t.t.). _/Roboflow_/ [Layanan web anotasi dan pengelolaan dataset]. Diakses 12 Desember 2026, dari https://roboflow.com",
    "Ultralytics. (t.t.). _/Ultralytics YOLO_/ [Kode sumber, lisensi AGPL-3.0]. GitHub. Diakses 12 Desember 2026, dari https://github.com/ultralytics/ultralytics",
]


def potongan_kode(nama_fungsi):
    """Mengambil kode satu fungsi dari app_koin.py agar lampiran selalu sama dengan kode sebenarnya."""
    baris = (DIR.parent / "app" / "app_koin.py").read_text(encoding="utf-8").splitlines()
    mulai = next(i for i, b in enumerate(baris) if b.lstrip().startswith(f"def {nama_fungsi}("))
    indent = len(baris[mulai]) - len(baris[mulai].lstrip())
    akhir = mulai + 1
    while akhir < len(baris) and (not baris[akhir].strip() or len(baris[akhir]) - len(baris[akhir].lstrip()) > indent):
        akhir += 1
    while not baris[akhir - 1].strip():
        akhir -= 1
    return [b[indent:] for b in baris[mulai:akhir]]


def kode(doc, baris):
    for b in baris:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.alignment = L
        r = p.add_run(b if b else " ")
        r.font.name, r.font.size = "Courier New", Pt(7.5)
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Courier New")


def judul_akhir(doc, teks):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    h = doc.add_heading(level=1)
    set_font(h.add_run(teks), 14, True)


def disitasi(ref, teks):
    """True bila penulis pertama + tahun sumber ini muncul sebagai sitasi di teks laporan."""
    nama = ref.split(",")[0].strip()
    th = re.search(r"\((\d{4}[a-z]?)\)", ref).group(1)
    return re.search(re.escape(nama) + r"[^()]{0,40}?\(?" + th, teks) is not None


def akhir(doc):
    teks = " ".join(p.text for p in doc.paragraphs)
    for t in doc.tables:
        for row in t.rows:
            teks += " " + " ".join(c.text for c in row.cells)
    judul_akhir(doc, "DAFTAR PUSTAKA")
    return_kosong = True  # dikosongkan dulu; nanti dibuat otomatis oleh Mendeley (Insert Bibliography)
    for ref in ([] if return_kosong else PUSTAKA):
        if not disitasi(ref, teks):
            continue
        p = isi(doc, ref)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.0
        p.alignment = L
    for ref in ([] if return_kosong else SUMBER_PL):
        p = isi(doc, ref)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.0
        p.alignment = L

    judul_akhir(doc, "LAMPIRAN DATASET")
    isi(doc, "Dataset disimpan di Google Drive pada folder TA_KOIN_Dataset dan di proyek Roboflow ta-koin-yolov13 "
             "versi 1. Struktur folder hasil ekspor (format YOLO) adalah sebagai berikut.")
    kode(doc, ["TA_KOIN_Dataset/",
               "  train/images/  train/labels/     207 citra (26 video)",
               "  valid/images/  valid/labels/      56 citra (7 video)",
               "  test/images/   test/labels/       39 citra (5 video)",
               "  data.yaml   names: [rp100, rp1000, rp200, rp500, sisi_garuda]",
               "  04_model/E1, E2, E3, E4/   bobot, grafik, dan metrik setiap eksperimen"])
    isi(doc, "Penamaan berkas citra mengikuti pola ID koin, sisi, dan nomor urut, misalnya R500-08_A_01.jpg untuk "
             "koin R500-08 sisi nominal citra pertama. Daftar koin dan split ditunjukkan pada Tabel 3.2, dan jumlah "
             "label per kelas pada Tabel 3.4. Contoh isi berkas label (satu baris = satu koin; kelas, x tengah, "
             "y tengah, lebar, tinggi) adalah sebagai berikut.")
    kode(doc, ["<nomor kelas> <x tengah> <y tengah> <lebar> <tinggi>"])
    isi(doc, "[[Tempelkan isi salah satu berkas label asli dari folder train/labels sebagai contoh]]")

    judul_akhir(doc, "LAMPIRAN SOURCE CODE")
    isi(doc, "Kode lengkap tersedia di repositori GitHub peneliti (folder TA_KOIN): notebooks/"
             "Latih_YOLOv13_Koin_Colab.ipynb untuk pelatihan dan app/app_koin.py untuk aplikasi. Lampiran ini "
             "memuat bagian inti aplikasi: fungsi deteksi dan penentuan status setiap koin, serta fungsi "
             "penjumlahan.")
    par(doc, "1. Fungsi proses (deteksi dan status setiap koin)", tebal=True, indent=False)
    kode(doc, potongan_kode("proses"))
    par(doc, "2. Fungsi ringkas (penjumlahan total)", tebal=True, indent=False)
    kode(doc, potongan_kode("ringkas"))

    judul_akhir(doc, "DOKUMENTASI PENGUJIAN")
    isi(doc, "Dokumentasi pengujian awal dengan model E3 (foto ponsel peneliti) ditunjukkan di bawah ini. Foto-foto "
             "ini hanya digunakan untuk pengujian dan tidak digunakan untuk pelatihan.")
    gambar_jajar(doc, ["uji_26.jpg", "uji_27.jpg", "uji_28.jpg"], 7.5, ["(a) Foto 5", "(b) Foto 6", "(c) Foto 7"])
    caption(doc, "Gambar", "L.1", "Hasil aplikasi pada foto 5 sampai 7 (model E3)")
    isi(doc, "[[Tambahkan: rekap.csv pengujian folder, tangkapan layar pengujian video dan kamera real-time, "
             "serta foto suasana pengujian]]")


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
        if judul == "DAFTAR ISI":
            continue  # dikosongkan dulu
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        field(p, instr)

    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    atur_halaman(sec)
    nomor_halaman(sec)
    bab1(doc)
    bab2(doc)
    bab3(doc)
    bab4(doc)
    bab5(doc)
    akhir(doc)
    # Word memperbarui daftar isi, gambar, dan tabel saat berkas dibuka
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    doc.settings.element.append(upd)
    doc.save(OUT)
    print("Tersimpan:", OUT)


if __name__ == "__main__":
    main()
