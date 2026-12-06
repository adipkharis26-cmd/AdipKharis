"""Buat Lembar Pengumpulan Data untuk dibawa ke bapak (bisa dicetak, diisi tangan).

Pemakaian: python tools/build_lembar_data.py
Hasil   : output/Lembar_Pengumpulan_Data_Bapak.docx

Bahasa sengaja sehari-hari dan huruf besar. Tanda ★ = pertanyaan yang menentukan desain sistem.
"""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "Lembar_Pengumpulan_Data_Bapak.docx")
FONT = "Arial"
HIJAU = RGBColor(0x2E, 0x6B, 0x3F)

doc = Document()
st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_after = Pt(4)
for s in doc.sections:
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(1.8)
    s.top_margin = s.bottom_margin = Cm(1.6)


def teks(p, t, bold=False, size=None, color=None, italic=False):
    r = p.add_run(t)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    return r


def judul(t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.keep_with_next = True
    teks(p, t, bold=True, size=15, color=HIJAU)
    return p


def catatan(t):
    p = doc.add_paragraph()
    teks(p, t, italic=True, size=11, color=RGBColor(0x55, 0x55, 0x55))
    return p


def garis_tabel(tbl):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for sisi in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{sisi}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:color"), "808080")
        b.append(e)
    tblPr.append(b)


def isi_sel(cell, t, bold=False, size=11.5):
    cell.paragraphs[0].paragraph_format.space_after = Pt(0)
    teks(cell.paragraphs[0], t, bold=bold, size=size)


def latar(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_)
    tcPr.append(sh)


def tinggi(row, cm):
    trPr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight")
    h.set(qn("w:val"), str(int(Cm(cm).twips)))
    h.set(qn("w:hRule"), "atLeast")
    trPr.append(h)


def tabel(kepala, baris, lebar, tinggi_baris=0.95, kosong=0):
    """kepala: judul kolom; baris: daftar baris (kolom pertama berisi pertanyaan); kosong: baris kosong tambahan."""
    semua = [list(b) for b in baris] + [[""] * len(kepala) for _ in range(kosong)]
    t = doc.add_table(rows=1 + len(semua), cols=len(kepala))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    garis_tabel(t)
    for j, k in enumerate(kepala):
        isi_sel(t.rows[0].cells[j], k, bold=True)
        latar(t.rows[0].cells[j], "E3EEDF")
    for i, b in enumerate(semua, start=1):
        tinggi(t.rows[i], tinggi_baris)
        for j, v in enumerate(b):
            isi_sel(t.rows[i].cells[j], v, bold=False)
    for row in t.rows:
        for c, w in zip(row.cells, lebar):
            c.width = Cm(w)
    if not any(kepala):  # tabel tanpa judul kolom
        t._tbl.remove(t.rows[0]._tr)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ------------------------------------------------------------------ halaman 1
p = doc.add_paragraph()
teks(p, "Lembar Pengumpulan Data", bold=True, size=22, color=HIJAU)
p = doc.add_paragraph()
teks(p, "Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang", size=13)
catatan("Diisi bersama Bapak. Perkiraan boleh. Kalau lupa, tulis \"lupa\". Tanda ★ = pertanyaan yang paling menentukan "
        "bentuk aplikasi. Kalau ada nota atau buku catatan, foto saja.")
tabel(["", ""], [["Tanggal wawancara", ""], ["Yang mewawancarai", ""], ["Yang diwawancarai", "Bapak ..........................."]],
      [5.5, 11.9], 0.9)

judul("A. Tentang lahan")
tabel(["Pertanyaan", "Jawaban Bapak"], [
    ["1. Luas seluruh lahan (boleh m², bata, atau hektar)", ""],
    ["2. Luas bagian yang ditanami padi dan jagung bergantian", ""],
    ["3. Luas bagian pisang", ""],
    ["4. Padinya jenis apa? Apakah tanpa air irigasi (hanya hujan)?", ""],
    ["5. Jagungnya jenis apa? Merek benihnya?", ""],
    ["6. Pohon pisang ada berapa? Jenis pisang apa?", ""],
    ["7. ★ Pajak lahan per tahun berapa? (kalau ada)", ""],
    ["8. ★ Alat yang dimiliki (cangkul, sprayer, mesin, dll.), kira-kira harga dan umur pakainya", ""],
], [8.2, 9.2], 1.15)

judul("B. Pola tanam dalam setahun")
tabel(["Tanaman", "Bulan tanam", "Bulan panen", "Berapa kali setahun"],
      [["Padi", "", "", ""], ["Jagung", "", "", ""], ["Pisang", "(sudah ada)", "panen bertahap, kira-kira tiap ...... bulan", ""]],
      [3.2, 4.0, 6.0, 4.2], 1.1)

# ------------------------------------------------------------------ halaman 2
judul("C. Uang keluar satu musim terakhir")
p = doc.add_paragraph()
teks(p, "Musim yang diceritakan:   ☐ Padi    ☐ Jagung      Bulan tanam: ............  Bulan panen: ............")
tabel(["Untuk apa", "Beli apa dan berapa banyak", "Harga satuan", "Jumlah uang (Rp)"], [
    ["Benih", "", "", ""],
    ["Pupuk (sebutkan jenisnya)", "", "", ""],
    ["Pupuk (jenis lain)", "", "", ""],
    ["Obat hama / rumput", "", "", ""],
    ["Upah buruh waktu tanam", "...... orang × ...... hari", "", ""],
    ["Upah buruh waktu panen", "...... orang × ...... hari", "", ""],
    ["Sewa alat / mesin (apa?)", "", "", ""],
    ["Ongkos angkut hasil panen", "", "", ""],
    ["Lain-lain (sebutkan)", "", "", ""],
], [4.6, 5.4, 3.2, 4.2], 1.0, kosong=1)
p = doc.add_paragraph()
teks(p, "Kira-kira seluruh uang keluar musim itu:  Rp ........................................", bold=True)

judul("D. Tenaga sendiri")
catatan("Tenaga sendiri = kerja Bapak dan Ibu di lahan yang tidak dibayar uang. Cukup hitung hari, bukan rupiah.")
tabel(["Siapa", "Berapa hari kerja satu musim", "Mengerjakan apa saja"],
      [["Bapak", "", ""], ["Ibu", "", ""], ["Yang lain (sebutkan)", "", ""]], [5.0, 5.4, 7.0], 1.0)
tabel(["Pertanyaan", "Jawaban Bapak"], [
    ["★ Upah buruh sehari di desa berapa? Dapat makan atau tidak?", ""],
    ["★ Menurut Bapak, tenaga sendiri mau ikut dihitung sebagai modal?", "☐ Ya    ☐ Tidak    ☐ Ragu-ragu"],
], [8.2, 9.2], 1.2)

# ------------------------------------------------------------------ halaman 3
judul("E. Hasil panen dan penjualan (musim yang sama)")
tabel(["Tanaman", "Hasil panen (kg)", "Dijual dalam bentuk apa", "Dijual berapa kg", "Harga per kg", "Dijual ke siapa", "Untuk makan sendiri (kg)"], [
    ["Padi", "", "gabah basah / kering / beras", "", "", "", ""],
    ["Jagung", "", "tongkol / pipil basah / pipil kering", "", "", "", ""],
    ["Pisang", "", "per tandan / per sisir / per kg", "", "", "", ""],
], [2.0, 2.2, 3.6, 2.2, 2.0, 2.8, 2.6], 1.3)
tabel(["Pertanyaan", "Jawaban Bapak"], [
    ["★ Satuan yang biasa Bapak pakai saat menjual: kg, kuintal, atau karung?", ""],
    ["Pernah hasil panen disimpan dulu menunggu harga naik?", ""],
], [8.2, 9.2], 1.1)

judul("F. Harga dari pengepul")
tabel(["Pertanyaan", "Jawaban Bapak"], [
    ["★ Bagaimana Bapak tahu harga hari ini? (ditelepon, tanya tetangga, datang)", ""],
    ["Seberapa sering harga berubah? Pernah merasa terlalu murah?", ""],
], [8.2, 9.2], 1.3)
catatan("Kalau bisa, catat harga selama 7 hari ke depan (boleh Ibu atau Bapak yang menulis):")
tabel(["Tanggal", "Harga padi per kg", "Harga jagung per kg", "Harga pisang"], [], [4.0, 4.4, 4.4, 4.6], 0.9, kosong=7)

# ------------------------------------------------------------------ halaman 4
judul("G. Pencatatan sekarang dan HP")
tabel(["Pertanyaan", "Jawaban Bapak"], [
    ["1. Sekarang uang masuk dan keluar kebun dicatat di mana? (buku, nota, tidak dicatat)", ""],
    ["2. Uang kebun dipisah dari uang belanja rumah?", ""],
    ["3. Setelah panen, Bapak tahu untung atau rugi? Bagaimana menghitungnya?", ""],
    ["4. Hal apa yang paling sulit soal catatan atau hitungan uang?", ""],
    ["5. ★ Siapa yang nanti mengetik catatan di HP? (Bapak sendiri, Ibu, anak)", ""],
    ["6. ★ HP apa yang dipakai? Biasa memakai WhatsApp atau internet?", ""],
    ["7. Di lahan ada sinyal internet?", ""],
    ["8. Bapak paling ingin tahu apa dari aplikasi ini? (misalnya untung musim ini, harga hari ini dibanding modal)", ""],
], [8.2, 9.2], 1.25)

judul("H. Rencana pemakaian dan kemungkinan masalah")
tabel(["Pertanyaan", "Jawaban Bapak"], [
    ["1. Lahan mana saja yang mau dicatat di aplikasi? (padi, jagung, pisang; semua atau sebagian)", ""],
    ["2. Selain Bapak, siapa lagi yang akan memakai? (Ibu, anak, orang lain)", ""],
    ["3. Kuota atau pulsa internet HP sebulan kira-kira berapa? Bapak bersedia memakai kuota untuk aplikasi ini?", ""],
    ["4. Hari dan jam apa Bapak biasa sempat memegang HP? (pagi, siang, malam)", ""],
    ["5. Kapan Bapak sempat belajar memakai aplikasi ini bersama saya? (hari dan jam)", ""],
    ["6. Kalau lupa mencatat, biasanya apa penyebabnya? (capek, sibuk, tidak ada HP)", ""],
    ["7. Kalau HP rusak atau hilang, apakah ada HP lain yang bisa dipakai?", ""],
    ["8. Masalah apa yang pernah membuat hasil kebun turun? (kemarau, hama, harga murah)", ""],
], [8.2, 9.2], 1.25)

judul("I. Foto yang diminta (kalau ada)")
for t in ["☐ Foto lahan (bagian padi/jagung dan bagian pisang)", "☐ Foto nota pembelian pupuk, benih, atau obat",
          "☐ Foto buku catatan (kalau ada)", "☐ Foto saat panen atau saat menjual ke pengepul"]:
    p = doc.add_paragraph()
    teks(p, t, size=12)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(10)
teks(p, "Terima kasih, Pak. Jawaban Bapak dipakai untuk menyesuaikan aplikasi dengan cara kerja di kebun.", italic=True, size=11)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("OK:", OUT)
