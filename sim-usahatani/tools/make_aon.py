"""Membuat diagram jaringan AON (Activity on Node) dalam format .drawio.

Pemakaian: python tools/make_aon.py
Hasil   : diagram/04-aon-network.drawio              (ada slack: C, D, E)
          diagram/04-aon-network-tanpa-slack.drawio  (semua kegiatan kritis)

Rumus: EF = ES + d | LS = LF - d | SL = LS - ES
ES = EF terbesar dari pendahulu | LF = LS terkecil dari penerus
Angka dihitung otomatis dari durasi dan pendahulu di bawah ini.
"""
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "diagram")
FONT = "fontFamily=Times New Roman;fontColor=#000000;"

# id: (deskripsi, pendahulu, x, y)
KEGIATAN = {
    "A": ("Analisis Proses Bisnis", [], 0, 230),
    "B": ("Membuat ERD", ["A"], 270, 40),
    "C": ("Membuat SKPL", ["A"], 270, 230),
    "D": ("Membuat DFD", ["A"], 270, 420),
    "E": ("Dokumentasi Laporan Awal", ["B", "C"], 540, 40),
    "F": ("Prototyping / Rancangan", ["B", "C", "D"], 540, 320),
    "G": ("Development (Pengembangan)", ["F"], 810, 320),
    "H": ("Testing", ["E", "G"], 1080, 180),
}

DENGAN_SLACK = dict(A=5, B=5, C=4, D=4, E=7, F=6, G=7, H=4)
TANPA_SLACK = dict(A=5, B=5, C=5, D=5, E=13, F=6, G=7, H=4)

W, H = 168, 96
KOL = (W * 5 // 14, W * 4 // 14, W * 5 // 14)  # lebar kolom kiri, tengah, kanan (kasar)


def hitung(durasi):
    urut = list(KEGIATAN)  # sudah berurutan topologis
    es, ef = {}, {}
    for k in urut:
        es[k] = max([ef[p] for p in KEGIATAN[k][1]], default=0)
        ef[k] = es[k] + durasi[k]
    akhir = max(ef.values())
    penerus = {k: [j for j in urut if k in KEGIATAN[j][1]] for k in urut}
    lf, ls = {}, {}
    for k in reversed(urut):
        lf[k] = min([ls[j] for j in penerus[k]], default=akhir)
        ls[k] = lf[k] - durasi[k]
    sl = {k: ls[k] - es[k] for k in urut}
    return es, ef, ls, lf, sl, akhir


def buat(durasi, judul, anak_judul, nama_berkas):
    es, ef, ls, lf, sl, akhir = hitung(durasi)
    kritis = {k for k in KEGIATAN if sl[k] == 0}
    sel, n = [], [1]

    def nid():
        n[0] += 1
        return f"c{n[0]}"

    def teks(x, y, w, h, isi, style="", parent="1"):
        i = nid()
        sel.append(
            f'<mxCell id="{i}" value="{escape(str(isi))}" style="text;html=1;align=center;verticalAlign=middle;'
            f'whiteSpace=wrap;{FONT}{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def kotak(x, y, w, h, isi, style, parent="1"):
        i = nid()
        sel.append(
            f'<mxCell id="{i}" value="{escape(str(isi))}" style="rounded=0;whiteSpace=wrap;html=1;{FONT}{style}" '
            f'vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    teks(300, -60, 640, 30, judul, "fontSize=20;fontStyle=1;")
    teks(300, -28, 640, 24, anak_judul, "fontSize=14;fontColor=#C0392B;")

    ids = {}
    for k, (desk, _, x, y) in KEGIATAN.items():
        krit = k in kritis
        fill, stroke, sw = ("#FDECEA", "#C0392B", 3) if krit else ("#EEF3F8", "#333333", 1.5)
        st = f"fillColor={fill};strokeColor={stroke};strokeWidth={sw};"
        cid = nid()
        sel.append(
            f'<mxCell id="{cid}" value="" style="rounded=0;whiteSpace=wrap;html=1;{st}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{W}" height="{H}" as="geometry"/></mxCell>')
        ids[k] = cid
        bw, bh = W // 3, H // 3
        garis = "fillColor=none;strokeColor=%s;strokeWidth=1;" % stroke
        # baris atas: ES | ID | EF
        kotak(0, 0, bw, bh, es[k], garis + "fontSize=14;", cid)
        kotak(bw, 0, bw, bh, k, garis + "fontSize=15;fontStyle=1;", cid)
        kotak(2 * bw, 0, W - 2 * bw, bh, ef[k], garis + "fontSize=14;", cid)
        # baris tengah: SL | Deskripsi
        kotak(0, bh, bw, bh, sl[k], garis + "fontSize=14;", cid)
        kotak(bw, bh, W - bw, bh, desk, garis + "fontSize=10;", cid)
        # baris bawah: LS | d | LF
        kotak(0, 2 * bh, bw, bh, ls[k], garis + "fontSize=14;", cid)
        kotak(bw, 2 * bh, bw, bh, durasi[k], garis + "fontSize=14;", cid)
        kotak(2 * bw, 2 * bh, W - 2 * bw, bh, lf[k], garis + "fontSize=14;", cid)

    for k, (_, pend, _, _) in KEGIATAN.items():
        for p in pend:
            krit = p in kritis and k in kritis and ls[k] == ef[p] and sl[p] == 0
            warna, tebal = ("#C0392B", 3) if krit else ("#555555", 1.5)
            sel.append(
                f'<mxCell id="{nid()}" value="" style="endArrow=block;endFill=1;html=1;strokeColor={warna};'
                f'strokeWidth={tebal};exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;" '
                f'edge="1" parent="1" source="{ids[p]}" target="{ids[k]}">'
                f'<mxGeometry relative="1" as="geometry"/></mxCell>')

    # legenda kotak
    lx, ly = 1080, 420
    teks(lx - 10, ly - 30, 190, 24, "Keterangan kotak", "fontSize=12;fontStyle=1;")
    bw, bh = 56, 28
    for r, baris in enumerate([("ES", "ID", "EF"), ("SL", "Deskripsi", ""), ("LS", "d", "LF")]):
        if r == 1:
            kotak(lx, ly + bh, bw, bh, "SL", "fillColor=#FFFFFF;strokeColor=#333333;fontSize=12;")
            kotak(lx + bw, ly + bh, 2 * bw, bh, "Deskripsi", "fillColor=#FFFFFF;strokeColor=#333333;fontSize=12;")
        else:
            for c, v in enumerate(baris):
                kotak(lx + c * bw, ly + r * bh, bw, bh, v, "fillColor=#FFFFFF;strokeColor=#333333;fontSize=12;")
    teks(lx - 10, ly + 3 * bh + 6, 200, 70,
         "EF = ES + d<br>LS = LF - d<br>SL = LS - ES<br>Merah = jalur kritis (SL = 0)", "fontSize=11;align=left;")

    xml = ('<mxfile host="app.diagrams.net"><diagram name="AON Network" id="aon">'
           '<mxGraphModel dx="1000" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
           'fold="1" page="1" pageScale="1" pageWidth="1400" pageHeight="700" math="0" shadow="0">'
           f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(sel)}</root></mxGraphModel></diagram></mxfile>')
    os.makedirs(OUT, exist_ok=True)
    target = os.path.join(OUT, nama_berkas)
    with open(target, "w", encoding="utf-8") as f:
        f.write(xml)
    print("dibuat:", target, "| lama proyek:", akhir, "| kritis:", " ".join(sorted(kritis)))


if __name__ == "__main__":
    buat(DENGAN_SLACK, "Jaringan AON (Activity on Node)",
         "Jalur kritis A - B - F - G - H = 27 hari", "04-aon-network.drawio")
    buat(TANPA_SLACK, "AON Network (tidak ada slack)",
         "Semua kegiatan kritis (SL = 0), lama proyek = 27 hari", "04-aon-network-tanpa-slack.drawio")
