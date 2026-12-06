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


def use_case_admin():
    d = Diagram("Use Case Admin")
    actor = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;strokeColor=#000000;fillColor=#FFFFFF;fontSize=14;fontStyle=1;"
    uc = "ellipse;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1.5;fontSize=13;"
    assoc = "endArrow=none;entryX=0;entryY=0.5;entryDx=0;entryDy=0;"
    d.vertex("Sistem Informasi Manajemen Keuangan Usaha Tani<br>Lahan Tegal Miring", 210, 10, 420, 400,
             "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=none;verticalAlign=top;fontSize=14;fontStyle=1;strokeWidth=1.5;")
    admin = d.vertex("Admin", 90, 160, 40, 80, actor)
    for label, y in [("Login", 90), ("Kelola Pengguna", 190), ("Kelola Petak Lahan", 290)]:
        d.edge(admin, d.vertex(label, 300, y, 240, 62, uc), assoc)
    d.save("02-use-case-admin.drawio")


def use_case_pemilik():
    d = Diagram("Use Case Pemilik Kebun")
    actor = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;strokeColor=#000000;fillColor=#FFFFFF;fontSize=14;fontStyle=1;"
    uc = "ellipse;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1.5;fontSize=13;"
    assoc = "endArrow=none;entryX=0;entryY=0.5;entryDx=0;entryDy=0;"
    d.vertex("Sistem Informasi Manajemen Keuangan Usaha Tani<br>Lahan Tegal Miring", 210, 10, 640, 700,
             "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=none;verticalAlign=top;fontSize=14;fontStyle=1;strokeWidth=1.5;")
    pemilik = d.vertex("Pemilik Kebun", 90, 340, 40, 80, actor)
    X, W, H = 270, 240, 58
    rows = {}
    for key, label, y in [
        ("login", "Login", 75),
        ("keluar", "Catat Pengeluaran", 160), ("panen", "Catat Hasil Panen", 235), ("jual", "Catat Penjualan ke Pengepul", 310),
        ("harga", "Update Harga Harian", 385), ("musim", "Kelola Musim Tanam", 460),
        ("dash", "Lihat Dashboard", 535), ("lap", "Lihat Laporan Laba Rugi", 610),
    ]:
        rows[key] = d.vertex(label, X, y, W, H, uc)
    hitung = d.vertex("Hitung Biaya dan<br>Untung Otomatis", 590, 545, 240, 66, uc)
    cetak = d.vertex("Cetak Laporan", 610, 455, 200, H, uc)
    ubah = d.vertex("Ubah Catatan", 610, 170, 200, H, uc)
    hapus = d.vertex("Hapus Catatan", 610, 300, 200, H, uc)
    for k in rows:
        d.edge(pemilik, rows[k], assoc)
    dashed = "dashed=1;endArrow=open;endSize=10;"
    d.edge(rows["dash"], hitung, dashed + "exitX=1;exitY=0.5;", "«include»")
    d.edge(rows["lap"], hitung, dashed + "exitX=1;exitY=0.5;", "«include»")
    for ext, k_label in ((ubah, "keluar"), (hapus, "jual")):
        for k in ("keluar", "panen", "jual"):
            d.edge(ext, rows[k], dashed + "exitX=0;exitY=0.5;entryX=1;entryY=0.5;", "«extend»" if k == k_label else "")
    d.edge(cetak, rows["lap"], dashed + "edgeStyle=orthogonalEdgeStyle;exitX=1;exitY=0.5;entryX=1;entryY=0.5;",
           "«extend»", points=[(840, 484), (840, 639)])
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


def activity_pengeluaran():
    a = Activity("Activity Catat Pengeluaran", "Pemilik Kebun", 760)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Membuka menu Catat Pengeluaran")
    n2 = a.act(1, 140, "Menampilkan formulir pengeluaran")
    n3 = a.act(0, 230, "Mengisi tanggal, jenis biaya, jumlah, sifat biaya (tunai/diperhitungkan), dan tujuan biaya", h=80)
    n4 = a.act(0, 345, "Menekan tombol Simpan")
    n5 = a.dec(1, 330, "Data lengkap?")
    n6 = a.act(1, 460, "Menampilkan pesan data belum lengkap")
    n7 = a.act(1, 560, "Menyimpan data pengeluaran")
    n8 = a.act(1, 640, "Menampilkan notifikasi berhasil")
    e = a.end(1, 715)
    for x, y in [(s, n1), (n1, n2), (n2, n3), (n3, n4), (n4, n5)]:
        a.go(x, y)
    a.go(n5, n6, "Tidak", style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    a.go(n6, n3, points=[(35, 487), (35, 270)], style="exitX=0;exitY=0.5;entryX=0;entryY=0.5;")
    a.go(n5, n7, "Ya", points=[(645, 370), (645, 587)], style="exitX=1;exitY=0.5;entryX=1;entryY=0.5;")
    a.go(n7, n8)
    a.go(n8, e)
    a.d.save("03-activity-catat-pengeluaran.drawio")


def activity_harga():
    a = Activity("Activity Update Harga Harian", "Pemilik Kebun", 760)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Membuka menu Harga Harian")
    n2 = a.act(1, 140, "Menampilkan harga terakhir setiap komoditas")
    n3 = a.act(0, 230, "Mengisi harga dari pengepul hari ini")
    n4 = a.act(0, 310, "Menekan tombol Simpan")
    n5 = a.act(1, 310, "Menyimpan harga beserta tanggal")
    n6 = a.act(1, 390, "Menghitung margin per kg (harga harian − HPP)")
    n7 = a.dec(1, 470, "Harga > HPP?")
    n8 = a.act(1, 590, "Menampilkan status untung per kg", w=200)
    n9 = a.act(0, 590, "Menampilkan peringatan harga di bawah modal", w=220)
    e = a.end(1, 700)
    for x, y in [(s, n1), (n1, n2), (n2, n3), (n3, n4), (n4, n5), (n5, n6), (n6, n7)]:
        a.go(x, y)
    a.go(n7, n8, "Ya")
    a.go(n7, n9, "Tidak", points=[(170, 510)], style="exitX=0;exitY=0.5;entryX=0.5;entryY=0;")
    a.go(n8, e)
    a.go(n9, e, points=[(170, 717)], style="exitX=0.5;exitY=1;entryX=0;entryY=0.5;")
    a.d.save("04-activity-update-harga.drawio")


def activity_laporan():
    a = Activity("Activity Lihat Laporan Laba Rugi", "Pemilik Kebun", 860)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Membuka menu Laporan")
    n2 = a.act(0, 220, "Memilih komoditas dan periode (musim tanam atau tahun)", h=64)
    n3 = a.act(1, 220, "Mengambil data pengeluaran, panen, dan penjualan", h=64)
    n4 = a.act(1, 310, "Menghitung alokasi biaya bersama (rumus 2.8)")
    n5 = a.act(1, 390, "Menghitung TC, TR, pendapatan, R/C, dan HPP")
    n6 = a.act(1, 470, "Menampilkan laporan laba rugi")
    n7 = a.dec(0, 455, "Cetak laporan?")
    n8 = a.act(1, 600, "Membuat file PDF laporan")
    n9 = a.act(0, 690, "Mengunduh file PDF")
    e = a.end(0, 800)
    for x, y in [(s, n1), (n1, n2), (n2, n3), (n3, n4), (n4, n5), (n5, n6), (n6, n7)]:
        a.go(x, y)
    a.go(n7, n8, "Ya", points=[(170, 627)], style="exitX=0.5;exitY=1;entryX=0;entryY=0.5;")
    a.go(n8, n9, points=[(490, 717)], style="exitX=0.5;exitY=1;entryX=1;entryY=0.5;")
    a.go(n9, e)
    a.go(n7, e, "Tidak", points=[(35, 495), (35, 817)], style="exitX=0;exitY=0.5;entryX=0;entryY=0.5;")
    a.d.save("05-activity-laporan-laba-rugi.drawio")


def activity_login(aktor="Pengguna", berkas="06-activity-login.drawio"):
    a = Activity("Activity Login", aktor, 780)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Membuka halaman login")
    n2 = a.act(1, 140, "Menampilkan formulir login")
    n3 = a.act(0, 230, "Mengisi nama pengguna dan kata sandi")
    n4 = a.act(0, 310, "Menekan tombol Masuk")
    n5 = a.act(1, 310, "Mencocokkan data dengan data tersimpan")
    n6 = a.dec(1, 400, "Data cocok?")
    n7 = a.act(1, 520, "Menampilkan pesan login gagal")
    n8 = a.act(1, 610, "Membuka dashboard sesuai peran")
    e = a.end(1, 700)
    for x, y in [(s, n1), (n1, n2), (n2, n3), (n3, n4), (n4, n5), (n5, n6)]:
        a.go(x, y)
    a.go(n6, n7, "Tidak", style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    a.go(n7, n3, points=[(35, 547), (35, 257)], style="exitX=0;exitY=0.5;entryX=0;entryY=0.5;")
    a.go(n6, n8, "Ya", points=[(645, 440), (645, 637)], style="exitX=1;exitY=0.5;entryX=1;entryY=0.5;")
    a.go(n8, e)
    a.d.save(berkas)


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
    alur("20-activity-kelola-pengguna.drawio", "Activity Kelola Pengguna", "Admin", [
        ("a", P, "Membuka menu Pengguna"), ("a", S, "Menampilkan daftar akun"),
        ("a", P, "Mengisi data akun baru atau memilih akun yang akan dihapus"), ("a", P, "Menekan tombol Simpan atau Hapus"),
        ("v", "Data valid?", "Menampilkan pesan galat", 2),
        ("a", S, "Menyimpan perubahan akun"), ("a", S, "Menampilkan daftar akun terbaru")])
    alur("21-activity-kelola-petak.drawio", "Activity Kelola Petak Lahan", "Admin", [
        ("a", P, "Membuka menu Petak Lahan"), ("a", S, "Menampilkan luas petak saat ini"),
        ("a", P, "Mengisi luas petak yang baru"), ("a", P, "Menekan tombol Simpan"),
        ("v", "Luas valid?", "Menampilkan pesan galat", 2),
        ("a", S, "Menyimpan luas petak"), ("a", S, "Menampilkan notifikasi berhasil")])
    alur("22-activity-catat-panen.drawio", "Activity Catat Hasil Panen", "Pemilik Kebun", [
        ("a", P, "Membuka menu Catat Hasil Panen"), ("a", S, "Menampilkan formulir panen"),
        ("a", P, "Memilih tanaman lalu mengisi jumlah kilogram dan tanggal"), ("a", P, "Menekan tombol Simpan"),
        ("v", "Data lengkap?", "Menampilkan pesan data belum lengkap", 2),
        ("a", S, "Menyimpan data panen"), ("a", S, "Menampilkan notifikasi berhasil")])
    alur("23-activity-catat-penjualan.drawio", "Activity Catat Penjualan ke Pengepul", "Pemilik Kebun", [
        ("a", P, "Membuka menu Catat Hasil Dijual"), ("a", S, "Menampilkan formulir penjualan"),
        ("a", P, "Memilih tanaman lalu mengisi kilogram, harga per kilogram, dan nama pengepul"), ("a", P, "Menekan tombol Simpan"),
        ("v", "Data lengkap?", "Menampilkan pesan data belum lengkap", 2),
        ("a", S, "Menyimpan data penjualan"), ("a", S, "Menampilkan notifikasi berhasil")])
    alur("24-activity-kelola-musim.drawio", "Activity Kelola Musim Tanam", "Pemilik Kebun", [
        ("a", P, "Membuka menu Musim Tanam"), ("a", S, "Menampilkan musim yang sedang berjalan"),
        ("a", P, "Mengisi tanaman, petak, dan tanggal mulai, atau memilih musim yang akan ditutup"), ("a", P, "Menekan tombol Simpan"),
        ("v", "Data valid?", "Menampilkan pesan galat", 2),
        ("a", S, "Menyimpan musim tanam"), ("a", S, "Menampilkan daftar musim terbaru")])
    alur("25-activity-lihat-dashboard.drawio", "Activity Lihat Dashboard", "Pemilik Kebun", [
        ("a", P, "Membuka halaman Beranda"), ("a", S, "Mengambil data biaya, panen, dan harga"),
        ("a", S, "Menghitung biaya dan untung otomatis"), ("a", S, "Menampilkan ringkasan musim dan harga hari ini")])
    alur("26-activity-cetak-laporan.drawio", "Activity Cetak Laporan", "Pemilik Kebun", [
        ("a", P, "Menekan tombol Cetak pada halaman Laporan"), ("a", S, "Membuat file PDF dari laporan"),
        ("a", S, "Mengirim file PDF untuk diunduh"), ("a", P, "Menyimpan file PDF")])
    alur("27-activity-ubah-catatan.drawio", "Activity Ubah Catatan", "Pemilik Kebun", [
        ("a", P, "Membuka menu Catatan sebelumnya"), ("a", S, "Menampilkan daftar catatan"),
        ("a", P, "Memilih catatan lalu menekan Ubah"), ("a", S, "Menampilkan formulir berisi data lama"),
        ("a", P, "Memperbaiki isian lalu menekan Simpan perubahan"),
        ("v", "Data valid?", "Menampilkan pesan data tidak valid", 3),
        ("a", S, "Menyimpan perubahan dan tanggal diubah"), ("a", S, "Menghitung ulang laporan")])


def activity_hapus():
    a = Activity("Activity Hapus Catatan", "Pemilik Kebun", 700)
    s = a.start(0, 80)
    n1 = a.act(0, 140, "Membuka menu Catatan sebelumnya")
    n2 = a.act(1, 140, "Menampilkan daftar catatan")
    n3 = a.act(0, 230, "Memilih catatan lalu menekan Hapus")
    n4 = a.act(1, 230, "Menampilkan pertanyaan konfirmasi")
    d = a.dec(0, 320, "Pemilik setuju?")
    n5 = a.act(1, 333, "Menghapus catatan")
    n6 = a.act(1, 423, "Menghitung ulang laporan")
    n7 = a.act(1, 513, "Menampilkan notifikasi catatan dihapus")
    e1 = a.end(1, 603)
    e2 = a.end(0, 450)
    for x, y in [(s, n1), (n1, n2), (n2, n3), (n3, n4), (n4, d), (n5, n6), (n6, n7), (n7, e1)]:
        a.go(x, y)
    a.go(d, n5, "Ya")
    a.go(d, e2, "Tidak", style="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    a.d.save("28-activity-hapus-catatan.drawio")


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


# urutan di berkas gabungan: (aktor, nama use case, kunci berkas)
URUTAN = [
    ("Admin", "Login", "login-admin"),
    ("Admin", "Kelola Pengguna", "20-activity-kelola-pengguna.drawio"),
    ("Admin", "Kelola Petak Lahan", "21-activity-kelola-petak.drawio"),
    ("Pemilik Kebun", "Login", "login-pemilik"),
    ("Pemilik Kebun", "Catat Pengeluaran", "03-activity-catat-pengeluaran.drawio"),
    ("Pemilik Kebun", "Catat Hasil Panen", "22-activity-catat-panen.drawio"),
    ("Pemilik Kebun", "Catat Penjualan ke Pengepul", "23-activity-catat-penjualan.drawio"),
    ("Pemilik Kebun", "Update Harga Harian", "04-activity-update-harga.drawio"),
    ("Pemilik Kebun", "Kelola Musim Tanam", "24-activity-kelola-musim.drawio"),
    ("Pemilik Kebun", "Lihat Dashboard", "25-activity-lihat-dashboard.drawio"),
    ("Pemilik Kebun", "Lihat Laporan Laba Rugi", "05-activity-laporan-laba-rugi.drawio"),
    ("Pemilik Kebun", "Cetak Laporan", "26-activity-cetak-laporan.drawio"),
    ("Pemilik Kebun", "Ubah Catatan", "27-activity-ubah-catatan.drawio"),
    ("Pemilik Kebun", "Hapus Catatan", "28-activity-hapus-catatan.drawio"),
]


def activity_gabungan(png_dir=None):
    """Semua activity diagram dalam SATU berkas draw.io, berurutan per aktor, tiap diagram diberi judul bernomor.
    Bila png_dir diberikan, tiap diagram juga ditulis terpisah di sana (sumber ekspor gambar untuk laporan)."""
    global HOOK
    HOOK = {}
    activity_login("Admin", "login-admin")
    activity_login("Pemilik Kebun", "login-pemilik")
    activity_login()
    activity_pengeluaran(); activity_harga(); activity_laporan(); activity_semua(); activity_hapus()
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
