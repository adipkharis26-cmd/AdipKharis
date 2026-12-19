"""Membuat file diagram .drawio (bisa dibuka & diedit di app.diagrams.net atau VS Code).

Pemakaian: python tools/make_drawio.py
Hasil   : diagram/01-tahapan-prototyping.drawio, diagram/02-use-case-admin.drawio, 02-use-case-pemilik.drawio

Catatan: file yang sudah ada TIDAK ditimpa (agar hasil edit manual di diagrams.net aman).
Tambahkan argumen --force hanya jika memang ingin membuat ulang dari awal.
"""
import os
import sys
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "diagram")
FONT = "fontFamily=Times New Roman;fontColor=#000000;"


HOOK = None  # dict nama-berkas -> isi sel, diisi saat membuat berkas gabungan


class Diagram:
    def __init__(self, name):
        self.name, self.cells, self.n = name, [], 1
        self.geo = {}

    def _id(self):
        self.n += 1
        return f"c{self.n}"

    def vertex(self, label, x, y, w, h, style):
        i = self._id()
        self.geo[i] = (x, y, w, h)
        self.cells.append(
            f'<mxCell id="{i}" value="{escape(label, {chr(34): "&quot;"})}" style="{style}{FONT}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def edge(self, src, dst, style="", label="", points=()):
        i = self._id()
        pts = "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points)
        pts = f'<Array as="points">{pts}</Array>' if pts else ""
        self.cells.append(
            f'<mxCell id="{i}" value="{escape(label)}" style="endArrow=block;endFill=1;html=1;strokeColor=#000000;'
            f'strokeWidth=1.5;{FONT}fontSize=12;{style}" edge="1" parent="1" source="{src}" target="{dst}">'
            f'<mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')
        return i

    def save(self, filename):
        body = "".join(self.cells)
        xml = (f'<mxfile host="app.diagrams.net"><diagram name="{self.name}" id="{filename}">'
               f'<mxGraphModel dx="1000" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
               f'arrows="1" fold="1" page="1" pageScale="1" pageWidth="900" pageHeight="1000" math="0" shadow="0">'
               f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>')
        if HOOK is not None:
            HOOK[filename] = body
            return
        os.makedirs(OUT, exist_ok=True)
        target = os.path.join(OUT, filename)
        if os.path.exists(target) and "--force" not in sys.argv:
            print("LEWATI (sudah ada, mungkin sudah diedit manual):", target)
            return
        with open(target, "w", encoding="utf-8") as f:
            f.write(xml)
        print("OK:", os.path.join(OUT, filename))


def prototyping():
    d = Diagram("Tahapan Prototyping")
    box = "rounded=1;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1.5;fontSize=14;"
    W, H, x = 280, 64, 60
    lbl = lambda t, s: f"<b>{t}</b><br><font style=&quot;font-size:12px&quot;>{s}</font>"
    b1 = d.vertex(lbl("1. Identifikasi Kebutuhan", "observasi, wawancara, studi pustaka"), x, 20, W, H, box)
    b2 = d.vertex(lbl("2. Perancangan Prototipe", "use case, activity diagram, desain Figma"), x, 130, W, H, box)
    b3 = d.vertex(lbl("3. Evaluasi Prototipe", "dicoba dan dinilai oleh pemilik lahan"), x, 240, W, H, box)
    dec = d.vertex("<b>Sudah sesuai?</b>", x + 50, 350, 180, 90,
                   "rhombus;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1.5;fontSize=14;")
    b4 = d.vertex(lbl("4. Perbaikan Prototipe", "revisi sesuai masukan"), 420, 363, 240, H, box)
    b5 = d.vertex(lbl("5. Rancangan Final", "didokumentasikan pada BAB IV"), x, 490, W, H, box)
    d.edge(b1, b2)
    d.edge(b2, b3)
    d.edge(b3, dec)
    d.edge(dec, b5, label="Ya")
    d.edge(dec, b4, label="Tidak")
    d.edge(b4, b3, "edgeStyle=orthogonalEdgeStyle;exitX=0.5;exitY=0;entryX=1;entryY=0.5;", points=[(540, 272)])
    d.save("01-tahapan-prototyping.drawio")


BATAS = "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=none;verticalAlign=top;fontSize=16;fontStyle=1;strokeWidth=1.5;"
AKTOR = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;strokeColor=#000000;fillColor=#FFFFFF;fontSize=14;fontStyle=1;"
UC = "ellipse;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1.5;fontSize=13;"
ASOSIASI = "endArrow=none;entryX=0;entryY=0.5;entryDx=0;entryDy=0;"
PUTUS = "dashed=1;endArrow=open;endSize=10;"


def use_case_admin():
    d = Diagram("Use Case Admin")
    d.vertex("Catat Tuai", 210, 10, 420, 360, BATAS)
    admin = d.vertex("Admin", 90, 150, 40, 80, AKTOR)
    for label, y in [("Masuk", 70), ("Kelola Pengguna", 170), ("Kelola Petak Lahan", 270)]:
        d.edge(admin, d.vertex(label, 300, y, 240, 62, UC), ASOSIASI)
    d.save("02-use-case-admin.drawio")


def use_case_pemilik():
    """Nama use case sama persis dengan acuan-sinkron.md bagian 4."""
    d = Diagram("Use Case Pemilik Kebun")
    d.vertex("Catat Tuai", 210, 10, 640, 790, BATAS)
    pemilik = d.vertex("Pemilik Kebun", 70, 370, 40, 80, AKTOR)
    X, W, H = 260, 250, 58
    baris = {}
    for key, label, y in [
        ("masuk", "Masuk", 60), ("keluar", "Catat Uang Keluar", 140), ("panen", "Catat Panen dan Jual", 220),
        ("harga", "Isi Harga Hari Ini", 300), ("musim", "Kelola Musim Tanam", 380), ("beranda", "Lihat Beranda", 460),
        ("laporan", "Lihat Laporan Untung Rugi", 540), ("riwayat", "Lihat Riwayat", 690),
    ]:
        baris[key] = d.vertex(label, X, y, W, H, UC)
        d.edge(pemilik, baris[key], ASOSIASI)
    hitung = d.vertex("Hitung Untung Rugi<br>Otomatis", 600, 470, 230, 66, UC)
    bagikan = d.vertex("Bagikan Laporan<br>(PDF atau WhatsApp)", 600, 590, 230, 66, UC)
    ubah = d.vertex("Ubah Catatan", 620, 660, 200, H, UC)
    hapus = d.vertex("Hapus Catatan", 620, 735, 200, H, UC)
    d.edge(baris["beranda"], hitung, PUTUS + "exitX=1;exitY=0.5;entryX=0;entryY=0.3;", "«include»")
    d.edge(baris["laporan"], hitung, PUTUS + "exitX=1;exitY=0.5;entryX=0;entryY=0.7;", "«include»")
    d.edge(bagikan, baris["laporan"], PUTUS + "exitX=0;exitY=0.5;entryX=1;entryY=0.8;", "«extend»")
    d.edge(ubah, baris["riwayat"], PUTUS + "exitX=0;exitY=0.5;entryX=1;entryY=0.3;", "«extend»")
    d.edge(hapus, baris["riwayat"], PUTUS + "exitX=0;exitY=0.5;entryX=1;entryY=0.7;", "«extend»")
    d.save("02-use-case-pemilik.drawio")


class Activity:
    """Activity diagram dua lajur (swimlane): Pengguna | Sistem."""

    LANE_W = 320
    ACT = "rounded=1;arcSize=40;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1.5;fontSize=13;"
    DEC = "rhombus;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1.5;fontSize=12;"

    def __init__(self, name, actor, height):
        self.d = Diagram(name)
        lane = "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=none;verticalAlign=top;fontSize=14;fontStyle=1;strokeWidth=1.5;spacingTop=8;"
        self.d.vertex(actor, 20, 20, self.LANE_W, height, lane)
        self.d.vertex("Sistem", 20 + self.LANE_W, 20, self.LANE_W, height, lane)
        # garis bawah judul lajur
        self.d.vertex("", 20, 60, self.LANE_W * 2, 1, "line;strokeWidth=1.5;html=1;strokeColor=#000000;")

    def cx(self, lane):
        return 20 + self.LANE_W * lane + self.LANE_W // 2

    def start(self, lane, y):
        return self.d.vertex("", self.cx(lane) - 15, y, 30, 30, "ellipse;html=1;fillColor=#000000;strokeColor=#000000;")

    def end(self, lane, y):
        return self.d.vertex("", self.cx(lane) - 17, y, 34, 34,
                             "ellipse;html=1;shape=endState;fillColor=#000000;strokeColor=#000000;strokeWidth=1.5;")

    def act(self, lane, y, text, w=240, h=54):
        return self.d.vertex(text, self.cx(lane) - w // 2, y, w, h, self.ACT)

    def dec(self, lane, y, text, w=150, h=80):
        return self.d.vertex(text, self.cx(lane) - w // 2, y, w, h, self.DEC)

    def go(self, a, b, label="", points=(), style=""):
        if not style and not points:
            # pilih titik sambung otomatis agar garis lurus dan rapi
            ax, ay, aw, ah = self.d.geo[a]
            bx, by, bw, bh = self.d.geo[b]
            acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
            if abs(acx - bcx) < 5:
                style = "exitX=0.5;exitY=1;entryX=0.5;entryY=0;"
            elif abs(acy - bcy) < 25:
                style = "exitX=1;exitY=0.5;entryX=0;entryY=0.5;" if bcx > acx else "exitX=0;exitY=0.5;entryX=1;entryY=0.5;"
            else:
                # turun dulu, menyeberang lajur di celah antarbaris, lalu masuk dari atas
                mid = (ay + ah + by) / 2
                style = "exitX=0.5;exitY=1;entryX=0.5;entryY=0;"
                points = [(acx, mid), (bcx, mid)]
        return self.d.edge(a, b, "edgeStyle=orthogonalEdgeStyle;rounded=0;endArrow=open;endSize=10;" + style,
                           label, points)


def activity_masuk(aktor="Pengguna", berkas="act-01-masuk.drawio"):
    a = Activity("Activity Masuk", aktor, 780)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Membuka halaman Masuk")
    n2 = a.act(1, 140, "Menampilkan formulir masuk")
    n3 = a.act(0, 230, "Mengisi nama pengguna dan kata sandi")
    n4 = a.act(0, 310, "Menekan tombol Masuk")
    n5 = a.act(1, 310, "Mencocokkan data dengan data tersimpan")
    n6 = a.dec(1, 400, "Data cocok?")
    n7 = a.act(1, 520, "Menampilkan pesan nama pengguna atau kata sandi salah", h=64)
    n8 = a.act(1, 620, "Membuka halaman awal sesuai peran", h=54)
    e = a.end(1, 705)
    for x, y in [(s, n1), (n1, n2), (n2, n3), (n3, n4), (n4, n5), (n5, n6)]:
        a.go(x, y)
    a.go(n6, n7, "Tidak", style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    a.go(n7, n3, points=[(35, 552), (35, 257)], style="exitX=0;exitY=0.5;entryX=0;entryY=0.5;")
    a.go(n6, n8, "Ya", points=[(645, 440), (645, 647)], style="exitX=1;exitY=0.5;entryX=1;entryY=0.5;")
    a.go(n8, e)
    a.d.save(berkas)


def activity_panen_jual():
    a = Activity("Activity Catat Panen dan Jual", "Pemilik Kebun", 1040)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Menekan (+) lalu memilih Panen & Jual")
    n2 = a.act(1, 140, "Menampilkan pilihan tanaman")
    n3 = a.act(0, 230, "Memilih tanaman")
    n4 = a.act(0, 310, "Mengisi berat panen (kg) dan tanggal")
    d = a.dec(0, 395, "Dijual sekarang?", w=160)
    n5 = a.act(0, 525, "Mengisi harga per kg (terisi harga hari ini) dan nama pembeli", h=64)
    n6 = a.act(1, 530, "Menampilkan ringkasan untuk diperiksa")
    n7 = a.act(0, 620, "Menekan tombol Simpan")
    d2 = a.dec(1, 607, "Data lengkap?")
    m = a.act(1, 727, "Menampilkan pesan data belum lengkap")
    n8 = a.act(1, 820, "Menyimpan panen, dan penjualan bila dijual")
    n9 = a.act(1, 900, "Menampilkan bukti tersimpan dan modal per kilo terbaru", h=64)
    e = a.end(1, 990)
    for x, y in [(s, n1), (n1, n2), (n2, n3), (n3, n4), (n4, d)]:
        a.go(x, y)
    a.go(d, n5, "Ya", style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    a.go(d, n6, "Tidak", points=[(500, 435)], style="exitX=1;exitY=0.5;entryX=0.5;entryY=0;")
    a.go(n5, n6, style="exitX=1;exitY=0.5;entryX=0;entryY=0.5;", points=[(330, 557)])
    a.go(n6, n7)
    a.go(n7, d2, style="exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
    a.go(d2, m, "Tidak", style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    a.go(m, n4, points=[(35, 754), (35, 337)], style="exitX=0;exitY=0.5;entryX=0;entryY=0.5;")
    a.go(d2, n8, "Ya", points=[(645, 647), (645, 847)], style="exitX=1;exitY=0.5;entryX=1;entryY=0.5;")
    a.go(n8, n9)
    a.go(n9, e)
    a.d.save("act-04-catat-panen-jual.drawio")


def activity_bagikan():
    a = Activity("Activity Bagikan Laporan", "Pemilik Kebun", 690)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Membuka halaman Laporan")
    d = a.dec(0, 225, "Cara membagikan?", w=170)
    w1 = a.act(1, 238, "Menyusun ringkasan laporan menjadi pesan")
    w2 = a.act(1, 318, "Membuka WhatsApp berisi pesan siap kirim")
    p1 = a.act(1, 430, "Menampilkan laporan dalam bentuk siap cetak")
    p2 = a.act(0, 520, "Menyimpan laporan sebagai berkas PDF")
    e = a.end(1, 610)
    a.go(s, n1)
    a.go(n1, d)
    a.go(d, w1, "Kirim WA")
    a.go(w1, w2)
    a.go(d, p1, "Unduh PDF", points=[(180, 401), (500, 401)], style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    a.go(p1, p2)
    a.go(p2, e, points=[(180, 627)], style="exitX=0.5;exitY=1;entryX=0;entryY=0.5;")
    a.go(w2, e, points=[(645, 345), (645, 627)], style="exitX=1;exitY=0.5;entryX=1;entryY=0.5;")
    a.d.save("act-07-bagikan-laporan.drawio")


def alur(berkas, judul, aktor, langkah):
    """Activity diagram dua lajur dari daftar langkah; satu kotak = satu aktivitas.
    langkah: ("a", lajur, teks)  atau  ("v", teks_keputusan, teks_galat, indeks_tujuan_ulang).
    Percabangan 'v' ada di lajur Sistem: 'Tidak' menampilkan pesan lalu kembali ke langkah pengguna
    nomor indeks_tujuan_ulang (hitungan langkah "a" dari 0); 'Ya' lanjut ke langkah berikutnya."""
    tinggi = 140 + sum(90 if k[0] == "a" else 210 for k in langkah) + 100
    a = Activity(judul, aktor, tinggi)
    y, simpul, prev, pending = 140, [], None, None
    prev = a.start(langkah[0][1], 80)
    for k in langkah:
        if k[0] == "a":
            n = a.act(k[1], y, k[2])
            if pending:
                d, dy = pending
                a.go(d, n, "Ya", points=[(645, dy + 40), (645, y + 27)], style="exitX=1;exitY=0.5;entryX=1;entryY=0.5;")
                pending = None
            else:
                a.go(prev, n)
            simpul.append((n, y))
            prev, y = n, y + 90
        else:
            _, teks, galat, tujuan = k
            d = a.dec(1, y, teks)
            a.go(prev, d)
            m = a.act(1, y + 120, galat)
            a.go(d, m, "Tidak", style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
            t, ty = simpul[tujuan]
            a.go(m, t, points=[(35, y + 147), (35, ty + 27)], style="exitX=0;exitY=0.5;entryX=0;entryY=0.5;")
            pending, prev, y = (d, y), None, y + 210
    a.go(prev, a.end(1, y))
    a.d.save(berkas)


def activity_semua():
    P, S = 0, 1
    alur("act-02-lihat-beranda.drawio", "Activity Lihat Beranda", "Pemilik Kebun", [
        ("a", P, "Membuka menu Beranda"), ("a", S, "Mengambil catatan musim yang sedang berjalan"),
        ("a", S, "Menghitung untung rugi otomatis"),
        ("a", S, "Menampilkan untung musim ini, uang masuk, modal, harga hari ini, dan riwayat terakhir"),
        ("a", P, "Memilih tab tanaman bila ingin melihat satu tanaman"),
        ("a", S, "Menampilkan angka untuk tanaman yang dipilih")])
    alur("act-03-catat-uang-keluar.drawio", "Activity Catat Uang Keluar", "Pemilik Kebun", [
        ("a", P, "Menekan (+) lalu memilih Uang Keluar"), ("a", S, "Menampilkan pilihan tanaman dan jenis biaya"),
        ("a", P, "Memilih tanaman dan jenis biaya"), ("a", P, "Mengisi jumlah Rp dan tanggal lalu menekan Lanjut"),
        ("a", S, "Menampilkan ringkasan untuk diperiksa"), ("a", P, "Menekan tombol Simpan"),
        ("v", "Data lengkap?", "Menampilkan pesan data belum lengkap", 3),
        ("a", S, "Menyimpan catatan (tenaga keluarga otomatis tidak bayar uang)"),
        ("a", S, "Menampilkan bukti tersimpan dan modal tanaman terbaru")])
    alur("act-05-isi-harga.drawio", "Activity Isi Harga Hari Ini", "Pemilik Kebun", [
        ("a", P, "Menekan tombol Harga di Beranda"), ("a", S, "Menampilkan harga terakhir dan modal per kilo tiap tanaman"),
        ("a", P, "Mengisi harga per kg untuk tanaman yang harganya berubah"), ("a", P, "Memilih tanggal lalu menekan Simpan harga"),
        ("v", "Ada harga diisi?", "Menampilkan pesan belum ada harga yang diisi", 2),
        ("a", S, "Menyimpan harga beserta tanggal"),
        ("a", S, "Menampilkan untung atau rugi per kg dibanding modal per kilo")])
    alur("act-06-lihat-laporan.drawio", "Activity Lihat Laporan Untung Rugi", "Pemilik Kebun", [
        ("a", P, "Membuka menu Laporan"), ("a", P, "Memilih tanaman (tab) dan musim"),
        ("a", S, "Mengambil catatan biaya, panen, dan penjualan musim itu"),
        ("a", S, "Membagi biaya bersama (rumus 2.8)"), ("a", S, "Menghitung untung rugi otomatis (rumus 2.1 sampai 2.7)"),
        ("a", S, "Menampilkan untung bersih, modal per kilo, dan rinciannya")])
    alur("act-08-lihat-riwayat.drawio", "Activity Lihat Riwayat", "Pemilik Kebun", [
        ("a", P, "Membuka menu Riwayat"), ("a", S, "Menampilkan semua catatan per tanggal seperti mutasi rekening"),
        ("a", P, "Memilih tab tanaman"), ("a", S, "Menampilkan catatan tanaman yang dipilih")])
    alur("act-09-ubah-catatan.drawio", "Activity Ubah Catatan", "Pemilik Kebun", [
        ("a", P, "Membuka menu Riwayat"), ("a", S, "Menampilkan daftar catatan"),
        ("a", P, "Menekan catatan yang salah"), ("a", S, "Menampilkan formulir berisi data lama"),
        ("a", P, "Memperbaiki isian lalu menekan Simpan perubahan"),
        ("v", "Data valid?", "Menampilkan pesan data tidak valid", 4),
        ("a", S, "Menyimpan perubahan"), ("a", S, "Menghitung ulang untung rugi")])
    alur("act-11-kelola-musim.drawio", "Activity Kelola Musim Tanam", "Pemilik Kebun", [
        ("a", P, "Membuka menu Akun lalu Musim tanam"), ("a", S, "Menampilkan musim yang sedang berjalan"),
        ("a", P, "Mengisi tanaman, petak, dan tanggal mulai, atau memilih musim yang akan ditutup"), ("a", P, "Menekan tombol Simpan"),
        ("v", "Data valid?", "Menampilkan pesan galat", 2),
        ("a", S, "Menyimpan musim tanam"), ("a", S, "Menampilkan daftar musim terbaru")])
    alur("act-12-kelola-pengguna.drawio", "Activity Kelola Pengguna", "Admin", [
        ("a", P, "Membuka menu Pengguna"), ("a", S, "Menampilkan daftar akun"),
        ("a", P, "Mengisi data akun baru atau memilih akun yang akan dihapus"), ("a", P, "Menekan tombol Simpan atau Hapus"),
        ("v", "Data valid?", "Menampilkan pesan galat", 2),
        ("a", S, "Menyimpan perubahan akun"), ("a", S, "Menampilkan daftar akun terbaru")])
    alur("act-13-kelola-petak.drawio", "Activity Kelola Petak Lahan", "Admin", [
        ("a", P, "Membuka menu Petak"), ("a", S, "Menampilkan luas petak saat ini"),
        ("a", P, "Mengisi luas petak yang baru"), ("a", P, "Menekan tombol Simpan"),
        ("v", "Luas valid?", "Menampilkan pesan galat", 2),
        ("a", S, "Menyimpan luas petak"), ("a", S, "Menampilkan pesan berhasil")])


def activity_hapus():
    a = Activity("Activity Hapus Catatan", "Pemilik Kebun", 680)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Membuka menu Riwayat")
    n2 = a.act(1, 140, "Menampilkan daftar catatan")
    n3 = a.act(0, 230, "Menekan catatan lalu menekan Hapus catatan")
    n4 = a.act(1, 230, "Menampilkan pertanyaan konfirmasi")
    d = a.dec(0, 320, "Pemilik setuju?")
    n5 = a.act(1, 333, "Menghapus catatan")
    n6 = a.act(1, 423, "Menghitung ulang untung rugi")
    n7 = a.act(1, 513, "Menampilkan pesan catatan dihapus")
    e1 = a.end(1, 603)
    e2 = a.end(0, 450)
    for x, y in [(s, n1), (n1, n2), (n2, n3), (n3, n4), (n4, d), (n5, n6), (n6, n7), (n7, e1)]:
        a.go(x, y)
    a.go(d, n5, "Ya")
    a.go(d, e2, "Tidak", style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    a.d.save("act-10-hapus-catatan.drawio")


def _geser(body, dx, dy, awalan):
    """Geser semua koordinat sel dan beri awalan id agar bisa digabung dalam satu halaman."""
    import re
    body = re.sub(r'(<mxGeometry x=")(-?[\d.]+)(" y=")(-?[\d.]+)(")',
                  lambda m: f'{m.group(1)}{float(m.group(2)) + dx:g}{m.group(3)}{float(m.group(4)) + dy:g}{m.group(5)}', body)
    body = re.sub(r'(<mxPoint x=")(-?[\d.]+)(" y=")(-?[\d.]+)(")',
                  lambda m: f'{m.group(1)}{float(m.group(2)) + dx:g}{m.group(3)}{float(m.group(4)) + dy:g}{m.group(5)}', body)
    return re.sub(r'\b(id|source|target)="c(\d+)"', lambda m: f'{m.group(1)}="{awalan}c{m.group(2)}"', body)


def _ukuran(body):
    import re
    w = h = 0
    for m in re.finditer(r'<mxGeometry x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="([\d.]+)"', body):
        w = max(w, float(m.group(1)) + float(m.group(3)))
        h = max(h, float(m.group(2)) + float(m.group(4)))
    return w, h


# urutan di berkas gabungan: (aktor, nama use case, kunci berkas), sama dengan acuan-sinkron.md
URUTAN = [
    ("Pemilik Kebun", "Masuk", "masuk-pemilik"),
    ("Pemilik Kebun", "Lihat Beranda", "act-02-lihat-beranda.drawio"),
    ("Pemilik Kebun", "Catat Uang Keluar", "act-03-catat-uang-keluar.drawio"),
    ("Pemilik Kebun", "Catat Panen dan Jual", "act-04-catat-panen-jual.drawio"),
    ("Pemilik Kebun", "Isi Harga Hari Ini", "act-05-isi-harga.drawio"),
    ("Pemilik Kebun", "Lihat Laporan Untung Rugi", "act-06-lihat-laporan.drawio"),
    ("Pemilik Kebun", "Bagikan Laporan", "act-07-bagikan-laporan.drawio"),
    ("Pemilik Kebun", "Lihat Riwayat", "act-08-lihat-riwayat.drawio"),
    ("Pemilik Kebun", "Ubah Catatan", "act-09-ubah-catatan.drawio"),
    ("Pemilik Kebun", "Hapus Catatan", "act-10-hapus-catatan.drawio"),
    ("Pemilik Kebun", "Kelola Musim Tanam", "act-11-kelola-musim.drawio"),
    ("Admin", "Masuk", "masuk-admin"),
    ("Admin", "Kelola Pengguna", "act-12-kelola-pengguna.drawio"),
    ("Admin", "Kelola Petak Lahan", "act-13-kelola-petak.drawio"),
]


def activity_gabungan(png_dir=None):
    """Semua activity diagram dalam SATU berkas draw.io, berurutan per aktor, tiap diagram diberi judul bernomor.
    Bila png_dir diberikan, tiap diagram juga ditulis terpisah di sana (sumber ekspor gambar untuk laporan)."""
    global HOOK
    HOOK = {}
    activity_masuk("Admin", "masuk-admin")
    activity_masuk("Pemilik Kebun", "masuk-pemilik")
    activity_masuk()
    activity_panen_jual(); activity_bagikan(); activity_semua(); activity_hapus()
    bagian, HOOK = HOOK, None

    if png_dir:
        os.makedirs(png_dir, exist_ok=True)
        for nama, body in bagian.items():
            if nama.endswith(".drawio"):
                _tulis(os.path.join(png_dir, nama), "Activity", body)

    KOLOM, LEBAR = 4, 720
    sel, y, nomor, aktor_sekarang, baris = [], 0, 0, None, []

    def selesai_baris():
        nonlocal y, baris
        if baris:
            y += max(h for h in baris) + 80
            baris = []

    for idx, (aktor, nama, kunci) in enumerate(URUTAN):
        if aktor != aktor_sekarang:
            selesai_baris()
            aktor_sekarang = aktor
            sel.append(f'<mxCell id="h{idx}" value="{escape(aktor.upper())}" style="text;html=1;fontSize=26;fontStyle=1;'
                       f'align=left;fontFamily=Times New Roman;" vertex="1" parent="1"><mxGeometry x="20" y="{y}" width="600" height="40" as="geometry"/></mxCell>')
            y += 60
            kolom = 0
        if kolom == KOLOM:
            selesai_baris()
            kolom = 0
        nomor += 1
        x = kolom * LEBAR
        sel.append(f'<mxCell id="t{idx}" value="{nomor}. {escape(aktor)} Diagram Activity - {escape(nama)}" style="text;html=1;fontSize=16;'
                   f'fontStyle=1;align=left;fontFamily=Times New Roman;" vertex="1" parent="1"><mxGeometry x="{x + 20}" y="{y}" width="640" height="30" as="geometry"/></mxCell>')
        body = bagian[kunci]
        sel.append(_geser(body, x, y + 30, f"d{idx}_"))
        baris.append(_ukuran(body)[1] + 50)
        kolom += 1
    selesai_baris()
    _tulis(os.path.join(OUT, "03-activity-diagram.drawio"), "Activity Diagram", "".join(sel))
    print("OK:", os.path.join(OUT, "03-activity-diagram.drawio"), f"({nomor} diagram)")


def _tulis(path, nama, isi):
    xml = (f'<mxfile host="app.diagrams.net"><diagram name="{nama}" id="{os.path.basename(path)}">'
           f'<mxGraphModel dx="1000" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
           f'arrows="1" fold="1" page="1" pageScale="1" pageWidth="3000" pageHeight="3000" math="0" shadow="0">'
           f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{isi}</root></mxGraphModel></diagram></mxfile>')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)


if __name__ == "__main__":
    prototyping()
    use_case_admin()
    use_case_pemilik()
    png = sys.argv[sys.argv.index("--png-dir") + 1] if "--png-dir" in sys.argv else None
    activity_gabungan(png)
