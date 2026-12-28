"""Bangun laporan .docx dari draf Markdown di folder laporan/.

Pemakaian (dari folder sim-usahatani):
    pip install python-docx
    python tools/build_docx.py

Hasil: output/Laporan_SIM_Usaha_Tani.docx
Format: A4, margin atas 4, bawah 4, kiri 3, kanan 3 cm, Times New Roman 12, spasi 1,5, rata kiri-kanan,
nomor halaman romawi (bagian awal) lalu angka (mulai BAB I), daftar pustaka APA 7.

Judul bab dan subbab memakai Heading 1/2/3 Word dengan penomoran otomatis (BAB I, 1.1, 1.1.1).
Isi Daftar Isi dan Daftar Pustaka sementara dikosongkan.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAPORAN = os.path.join(ROOT, "laporan")
OUT = os.path.join(ROOT, "output", "Laporan_SIM_Usaha_Tani.docx")

JUDUL = ("PERANCANGAN SISTEM INFORMASI MANAJEMEN KEUANGAN USAHA TANI "
         "PADI, JAGUNG, DAN PISANG BERBASIS WEB RESPONSIF")
SUBJUDUL = "(Studi Kasus: Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang)"
BAB_FILES = ["04-bab-1-pendahuluan.md", "06-bab-2-landasan-teori.md", "07-bab-3-metodologi.md", "08-bab-4-perancangan.md", "12-bab-5-penutup.md"]  # bab berikutnya ditambahkan di sini

FONT = "Times New Roman"


# ---------- utilitas format ----------
def set_base_styles(doc):
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)


NUM_ID = "90"  # penomoran bertingkat milik judul bab/subbab


def setup_headings(doc):
    """Heading 1/2/3 bawaan Word: Times New Roman hitam tebal, bernomor otomatis
    BAB I / 1.1 / 1.1.1 (navigasi dan daftar isi otomatis Word ikut terbaca)."""
    for name, size, align, before, after in [("Heading 1", 14, WD_ALIGN_PARAGRAPH.CENTER, 0, 24),
                                             ("Heading 2", 12, WD_ALIGN_PARAGRAPH.LEFT, 12, 0),
                                             ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT, 6, 0)]:
        st = doc.styles[name]
        st.font.name = FONT
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.italic = False
        st.font.color.rgb = RGBColor(0, 0, 0)
        rf = st.element.rPr.rFonts
        for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            rf.attrib.pop(qn("w:" + a), None)
        for a in ("ascii", "hAnsi", "eastAsia", "cs"):
            rf.set(qn("w:" + a), FONT)
        pf = st.paragraph_format
        pf.alignment = align
        pf.space_before, pf.space_after = Pt(before), Pt(after)
        pf.line_spacing = 1.5
        pf.keep_with_next = True
        pf.left_indent = pf.first_line_indent = Cm(0)
    lv = []
    for i, (fmt, txt, suff, jc, style, size) in enumerate([
            ("upperRoman", "BAB %1", "nothing", "center", "Heading1", 14),
            ("decimal", "%1.%2", "space", "left", "Heading2", 12),
            ("decimal", "%1.%2.%3", "space", "left", "Heading3", 12)]):
        lv.append(f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/>'
                  f'<w:pStyle w:val="{style}"/>' + ('<w:isLgl/>' if i else '') +
                  f'<w:suff w:val="{suff}"/><w:lvlText w:val="{txt}"/><w:lvlJc w:val="{jc}"/>'
                  '<w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr>'
                  f'<w:rPr><w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}"/><w:b/><w:sz w:val="{size*2}"/></w:rPr></w:lvl>')
    numbering = doc.part.numbering_part.element
    numbering.insert(0, parse_xml(f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{NUM_ID}">'
                                  '<w:multiLevelType w:val="multilevel"/>' + "".join(lv) + '</w:abstractNum>'))
    numbering.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="{NUM_ID}"><w:abstractNumId w:val="{NUM_ID}"/></w:num>'))
    for i, name in enumerate(("Heading 1", "Heading 2", "Heading 3")):
        pPr = doc.styles[name].element.get_or_add_pPr()
        pPr.insert(0, parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="{i}"/><w:numId w:val="{NUM_ID}"/></w:numPr>'))
    setup_lists(doc)
    st = doc.styles["Caption"]
    st.font.name = FONT
    st.font.size = Pt(12)
    st.font.bold = True
    st.font.italic = False
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.paragraph_format.line_spacing = 1.5


LIST_ABS = "91"  # daftar bernomor 1. 2. 3. (penomoran otomatis Word)


def setup_lists(doc):
    numbering = doc.part.numbering_part.element
    numbering.insert(0, parse_xml(
        f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{LIST_ABS}"><w:multiLevelType w:val="singleLevel"/>'
        '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/>'
        '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="425" w:hanging="425"/></w:pPr></w:lvl></w:abstractNum>'))


def new_list(doc, start):
    """Setiap daftar baru mendapat nomor urutnya sendiri, mulai dari `start`."""
    numbering = doc.part.numbering_part.element
    nid = 1 + max([int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))] + [100])
    numbering.append(parse_xml(
        f'<w:num {nsdecls("w")} w:numId="{nid}"><w:abstractNumId w:val="{LIST_ABS}"/>'
        f'<w:lvlOverride w:ilvl="0"><w:startOverride w:val="{start}"/></w:lvlOverride></w:num>'))
    return nid


def caption(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, **kw):
    """Judul gambar/tabel memakai style Caption + field SEQ, sehingga Daftar Gambar dan
    Daftar Tabel bisa dibuat otomatis lewat References > Insert Table of Figures."""
    p = para(doc, "", align, **kw)
    p.style = doc.styles["Caption"]
    p.alignment = align
    m = re.match(r"^(Gambar|Tabel) ((?:L?\d+)\.)(\d+) (.*)$", text.strip())
    assert m, text
    label, prefix, num, judul = m.groups()
    p.add_run(f"{label} {prefix}")
    f = OxmlElement("w:fldSimple")
    f.set(qn("w:instr"), f" SEQ {label} \\* ARABIC " + ("\\r 1 " if num == "1" else ""))
    r = p.add_run(num)
    f.append(r._r)
    p._p.append(f)
    add_runs(p, " " + miring(judul))
    return p


ASING = re.compile(r"(?<![*\w])(Unified Modeling Language|Activity on Node|Use Case Diagram|Activity Diagram|"
                   r"Use Case|Prototyping)(?![*\w])")


def miring(text):
    """Istilah Inggris pada judul subbab, gambar, dan lampiran dicetak miring."""
    return ASING.sub(r"*\1*", text)


def heading(doc, text, level, numbered=True):
    """Judul memakai style Heading; judul tanpa nomor (DAFTAR ISI, LAMPIRAN, dll.) mematikan nomornya."""
    p = doc.add_paragraph(style=f"Heading {level}")
    if not numbered:
        p._p.get_or_add_pPr().insert(0, parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr>'))
    elif level == 1:
        p.add_run().add_break()  # "BAB I" di baris pertama, judul bab di baris kedua
    add_runs(p, miring(text))
    return p


def add_runs(p, text):
    """Tulis teks dengan dukungan **tebal**, *miring*, dan sorot [isi nanti]/[konfirmasi ...]."""
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|\[(?:isi nanti[^\]]*|konfirmasi[^\]]*)\])", text)
    for t in tokens:
        if not t:
            continue
        if t.startswith("**") and t.endswith("**"):
            inner = t[2:-2]
            if re.fullmatch(r"\[(?:isi nanti[^\]]*|konfirmasi[^\]]*)\]", inner):
                r = p.add_run(inner)
                r.font.highlight_color = WD_COLOR_INDEX.YELLOW
            else:
                r = p.add_run(inner)
                r.bold = True
        elif t.startswith("*") and t.endswith("*"):
            r = p.add_run(t[1:-1])
            r.italic = True
        elif t.startswith("["):
            r = p.add_run(t)
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        else:
            p.add_run(t)


def para(doc, text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=None, bold=False, size=None,
         left_indent=None, hanging=None, space_after=0, keep_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    if first_indent is not None:
        pf.first_line_indent = first_indent
    if left_indent is not None:
        pf.left_indent = left_indent
    if hanging is not None:
        pf.first_line_indent = -hanging
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_next
    if text:
        if bold or size:
            r = p.add_run(text)
            r.bold = bold
            if size:
                r.font.size = Pt(size)
        else:
            add_runs(p, text)
    return p


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def add_page_number_footer(section, fmt, start=None):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectPr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in list(fp.runs):
        r._r.getparent().remove(r._r)
    run = fp.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = txt
        run._r.append(el)
    run.font.name = FONT
    run.font.size = Pt(12)


def margins(section):
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin, section.top_margin = Cm(3), Cm(4)
    section.right_margin, section.bottom_margin = Cm(3), Cm(4)


# ---------- konten ----------
def cover(doc):
    para(doc, JUDUL, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14)
    para(doc, SUBJUDUL, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, space_after=24)
    para(doc, "LAPORAN", WD_ALIGN_PARAGRAPH.CENTER, bold=True)
    para(doc, "Disusun untuk Memenuhi Tugas Ujian Akhir Semester", WD_ALIGN_PARAGRAPH.CENTER)
    para(doc, "Mata Kuliah Sistem Informasi Manajemen", WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
    p = para(doc, "", WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
    logo = os.path.join(ROOT, "assets", "logo-uniss.png")
    if os.path.exists(logo):
        p.add_run().add_picture(logo, width=Cm(4.5))
    para(doc, "Disusun Oleh:", WD_ALIGN_PARAGRAPH.CENTER)
    para(doc, "Adip Kharis Sofan", WD_ALIGN_PARAGRAPH.CENTER, bold=True)
    para(doc, "NIM 20124501", WD_ALIGN_PARAGRAPH.CENTER, space_after=36)
    for line in ("PROGRAM STUDI TEKNIK INFORMATIKA", "FAKULTAS KOMPUTER DESAIN",
                 "UNIVERSITAS SELAMAT SRI", "KENDAL", "2026"):
        para(doc, line, WD_ALIGN_PARAGRAPH.CENTER, bold=True)


def heading_center(doc, text):
    return heading(doc, text, 1, numbered=False)


def toc(doc, entries, pages):
    heading_center(doc, "DAFTAR ISI")
    for level, text in entries:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Cm(0.75 * level)
        pf.tab_stops.add_tab_stop(Cm(14), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        r = p.add_run(text)
        r.bold = level == 0
        p.add_run("\t" + pages.get(text, ""))


def parse_bab(path):
    """Ubah markdown bab menjadi daftar blok: (jenis, level, teks)."""
    blocks = []
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    buf = []

    def flush():
        if buf:
            blocks.append(("p", 0, " ".join(buf)))
            buf.clear()

    for ln in lines:
        s = ln.strip()
        if not s:
            flush()
            continue
        if s.startswith(">"):
            flush()
            continue
        m = re.match(r"^::(rumus|ket|tabel|gambar)\s+(.*)$", s)
        if m:
            flush()
            blocks.append((m.group(1), 0, m.group(2)))
            continue
        if s.startswith("|"):
            flush()
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            if blocks and blocks[-1][0] == "table":
                blocks[-1][2].append(cells)
            else:
                blocks.append(("table", 0, [cells]))
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            flush()
            blocks.append(("h", len(m.group(1)), m.group(2)))
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", s)
        if m:
            flush()
            blocks.append(("li", int(m.group(1)), m.group(2)))
            continue
        buf.append(s)
    flush()
    return blocks


def render_bab(doc, blocks, toc_entries, numbered=True):
    num_id = None
    for kind, lvl, text in blocks:
        if kind == "h" and not numbered:
            p = para(doc, "", WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)
            p.paragraph_format.space_before = Pt(6)
            p.add_run(text).bold = True
        elif kind == "h" and lvl == 1:
            m = re.match(r"^BAB\s+[IVX]+\s+(.*)$", text)
            heading(doc, m.group(1) if m else text, 1)
            toc_entries.append((0, text))
        elif kind == "h":
            # nomor 1.1 / 1.1.1 / a. dari draf dibuang; Word yang menomori otomatis
            judul = re.sub(r"^(\d+(\.\d+)*|[a-z])\.?\s+", "", text)
            heading(doc, judul, lvl)
            toc_entries.append((lvl - 1, text))
        elif kind == "rumus":
            expr, _, num = text.partition("|")
            p = para(doc, "", WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(7), WD_TAB_ALIGNMENT.CENTER)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(14), WD_TAB_ALIGNMENT.RIGHT)
            r = p.add_run("\t" + expr.strip())
            r.italic = True
            p.add_run("\t" + num.strip())
        elif kind == "ket":
            p = para(doc, "", WD_ALIGN_PARAGRAPH.JUSTIFY)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            add_runs(p, text)
            for r in p.runs:
                r.font.size = Pt(11)
        elif kind == "gambar":
            path, _, cap = text.partition("|")
            # paragraf pengantar sebelum gambar ikut pindah halaman bersama gambarnya
            if doc.paragraphs and doc.paragraphs[-1].style.name != "Caption":
                doc.paragraphs[-1].paragraph_format.keep_with_next = True
            p = para(doc, "", WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
            p.paragraph_format.space_before = Pt(6)
            # Bisa beberapa kandidat dipisah koma: dipakai file pertama yang ada.
            found = next((c.strip() for c in path.split(",") if os.path.exists(os.path.join(ROOT, c.strip()))), None)
            if found:
                from PIL import Image as _Img
                with _Img.open(os.path.join(ROOT, found)) as _im:
                    _w, _h = _im.size
                if _h > _w:  # gambar tegak (layar HP): batasi tinggi
                    p.add_run().add_picture(os.path.join(ROOT, found), height=Cm(9 if cap.strip().startswith('Gambar L2') else 11))
                else:
                    p.add_run().add_picture(os.path.join(ROOT, found), width=Cm(14))
            else:
                # Kotak tempat gambar: dibuat sendiri di draw.io lalu diekspor ke assets/
                png = path.split(",")[0].strip()
                base = os.path.basename(png)
                foto = base.startswith("foto-")
                if foto:
                    src_line = "Tempel foto dokumentasi di sini"
                elif "-ui-" in base:
                    src_line = "Buat di Figma: frame " + base.split("-ui-")[1].replace(".png", "") + " (lihat laporan/10-rancangan-antarmuka.md)"
                else:
                    src_line = "Buat/edit di draw.io: diagram/" + base.replace(".png", ".drawio")
                p._p.getparent().remove(p._p)
                t = doc.add_table(rows=1, cols=1)
                t.style = "Table Grid"
                t.alignment = 1  # tengah
                tr = t.rows[0]._tr
                trPr = tr.get_or_add_trPr()
                h = OxmlElement("w:trHeight")
                h.set(qn("w:val"), str(int(Cm(7).twips)))
                h.set(qn("w:hRule"), "exact")
                trPr.append(h)
                cell = t.cell(0, 0)
                cell.width = Cm(12)
                tcPr = cell._tc.get_or_add_tcPr()
                va = OxmlElement("w:vAlign")
                va.set(qn("w:val"), "center")
                tcPr.append(va)
                cp = cell.paragraphs[0]
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cp.paragraph_format.line_spacing = 1.2
                cp.paragraph_format.keep_with_next = True  # kotak tidak terpisah dari judulnya
                for i, (txt, bold) in enumerate([("TEMPAT GAMBAR", True), (cap.strip(), False),
                                                 (src_line, False),
                                                 (f"Simpan sebagai: {png}" if foto else f"Ekspor PNG ke: {png}", False)]):
                    if i:
                        cp.add_run().add_break()
                    r = cp.add_run(txt)
                    r.bold = bold
                    r.font.size = Pt(10 if i > 1 else 11)
                    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
            caption(doc, cap, space_after=6)
        elif kind == "tabel":
            p = caption(doc, text, keep_next=True)
            p.paragraph_format.space_before = Pt(6)
        elif kind == "table":
            rows = text
            t = doc.add_table(rows=len(rows), cols=len(rows[0]))
            t.style = "Table Grid"
            for i, row in enumerate(rows):
                for j, val in enumerate(row):
                    cell = t.cell(i, j)
                    cp = cell.paragraphs[0]
                    cp.paragraph_format.line_spacing = 1.0
                    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
                    add_runs(cp, val)
                    for r in cp.runs:
                        r.font.size = Pt(10)
                        if i == 0:
                            r.bold = True
            ncol = len(rows[0])
            if rows[0][0] == "Kode" or rows[0][-1] == "Biaya (Rp)":  # tabel jadwal/biaya tidak terbelah halaman
                for row in t.rows[:-1]:
                    for c in row.cells:
                        c.paragraphs[0].paragraph_format.keep_with_next = True
            if rows[0][0] == "Kode":
                widths = [Cm(1.3), Cm(4.5), Cm(2.4), Cm(1.6), Cm(1.8), Cm(2.0)]
            elif ncol == 3 and rows[0][-1] == "Biaya (Rp)":
                widths = [Cm(1.0), Cm(9.6), Cm(3.0)]
            elif ncol == 6:
                widths = [Cm(1.0), Cm(2.8), Cm(2.5), Cm(2.2), Cm(3.1), Cm(2.4)]
            elif ncol == 4 and rows[0][-1] == "Gambar":
                widths = [Cm(1.0), Cm(3.8), Cm(8.6), Cm(1.8)]
            elif ncol == 4:
                widths = [Cm(1.0), Cm(3.6), Cm(2.6), Cm(6.8)]
            elif ncol == 2:
                widths = [Cm(4.5), Cm(8.5)]
            else:
                widths = [Cm(1.0)] + [Cm(13.0 / (ncol - 1))] * (ncol - 1)
            if True:
                t.autofit = False
                grid = t._tbl.tblGrid
                for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
                    gc.set(qn("w:w"), str(int(w.twips)))
                tblPr = t._tbl.tblPr
                tw = OxmlElement("w:tblW")
                tw.set(qn("w:w"), str(int(sum(w.twips for w in widths))))
                tw.set(qn("w:type"), "dxa")
                for old in tblPr.findall(qn("w:tblW")):
                    tblPr.remove(old)
                tblPr.append(tw)
                for row in t.rows:
                    for c, w in zip(row.cells, widths):
                        c.width = w
            for i, row in enumerate(t.rows):  # baris tidak terbelah, judul kolom diulang
                trPr = row._tr.get_or_add_trPr()
                trPr.append(OxmlElement("w:cantSplit"))
                if i == 0:
                    trPr.append(OxmlElement("w:tblHeader"))
            doc.add_paragraph()
        elif kind == "li":
            # kalimat pengantar (berakhir titik dua) tidak boleh terpisah halaman dari butir pertama
            if lvl == 1 and doc.paragraphs and doc.paragraphs[-1].text.rstrip().endswith(":"):
                doc.paragraphs[-1].paragraph_format.keep_with_next = True
            if lvl == 1 or num_id is None:
                num_id = new_list(doc, lvl)
            p = para(doc, "")
            p._p.get_or_add_pPr().insert(0, parse_xml(
                f'<w:numPr {nsdecls("w")}><w:ilvl w:val="0"/><w:numId w:val="{num_id}"/></w:numPr>'))
            add_runs(p, text)
        else:
            para(doc, text, first_indent=Cm(1.25))


def cited_authors(md_texts):
    """Kumpulkan nama penulis pertama yang disitasi di teks bab."""
    names = set()
    for t in md_texts:
        for m in re.finditer(r"([A-Z][A-Za-z'’\-]+)(?: dkk\.| & [A-Z][A-Za-z]+| dan [A-Z][A-Za-z]+)?,? \(?(20\d\d)\)?", t):
            names.add((m.group(1), m.group(2)))
    return names


def daftar_pustaka(doc, cited):
    with open(os.path.join(LAPORAN, "02-referensi.md"), encoding="utf-8") as f:
        txt = f.read()
    sec = txt.split("## C. Daftar Pustaka", 1)[1]
    refs = [r.strip() for r in sec.split("\n\n") if re.match(r"^[A-Z]", r.strip())]
    heading_center(doc, "DAFTAR PUSTAKA")
    count = 0
    for r in refs:
        first = r.split(",", 1)[0]
        year = re.search(r"\((20\d\d)\)", r)
        if not year or (first, year.group(1)) not in cited:
            continue
        r = re.sub(r"\s\*\([^)]*\)\*$", "", r)  # buang catatan internal
        r = re.sub(r"\s\*\(DOI[^)]*\)\*", "", r)
        p = para(doc, "", WD_ALIGN_PARAGRAPH.LEFT, left_indent=Cm(1.25), hanging=Cm(1.25), space_after=6)
        p.paragraph_format.line_spacing = 1.0
        add_runs(p, r)
        count += 1
    return count


def build(pages=None):
    pages = pages or {}
    doc = Document()
    set_base_styles(doc)
    setup_headings(doc)
    margins(doc.sections[0])
    cover(doc)

    # Bagian awal (romawi)
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    margins(sec)
    add_page_number_footer(sec, "lowerRoman", start=1)
    toc_placeholder_index = len(doc.paragraphs)

    # Isi (angka)
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    margins(sec)
    add_page_number_footer(sec, "decimal", start=1)
    toc_entries = []
    texts = []
    for i, fn in enumerate(BAB_FILES):
        if i:
            page_break(doc)
        blocks = parse_bab(os.path.join(LAPORAN, fn))
        for b in blocks:
            texts += [" ".join(c for row in b[2] for c in row)] if b[0] == "table" else [b[2]]
        render_bab(doc, blocks, toc_entries)
    page_break(doc)
    toc_entries.append((0, "DAFTAR PUSTAKA"))
    heading_center(doc, "DAFTAR PUSTAKA")  # isi dikosongkan dulu atas permintaan penulis
    n = 0

    # Lampiran: pedoman wawancara (dari 05-pertanyaan-untuk-bapak.md, bagian A–E)
    page_break(doc)
    heading_center(doc, "LAMPIRAN")
    toc_entries.append((0, "LAMPIRAN"))
    p = para(doc, "", WD_ALIGN_PARAGRAPH.LEFT, space_after=6)
    p.add_run("Lampiran 1. Pedoman Wawancara dengan Pemilik Lahan").bold = True
    blocks = []
    for kind, lvl, text in parse_bab(os.path.join(LAPORAN, "05-pertanyaan-untuk-bapak.md")):
        if kind == "h" and text.startswith("F."):
            break
        if (kind == "h" and lvl == 1) or (kind == "p" and re.match(r"^(Tujuan:|Tips:|\*\*Tanggal)", text)):
            continue
        blocks.append((kind, lvl, text))
    render_bab(doc, blocks, [], numbered=False)

    # Lampiran 2: activity diagram lainnya; Lampiran 3: daftar istilah
    for judul_l, berkas in [("Lampiran 2. Activity Diagram Use Case Lainnya", "13-lampiran-activity.md"),
                            ("Lampiran 3. Daftar Istilah", "14-lampiran-istilah.md"),
                            ("Lampiran 4. Dokumentasi Kegiatan", "17-lampiran-dokumentasi.md")]:
        p = para(doc, "", WD_ALIGN_PARAGRAPH.LEFT, space_after=6, keep_next=True)
        p.paragraph_format.page_break_before = True
        add_runs(p, miring(judul_l))
        for r in p.runs:
            r.bold = True
        render_bab(doc, parse_bab(os.path.join(LAPORAN, berkas)), [], numbered=False)

    # Sisipkan daftar isi di bagian romawi
    tmp = Document()
    set_base_styles(tmp)
    setup_headings(tmp)
    for i, judul_d in enumerate(("DAFTAR ISI", "DAFTAR GAMBAR", "DAFTAR TABEL")):
        if i:
            page_break(tmp)
        heading_center(tmp, judul_d)  # isi dibuat otomatis di Word setelah laporan final
    anchor = doc.paragraphs[toc_placeholder_index - 1]._p  # paragraf terakhir sampul
    sectbreak_par = anchor  # daftar isi masuk setelah pemisah bagian sampul
    for el in reversed(list(tmp.element.body)):
        if el.tag.endswith("sectPr"):
            continue
        sectbreak_par.addnext(el)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    return toc_entries, n


def page_map(entries):
    """Render ke PDF lalu cari nomor halaman setiap judul (BAB I = halaman 1)."""
    if not shutil.which("soffice") or not shutil.which("pdftotext"):
        return {}
    d = tempfile.mkdtemp()
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", d, OUT],
                   check=True, capture_output=True)
    pdf = os.path.join(d, os.path.basename(OUT).replace(".docx", ".pdf"))
    text = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    pages_txt = text.split("\f")
    norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
    start = next(i for i, pg in enumerate(pages_txt) if re.search(r"^\s*BAB I\s*$", pg, re.M) and "DAFTAR ISI" not in pg)
    result = {}
    last = start
    for _, t in entries:
        key = norm(re.sub(r"^BAB [IVX]+ ", "", t))
        for i in range(last, len(pages_txt)):
            if key in norm(pages_txt[i]):
                result[t] = str(i - start + 1)
                last = i  # judul selalu urut, jadi pencarian lanjut dari halaman ini
                break
    return result


if __name__ == "__main__":
    entries, n = build()
    print(f"OK: {OUT}  ({len(entries)} entri daftar isi, {n} referensi)")
    sys.exit(0)
