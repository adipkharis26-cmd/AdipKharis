"""
buat_template_laporan.py — Membuat template laporan TA (Word) sesuai bagian D dokumen tugas.

    pip install python-docx
    python laporan/buat_template_laporan.py

Hasil: laporan/Template_Laporan_TA.docx
Setelah dibuka di Word: klik kanan Daftar Isi/Gambar/Tabel -> "Update Field" agar terisi otomatis.
Gunakan style "Heading 1" untuk BAB, "Heading 2" untuk subbab, dan menu References -> Insert Caption
untuk keterangan gambar/tabel supaya masuk Daftar Gambar/Tabel.
"""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FONT = "Times New Roman"
OUT = Path(__file__).resolve().parent / "Template_Laporan_TA.docx"

STRUKTUR = {
    "BAB I\nPENDAHULUAN": ["1.1 Latar Belakang", "1.2 Rumusan Masalah", "1.3 Batasan Masalah",
                           "1.4 Tujuan Penelitian", "1.5 Manfaat Penelitian", "1.6 Sistematika Penulisan"],
    "BAB II\nTINJAUAN PUSTAKA": ["2.1 Penelitian Terdahulu", "2.2 Artificial Intelligence",
                                 "2.3 Machine Learning dan Deep Learning", "2.4 Computer Vision",
                                 "2.5 Algoritma YOLO", "2.6 Dataset dan Anotasi",
                                 "2.7 Tools dan Framework yang Digunakan", "2.8 Metode Evaluasi Model"],
    "BAB III\nMETODOLOGI PENELITIAN": ["3.1 Tahapan Penelitian", "3.2 Analisis Kebutuhan Sistem",
                                       "3.3 Pengumpulan Dataset", "3.4 Pembagian Dataset", "3.5 Preprocessing Data",
                                       "3.6 Anotasi Dataset", "3.7 Implementasi Algoritma YOLO",
                                       "3.8 Proses Training Model", "3.9 Pengembangan Aplikasi",
                                       "3.10 Skenario Pengujian", "3.11 Metode Evaluasi"],
    "BAB IV\nHASIL DAN PEMBAHASAN": ["4.1 Implementasi Sistem", "4.2 Hasil Training Model",
                                     "4.3 Hasil Pengujian Dataset", "4.4 Hasil Deteksi Objek",
                                     "4.5 Pengujian Menggunakan Gambar", "4.6 Pengujian Menggunakan Video",
                                     "4.7 Pengujian Real-Time", "4.8 Analisis Precision, Recall, dan mAP",
                                     "4.9 Analisis Kecepatan Deteksi", "4.10 Pembahasan Hasil Penelitian"],
    "BAB V\nPENUTUP": ["5.1 Kesimpulan", "5.2 Saran Pengembangan"],
}

PETUNJUK = {
    "2.5": "Jelaskan pengertian, arsitektur (backbone–neck–head), cara kerja, versi YOLO26 (rilis Januari 2026; "
           "penomoran berbasis tahun), fitur NMS-free/ProgLoss/STAL/MuSGD, serta kelebihan & kekurangan.",
    "2.8": "Tuliskan rumus IoU, Precision, Recall, F1-Score, AP, mAP@0,5, mAP@0,5:0,95, dan FPS.",
    "3.4": "Training 70% – Validation 20% – Testing 10%, dibagi per objek fisik (lihat hasil/statistik_split.csv).",
    "4.8": "Sertakan tabel per kelas, confusion matrix, dan analisis kelas yang paling sering tertukar.",
}


def set_font(run, size=12, bold=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)


def atur_style(doc):
    st = doc.styles["Normal"]
    st.font.name, st.font.size = FONT, Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.25)
    for nama, ukuran, rata in (("Heading 1", 14, WD_ALIGN_PARAGRAPH.CENTER), ("Heading 2", 12, WD_ALIGN_PARAGRAPH.LEFT),
                               ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT)):
        h = doc.styles[nama]
        h.font.name, h.font.size, h.font.bold = FONT, Pt(ukuran), True
        h.font.color.rgb = None
        h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        h.element.rPr.rFonts.set(qn("w:ascii"), FONT)
        h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        h.paragraph_format.alignment = rata
        h.paragraph_format.line_spacing = 1.5
        h.paragraph_format.first_line_indent = Cm(0)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(12)
    cap = doc.styles["Caption"]
    cap.font.name, cap.font.size, cap.font.italic, cap.font.bold = FONT, Pt(12), False, False
    cap.font.color.rgb = None


def atur_halaman(section):
    section.page_width, section.page_height = Cm(21), Cm(29.7)  # A4
    section.left_margin, section.top_margin = Cm(4), Cm(4)
    section.right_margin, section.bottom_margin = Cm(3), Cm(3)


def field(paragraph, instr):
    run = paragraph.add_run()
    for tag, attr in (("w:fldChar", "begin"), ("w:instrText", instr), ("w:fldChar", "separate")):
        el = OxmlElement(tag)
        if tag == "w:fldChar":
            el.set(qn("w:fldCharType"), attr)
        else:
            el.set(qn("xml:space"), "preserve")
            el.text = attr
        run._r.append(el)
    teks = paragraph.add_run("[Klik kanan → Update Field]")
    set_font(teks)
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    paragraph.add_run()._r.append(end)


def nomor_halaman(section, format_romawi=False):
    sectPr = section._sectPr
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), "lowerRoman" if format_romawi else "decimal")
    pg.set(qn("w:start"), "1")
    sectPr.append(pg)
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    field(p, "PAGE")


def paragraf(doc, teks, rata=None, tebal=False, ukuran=12, indent=True):
    p = doc.add_paragraph()
    if rata is not None:
        p.alignment = rata
    if not indent:
        p.paragraph_format.first_line_indent = Cm(0)
    set_font(p.add_run(teks), ukuran, tebal)
    return p


def judul_bab(doc, teks):
    h = doc.add_heading(level=1)
    baris = teks.split("\n")
    for i, b in enumerate(baris):
        r = h.add_run(b)
        set_font(r, 14, True)
        if i < len(baris) - 1:
            r.add_break()
    return h


def halaman_baru(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def main():
    doc = Document()
    atur_style(doc)
    atur_halaman(doc.sections[0])

    # ---------------- sampul
    C = WD_ALIGN_PARAGRAPH.CENTER
    paragraf(doc, "TUGAS AKHIR", C, True, 14, False)
    paragraf(doc, "", C, indent=False)
    paragraf(doc, "SISTEM DETEKSI DAN INVENTARISASI OTOMATIS KOMPONEN PERANGKAT KERAS KOMPUTER "
                  "MENGGUNAKAN ALGORITMA YOLO26 BERBASIS APLIKASI WEB STREAMLIT", C, True, 14, False)
    for _ in range(4):
        paragraf(doc, "", C, indent=False)
    paragraf(doc, "[LOGO KAMPUS]", C, indent=False)
    for _ in range(4):
        paragraf(doc, "", C, indent=False)
    paragraf(doc, "Disusun oleh:", C, indent=False)
    paragraf(doc, "[NAMA MAHASISWA]", C, True, indent=False)
    paragraf(doc, "NIM: [NIM]", C, indent=False)
    for _ in range(3):
        paragraf(doc, "", C, indent=False)
    for t in ("PROGRAM STUDI TEKNIK INFORMATIKA", "FAKULTAS [NAMA FAKULTAS]", "[NAMA UNIVERSITAS]", "[KOTA]",
              "[TAHUN]"):
        paragraf(doc, t, C, True, 14, False)

    # ---------------- bagian awal (nomor romawi)
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    atur_halaman(sec)
    nomor_halaman(sec, format_romawi=True)
    for judul, instr in (("DAFTAR ISI", 'TOC \\o "1-2" \\h \\z \\u'),
                         ("DAFTAR GAMBAR", 'TOC \\h \\z \\c "Gambar"'),
                         ("DAFTAR TABEL", 'TOC \\h \\z \\c "Tabel"')):
        paragraf(doc, judul, C, True, 14, False)
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        field(p, instr)
        halaman_baru(doc)

    # ---------------- isi (nomor arab mulai 1)
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    atur_halaman(sec)
    nomor_halaman(sec)
    for i, (bab, subbab) in enumerate(STRUKTUR.items()):
        if i:
            halaman_baru(doc)
        judul_bab(doc, bab)
        for sb in subbab:
            h = doc.add_heading(level=2)
            set_font(h.add_run(sb), 12, True)
            kode = sb.split()[0]
            teks = PETUNJUK.get(kode, "[Tulis isi subbab ini. Lihat panduan di docs/04_kerangka_isi_laporan.md]")
            paragraf(doc, teks)

    # contoh caption (agar Daftar Gambar/Tabel langsung berfungsi)
    halaman_baru(doc)
    paragraf(doc, "Contoh format keterangan (hapus bagian ini):", tebal=True, indent=False)
    for label, teks in (("Tabel", " Hasil pengujian per kelas pada data test"),
                        ("Gambar", " Confusion matrix model terbaik")):
        p = doc.add_paragraph(style="Caption")
        p.alignment = C
        p.paragraph_format.first_line_indent = Cm(0)
        set_font(p.add_run(f"{label} "))
        field(p, f"SEQ {label} \\* ARABIC")
        set_font(p.add_run(teks))

    halaman_baru(doc)
    paragraf(doc, "DAFTAR PUSTAKA", C, True, 14, False)
    paragraf(doc, "[Minimal 15 sumber ilmiah, diutamakan 5 tahun terakhir. Gunakan Mendeley/Zotero.]")
    halaman_baru(doc)
    paragraf(doc, "LAMPIRAN", C, True, 14, False)
    for t in ("Lampiran A. Dataset (catatan objek & tautan dataset)", "Lampiran B. Source Code",
              "Lampiran C. Dokumentasi Pengujian"):
        paragraf(doc, t, indent=False)

    doc.save(OUT)
    print("Tersimpan:", OUT)


if __name__ == "__main__":
    main()
