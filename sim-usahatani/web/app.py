"""Catat Tuai — SIM Keuangan Usaha Tani Padi, Jagung, dan Pisang (web responsif).

Jalankan:  python app.py   lalu buka http://localhost:5000
Dari HP (satu WiFi): buka http://<IP-laptop>:5000
Akun contoh: bapak / tani123 (Pemilik Kebun), admin / tani123 (Admin)
"""
import os
import secrets
import sqlite3
from datetime import date
from functools import wraps

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import db
import hitung

app = Flask(__name__)


def _kunci_rahasia():
    """Kunci sesi: dari SIM_SECRET, atau dibuat acak sekali lalu disimpan di data/ (tidak ikut git)."""
    if os.environ.get("SIM_SECRET"):
        return os.environ["SIM_SECRET"]
    berkas = os.path.join(os.path.dirname(db.DB_PATH), "secret.key")
    os.makedirs(os.path.dirname(berkas), exist_ok=True)
    if not os.path.exists(berkas):
        with open(berkas, "w") as f:
            f.write(secrets.token_hex(32))
    with open(berkas) as f:
        return f.read().strip()


app.secret_key = _kunci_rahasia()

KOMODITAS = ["padi", "jagung", "pisang"]
JENIS_BIAYA = ["Benih", "Pupuk", "Obat", "Upah buruh", "Sewa alat", "Tenaga keluarga", "Pajak lahan", "Penyusutan alat", "Lainnya"]
# ubin pilihan di layar "Untuk apa uangnya?": (nilai disimpan, label ramah, keterangan)
UBIN_BIAYA = [("Pupuk", "Pupuk", "urea, phonska"), ("Benih", "Benih", "bibit"), ("Obat", "Obat hama", "semprot"),
              ("Upah buruh", "Upah buruh", "tanam, panen"), ("Tenaga keluarga", "Tenaga keluarga", "tidak bayar uang"),
              ("Sewa alat", "Sewa alat", "traktor, perontok"), ("Pajak lahan", "Pajak lahan", "untuk semua lahan"),
              ("Lainnya", "Lainnya", "")]


# ---------------------------------------------------------------- utilitas
def conn():
    if "db" not in g:
        g.db = db.connect()
    return g.db


@app.teardown_appcontext
def tutup(_):
    c = g.pop("db", None)
    if c is not None:
        c.close()


@app.template_filter("rp")
def rp(n, tanda=False):
    if n is None:
        return "–"
    s = f"{abs(round(n)):,}".replace(",", ".")
    awal = ("+" if n > 0 else "−" if n < 0 else "") if tanda else ("−" if n < 0 else "")
    return f"{awal}Rp{s}"


@app.template_filter("angka")
def angka(n, desimal=0):
    if n is None:
        return "–"
    if desimal:
        return f"{n:.{desimal}f}".replace(".", ",")
    return f"{round(n):,}".replace(",", ".")


@app.template_filter("tgl")
def tgl(s):
    if not s:
        return "–"
    bln = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    try:
        d = date.fromisoformat(s)
    except ValueError:
        return s  # data lama yang formatnya tidak valid tetap tampil, tidak membuat halaman error
    return f"{d.day} {bln[d.month - 1]} {d.year}"


def tanggal_valid(s):
    try:
        return len(s) == 10 and date.fromisoformat(s) is not None
    except (TypeError, ValueError):
        return False


def ke_int(s):
    try:
        return int(s)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- CSRF
def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


app.jinja_env.globals.update(csrf_token=csrf_token)


@app.before_request
def cek_csrf():
    if request.method == "POST":
        if not session.get("csrf") or request.form.get("csrf") != session["csrf"]:
            abort(400)


def pengguna():
    uid = session.get("uid")
    return conn().execute("SELECT * FROM pengguna WHERE id=?", (uid,)).fetchone() if uid else None


def perlu_login(peran=None):
    def dek(f):
        @wraps(f)
        def bungkus(*a, **k):
            u = pengguna()
            if u is None:
                return redirect(url_for("login"))
            g.user = u
            if peran and u["peran"] != peran:
                abort(403)
            return f(*a, **k)
        return bungkus
    return dek


def musim_aktif():
    return conn().execute(
        "SELECT m.*, p.nama AS petak FROM musim m JOIN petak p ON p.id=m.petak_id "
        "WHERE m.selesai IS NULL ORDER BY m.komoditas = 'pisang', m.mulai").fetchall()


def hari_ke(mulai):
    try:
        return max(0, (date.today() - date.fromisoformat(mulai)).days + 1)
    except (TypeError, ValueError):
        return 0


def musim_ada(mid, aktif_saja=False):
    if mid is None:
        return False
    sql = "SELECT 1 FROM musim WHERE id=?" + (" AND selesai IS NULL" if aktif_saja else "")
    return conn().execute(sql, (mid,)).fetchone() is not None


app.jinja_env.globals.update(hari_ke=hari_ke)


# ---------------------------------------------------------------- akses
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET" and pengguna():
        return redirect(url_for("beranda"))
    if request.method == "POST":
        u = conn().execute("SELECT * FROM pengguna WHERE username=?", (request.form.get("username", "").strip(),)).fetchone()
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            session.clear()
            session["uid"] = u["id"]
            csrf_token()
            return redirect(url_for("beranda" if u["peran"] == "pemilik" else "kelola_pengguna"))
        flash("Nama pengguna atau kata sandi salah.", "galat")
    return render_template("login.html")


@app.route("/keluar")
def keluar():
    session.clear()
    return redirect(url_for("login"))


# ---------------------------------------------------------------- bantuan tampilan
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN_PENDEK = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BULAN_PANJANG = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


@app.template_filter("tgl_hari")
def tgl_hari(s):
    """Judul kelompok riwayat: Hari ini / Kemarin / Rabu, 16 Des."""
    try:
        d = date.fromisoformat(s)
    except (TypeError, ValueError):
        return s or "–"
    selisih = (date.today() - d).days
    if selisih == 0:
        return "Hari ini"
    if selisih == 1:
        return "Kemarin"
    return f"{HARI[d.weekday()]}, {d.day} {BULAN_PENDEK[d.month - 1]}" + ("" if d.year == date.today().year else f" {d.year}")


def tanggal_panjang(d):
    return f"{HARI[d.weekday()]}, {d.day} {BULAN_PANJANG[d.month - 1]} {d.year}"


def salam():
    from datetime import datetime
    jam = datetime.now().hour
    return "Selamat pagi" if jam < 11 else "Selamat siang" if jam < 15 else "Selamat sore" if jam < 18 else "Selamat malam"


def pilih_tanaman(nilai):
    return nilai if nilai in KOMODITAS else None


def musim_kini(c, komoditas):
    """Musim yang ditampilkan untuk satu tanaman: yang sedang berjalan, atau yang terakhir."""
    return c.execute("SELECT * FROM musim WHERE komoditas=? ORDER BY (selesai IS NULL) DESC, mulai DESC LIMIT 1",
                     (komoditas,)).fetchone()


def mutasi(c, komoditas=None, batas=None):
    """Riwayat seperti mutasi rekening: uang keluar (−), hasil dijual (+), dan panen (kg)."""
    sql = """SELECT * FROM (
        SELECT 'biaya' AS jenis, b.id, b.tanggal, b.jenis AS judul, -b.jumlah AS nilai, m.komoditas, NULL AS kg, b.sifat AS ket, b.diubah
          FROM biaya b LEFT JOIN musim m ON m.id=b.musim_id
        UNION ALL SELECT 'jual', j.id, j.tanggal, 'Jual ' || m.komoditas, j.kg*j.harga_per_kg, m.komoditas, j.kg, j.pengepul, j.diubah
          FROM penjualan j JOIN musim m ON m.id=j.musim_id
        UNION ALL SELECT 'panen', p.id, p.tanggal, 'Panen ' || m.komoditas, 0, m.komoditas, p.kg, NULL, p.diubah
          FROM panen p JOIN musim m ON m.id=p.musim_id)"""
    args = []
    if komoditas:
        sql += " WHERE komoditas=?"
        args.append(komoditas)
    sql += " ORDER BY tanggal DESC, id DESC"
    if batas:
        sql += f" LIMIT {int(batas)}"
    return c.execute(sql, args).fetchall()


# ---------------------------------------------------------------- beranda
@app.route("/")
@perlu_login()
def beranda():
    if g.user["peran"] != "pemilik":
        return redirect(url_for("kelola_pengguna"))
    c = conn()
    t = pilih_tanaman(request.args.get("t"))
    ring = {}
    for k in KOMODITAS:
        m = musim_kini(c, k)
        if m:
            ring[k] = hitung.ringkasan(c, m["id"])
    dipilih = [ring[t]] if t and t in ring else ([] if t else list(ring.values()))
    saldo = {"untung": sum(r["pendapatan"] for r in dipilih), "masuk": sum(r["TR"] for r in dipilih),
             "modal": sum(r["TC"] for r in dipilih)}
    hari_ini = date.today().isoformat()
    k_harga = t or "padi"
    h = hitung.harga_terakhir(c, k_harga)
    harga_hari_ini = h["sekarang"] if h["sekarang"] and h["sekarang"]["tanggal"] == hari_ini else None
    naik = (h["sekarang"]["harga_per_kg"] - h["kemarin"]["harga_per_kg"]) if (h["sekarang"] and h["kemarin"]) else None
    mulai = [("Buka musim tanam", "padi atau jagung yang sedang ditanam", url_for("kelola_musim"), bool(musim_aktif())),
             ("Catat uang keluar pertama", "misalnya beli benih atau pupuk", url_for("catat"),
              c.execute("SELECT 1 FROM biaya LIMIT 1").fetchone() is not None),
             ("Isi harga dari pengepul", "supaya kelihatan untung atau rugi", url_for("harga"),
              c.execute("SELECT 1 FROM harga_harian LIMIT 1").fetchone() is not None)]
    nama = g.user["nama"].split(" (")[0]
    return render_template("beranda.html", t=t, saldo=saldo, ring=ring, h=h, harga_hari_ini=harga_hari_ini, naik=naik,
                           k_harga=k_harga, riwayat=mutasi(c, t, 5), mulai=None if all(x[3] for x in mulai) else mulai,
                           salam=salam(), nama=nama, inisial="".join(w[0] for w in nama.split()[:2]).upper(),
                           tanggal=tanggal_panjang(date.today()))


# ---------------------------------------------------------------- pencatatan
def _wajib(form, *nama):
    return [n for n in nama if not form.get(n, "").strip()]


def num(s):
    """Baca angka gaya Indonesia: '1.200' -> 1200, '2,5' -> 2.5. Tidak valid -> 0."""
    try:
        return float((s or "").strip().replace(".", "").replace(",", "."))
    except ValueError:
        return 0.0


def sifat_dari_jenis(jenis):
    """Tenaga keluarga tidak dibayar dengan uang (biaya diperhitungkan); jenis lain dibayar tunai."""
    return "diperhitungkan" if jenis == "Tenaga keluarga" else "tunai"


@app.route("/catat/menu")
@perlu_login("pemilik")
def catat_menu():
    return render_template("catat_menu.html", t=pilih_tanaman(request.args.get("t")))


def _musim_pilihan(c):
    """Musim untuk dipilih saat catat panen/jual: yang berjalan dulu, lalu yang sudah selesai."""
    return c.execute("SELECT * FROM musim ORDER BY selesai IS NULL DESC, komoditas = 'pisang', mulai DESC").fetchall()


def _harga_prefill(c):
    """Harga terakhir per tanaman, untuk mengisi otomatis harga jual."""
    return {k: (hitung.harga_terakhir(c, k)["sekarang"] or {"harga_per_kg": 0})["harga_per_kg"] for k in KOMODITAS}


@app.route("/catat", methods=["GET", "POST"])
@perlu_login("pemilik")
def catat():
    c = conn()
    if request.method == "POST":
        f = request.form
        kurang = _wajib(f, "tanggal", "jenis", "jumlah", "tujuan")
        jumlah = num(f.get("jumlah"))
        sifat = f.get("sifat") or sifat_dari_jenis(f.get("jenis"))
        musim_id = None if f.get("tujuan") == "bersama" else ke_int(f.get("tujuan"))
        tujuan_ok = f.get("tujuan") == "bersama" or musim_ada(musim_id, aktif_saja=True)
        if kurang or jumlah <= 0:
            flash("Data belum lengkap. Isi tanaman, untuk apa, jumlah, dan tanggal.", "galat")
        elif not tanggal_valid(f["tanggal"]) or sifat not in ("tunai", "diperhitungkan") or not tujuan_ok:
            flash("Data tidak valid. Periksa tanggal, jenis, dan tanamannya.", "galat")
        else:
            cur = c.execute("INSERT INTO biaya (tanggal,jenis,jumlah,sifat,musim_id,keterangan,dicatat_oleh) VALUES (?,?,?,?,?,?,?)",
                            (f["tanggal"], f["jenis"], jumlah, sifat, musim_id, f.get("keterangan"), g.user["id"]))
            c.commit()
            flash(f"Tersimpan: {f['jenis']} {rp(jumlah)}", "sukses")
            return redirect(url_for("tersimpan", jenis="biaya", cid=cur.lastrowid))
    aktif = musim_aktif()
    t = pilih_tanaman(request.args.get("t"))
    awal = next((m["id"] for m in aktif if m["komoditas"] == t), aktif[0]["id"] if aktif else "bersama")
    isi = request.form if request.method == "POST" else {"tujuan": str(awal)}
    return render_template("catat.html", musim=aktif, ubin=UBIN_BIAYA, hari_ini=date.today().isoformat(), isi=isi)


@app.route("/catat/panen", methods=["GET", "POST"])
@perlu_login("pemilik")
def catat_panen():
    """Panen & Jual: catat hasil panen, dan bila langsung dijual, uang masuknya sekaligus."""
    c = conn()
    if request.method == "POST":
        f = request.form
        dijual = f.get("dijual") == "ya"
        if _wajib(f, "tanggal", "musim_id", "kg") or num(f.get("kg")) <= 0 or (dijual and num(f.get("harga")) <= 0):
            flash("Data belum lengkap. Isi tanaman, berapa kilo, dan harga bila dijual.", "galat")
        elif not tanggal_valid(f["tanggal"]) or not musim_ada(ke_int(f["musim_id"])):
            flash("Data tidak valid. Periksa tanggal dan musim.", "galat")
        else:
            mid, kg = ke_int(f["musim_id"]), num(f["kg"])
            cur = c.execute("INSERT INTO panen (musim_id,tanggal,kg,dicatat_oleh) VALUES (?,?,?,?)", (mid, f["tanggal"], kg, g.user["id"]))
            jenis, cid = "panen", cur.lastrowid
            pesan = f"Tersimpan: panen {angka(kg)} kg"
            if dijual:
                cur = c.execute("INSERT INTO penjualan (musim_id,tanggal,kg,harga_per_kg,pengepul,dicatat_oleh) VALUES (?,?,?,?,?,?)",
                                (mid, f["tanggal"], kg, num(f["harga"]), f.get("pengepul"), g.user["id"]))
                jenis, cid = "jual", cur.lastrowid
                pesan += f", dijual {rp(kg * num(f['harga']))}"
            c.commit()
            flash(pesan, "sukses")
            return redirect(url_for("tersimpan", jenis=jenis, cid=cid))
    return render_template("catat_panen.html", musim=_musim_pilihan(c), harga=_harga_prefill(c), hari_ini=date.today().isoformat(),
                           isi=request.form if request.method == "POST" else {})


@app.route("/catat/jual", methods=["GET", "POST"])
@perlu_login("pemilik")
def catat_jual():
    """Menjual hasil panen yang sudah dicatat sebelumnya."""
    c = conn()
    if request.method == "POST":
        f = request.form
        if _wajib(f, "tanggal", "musim_id", "kg", "harga") or num(f.get("kg")) <= 0 or num(f.get("harga")) <= 0:
            flash("Data belum lengkap. Isi tanaman, berapa kilo, dan harga per kg.", "galat")
        elif not tanggal_valid(f["tanggal"]) or not musim_ada(ke_int(f["musim_id"])):
            flash("Data tidak valid. Periksa tanggal dan musim.", "galat")
        else:
            cur = c.execute("INSERT INTO penjualan (musim_id,tanggal,kg,harga_per_kg,pengepul,dicatat_oleh) VALUES (?,?,?,?,?,?)",
                            (ke_int(f["musim_id"]), f["tanggal"], num(f["kg"]), num(f["harga"]), f.get("pengepul"), g.user["id"]))
            c.commit()
            flash(f"Tersimpan: penjualan {angka(num(f['kg']))} kg", "sukses")
            return redirect(url_for("tersimpan", jenis="jual", cid=cur.lastrowid))
    return render_template("catat_jual.html", musim=_musim_pilihan(c), harga=_harga_prefill(c), hari_ini=date.today().isoformat(),
                           isi=request.form if request.method == "POST" else {})


@app.route("/catat/tersimpan/<jenis>/<int:cid>")
@perlu_login("pemilik")
def tersimpan(jenis, cid):
    """Bukti tersimpan seperti struk, lengkap dengan modal terbaru tanaman itu."""
    if jenis not in ("biaya", "panen", "jual"):
        abort(404)
    c = conn()
    b = _ambil_catatan(jenis, cid)
    m = c.execute("SELECT * FROM musim WHERE id=?", (b["musim_id"],)).fetchone() if b["musim_id"] else None
    r = hitung.ringkasan(c, m["id"]) if m else None
    hari_ini = date.today().isoformat()
    lengkap = (c.execute("SELECT 1 FROM harga_harian WHERE tanggal=?", (hari_ini,)).fetchone() is not None)
    return render_template("tersimpan.html", jenis=jenis, b=b, m=m, r=r, harga_lengkap=lengkap)


# ---------------------------------------------------------------- riwayat, ubah, hapus
JENIS_CATATAN = {
    "biaya": ("Uang keluar", "biaya"), "panen": ("Hasil panen", "panen"),
    "jual": ("Hasil dijual", "penjualan"), "harga": ("Harga pengepul", "harga_harian"),
}


def _ambil_catatan(jenis, cid):
    if jenis not in JENIS_CATATAN:
        abort(404)
    baris = conn().execute(f"SELECT * FROM {JENIS_CATATAN[jenis][1]} WHERE id=?", (cid,)).fetchone()
    if baris is None:
        abort(404)
    return baris


def _ringkas(jenis, b):
    """Satu kalimat pendek untuk pertanyaan konfirmasi hapus."""
    if jenis == "biaya":
        return f"{b['jenis']} {rp(b['jumlah'])}, {tgl(b['tanggal'])}"
    if jenis == "panen":
        return f"Panen {angka(b['kg'])} kg, {tgl(b['tanggal'])}"
    if jenis == "jual":
        return f"Dijual {angka(b['kg'])} kg x {rp(b['harga_per_kg'])}, {tgl(b['tanggal'])}"
    return f"Harga {b['komoditas']} {rp(b['harga_per_kg'])} per kg, {tgl(b['tanggal'])}"


app.jinja_env.globals.update(ringkas=_ringkas)


@app.route("/catatan")
@perlu_login("pemilik")
def catatan():
    t = pilih_tanaman(request.args.get("t"))
    return render_template("catatan.html", t=t, data=mutasi(conn(), t, 300))


def _baca_ubahan(jenis, f, lama):
    """Periksa isian layar Ubah. Mengembalikan (kolom->nilai, pesan galat)."""
    if not tanggal_valid(f.get("tanggal", "")):
        return None, "Tanggal tidak valid."
    if jenis == "biaya":
        jumlah = num(f.get("jumlah"))
        sifat = f.get("sifat") or sifat_dari_jenis(f.get("jenis"))
        musim_id = None if f.get("tujuan") == "bersama" else ke_int(f.get("tujuan"))
        tujuan_ok = f.get("tujuan") == "bersama" or musim_ada(musim_id, aktif_saja=musim_id != lama["musim_id"])
        if jumlah <= 0 or f.get("jenis") not in JENIS_BIAYA or sifat not in ("tunai", "diperhitungkan") or not tujuan_ok:
            return None, "Data tidak valid. Periksa jumlah, jenis, dan tanamannya."
        return {"tanggal": f["tanggal"], "jenis": f["jenis"], "jumlah": jumlah, "sifat": sifat,
                "musim_id": musim_id, "keterangan": f.get("keterangan")}, None
    if jenis == "panen":
        if num(f.get("kg")) <= 0 or not musim_ada(ke_int(f.get("musim_id"))):
            return None, "Data tidak valid. Periksa jumlah kilo dan musimnya."
        return {"tanggal": f["tanggal"], "musim_id": ke_int(f["musim_id"]), "kg": num(f["kg"])}, None
    if jenis == "jual":
        if num(f.get("kg")) <= 0 or num(f.get("harga")) <= 0 or not musim_ada(ke_int(f.get("musim_id"))):
            return None, "Data tidak valid. Periksa jumlah kilo, harga, dan musimnya."
        return {"tanggal": f["tanggal"], "musim_id": ke_int(f["musim_id"]), "kg": num(f["kg"]),
                "harga_per_kg": num(f["harga"]), "pengepul": f.get("pengepul")}, None
    if f.get("komoditas") not in KOMODITAS or num(f.get("harga")) <= 0:
        return None, "Data tidak valid. Periksa tanaman dan harganya."
    return {"tanggal": f["tanggal"], "komoditas": f["komoditas"], "harga_per_kg": num(f["harga"])}, None


def _kembali_ke(jenis):
    return url_for("harga") if jenis == "harga" else url_for("catatan")


@app.route("/catatan/<jenis>/<int:cid>/ubah", methods=["GET", "POST"])
@perlu_login("pemilik")
def ubah_catatan(jenis, cid):
    c = conn()
    lama = _ambil_catatan(jenis, cid)
    tabel = JENIS_CATATAN[jenis][1]
    if request.method == "POST":
        nilai, galat = _baca_ubahan(jenis, request.form, lama)
        if galat:
            flash(galat, "galat")
        else:
            nilai["diubah"] = date.today().isoformat()
            kolom = ", ".join(f"{k}=?" for k in nilai)
            try:
                c.execute(f"UPDATE {tabel} SET {kolom} WHERE id=?", (*nilai.values(), cid))
                c.commit()
            except sqlite3.IntegrityError:
                flash("Harga untuk tanggal dan tanaman itu sudah ada. Ubah yang itu saja.", "galat")
            else:
                flash("Perubahan tersimpan.", "sukses")
                return redirect(_kembali_ke(jenis))
    if request.method == "POST":
        isi = request.form
    else:
        isi = {k: ("" if lama[k] is None else lama[k]) for k in lama.keys()}
        isi["harga"] = isi.get("harga_per_kg", "")
        isi["tujuan"] = "bersama" if jenis == "biaya" and lama["musim_id"] is None else lama["musim_id"] if jenis == "biaya" else ""
        isi["musim_id"] = lama["musim_id"] if jenis != "biaya" else ""
    return render_template("ubah_catatan.html", jenis=jenis, judul=JENIS_CATATAN[jenis][0], b=lama, isi=isi,
                           musim=_musim_pilihan(c), ubin=UBIN_BIAYA, komoditas=KOMODITAS, kembali=_kembali_ke(jenis))


@app.route("/catatan/<jenis>/<int:cid>/hapus", methods=["POST"])
@perlu_login("pemilik")
def hapus_catatan(jenis, cid):
    _ambil_catatan(jenis, cid)
    c = conn()
    c.execute(f"DELETE FROM {JENIS_CATATAN[jenis][1]} WHERE id=?", (cid,))
    c.commit()
    flash("Catatan dihapus.", "sukses")
    return redirect(_kembali_ke(jenis))


# ---------------------------------------------------------------- harga harian
@app.route("/harga", methods=["GET", "POST"])
@perlu_login("pemilik")
def harga():
    c = conn()
    if request.method == "POST":
        tgl_ = request.form.get("tanggal") or date.today().isoformat()
        if not tanggal_valid(tgl_):
            flash("Tanggal tidak valid.", "galat")
            return redirect(url_for("harga"))
        n = 0
        for k in KOMODITAS:
            v = num(request.form.get(k))
            if v > 0:
                c.execute("INSERT INTO harga_harian (tanggal,komoditas,harga_per_kg) VALUES (?,?,?) "
                          "ON CONFLICT(tanggal,komoditas) DO UPDATE SET harga_per_kg=excluded.harga_per_kg", (tgl_, k, v))
                n += 1
        c.commit()
        flash("Harga tersimpan." if n else "Belum ada harga yang diisi.", "sukses" if n else "galat")
        return redirect(url_for("harga"))
    data = [hitung.harga_terakhir(c, k) for k in KOMODITAS]
    riwayat = c.execute("SELECT * FROM harga_harian ORDER BY tanggal DESC, komoditas LIMIT 21").fetchall()
    return render_template("harga.html", data=data, riwayat=riwayat, hari_ini=date.today().isoformat())


# ---------------------------------------------------------------- laporan
@app.route("/laporan")
@perlu_login("pemilik")
def laporan():
    c = conn()
    semua = c.execute("SELECT * FROM musim ORDER BY mulai DESC").fetchall()
    if not semua:
        return render_template("laporan.html", r=None, semua=[], k=None, ada={})
    ada = {k: [m for m in semua if m["komoditas"] == k] for k in KOMODITAS}
    pilih = request.args.get("musim", type=int)
    if pilih:
        m = next((x for x in semua if x["id"] == pilih), None)
        if m is None:
            abort(404)
        k = m["komoditas"]
    else:
        k = pilih_tanaman(request.args.get("k")) or next(x for x in KOMODITAS if ada[x])
        daftar = ada[k]
        if not daftar:
            return render_template("laporan.html", r=None, semua=semua, k=k, ada=ada)
        m = next((x for x in daftar if x["selesai"]), daftar[0])
    r = hitung.ringkasan(c, m["id"])
    pakai = c.execute("SELECT jenis, SUM(jumlah) jml FROM biaya WHERE musim_id=? GROUP BY jenis ORDER BY jml DESC", (m["id"],)).fetchall()
    komposisi = [(x["jenis"], x["jml"]) for x in pakai] + ([("Bagian pajak dan biaya bersama", r["bersama"])] if r["bersama"] else [])
    from urllib.parse import quote
    hasil = ("Untung" if r["pendapatan"] >= 0 else "Rugi") + " " + rp(abs(r["pendapatan"]))
    teks = (f"Laporan Catat Tuai\n{k.capitalize()} · musim {tgl(m['mulai'])} – {tgl(m['selesai']) if m['selesai'] else 'berjalan'}\n"
            f"Uang masuk: {rp(r['TR'])}\nModal: {rp(r['TC'])}\nModal per kilo: {rp(r['hpp'])}\n{hasil}")
    return render_template("laporan.html", r=r, semua=semua, k=k, ada=ada, komposisi=komposisi, wa="https://wa.me/?text=" + quote(teks))


# ---------------------------------------------------------------- pengelolaan (pemilik)
@app.route("/akun")
@perlu_login()
def akun():
    return render_template("akun.html")


@app.route("/musim", methods=["GET", "POST"])
@perlu_login("pemilik")
def kelola_musim():
    c = conn()
    if request.method == "POST":
        f = request.form
        if f.get("aksi") == "tutup":
            m = c.execute("SELECT * FROM musim WHERE id=? AND selesai IS NULL", (ke_int(f.get("id")),)).fetchone()
            selesai = f.get("selesai") or date.today().isoformat()
            if m is None or not tanggal_valid(selesai):
                flash("Musim tidak ditemukan atau sudah ditutup.", "galat")
            elif selesai < m["mulai"]:
                flash("Tanggal selesai tidak boleh sebelum tanggal mulai.", "galat")
            else:
                c.execute("UPDATE musim SET selesai=? WHERE id=?", (selesai, m["id"]))
                flash("Musim ditutup.", "sukses")
        elif _wajib(f, "komoditas", "petak_id", "mulai", "lama_bulan") or num(f.get("lama_bulan")) <= 0:
            flash("Data musim belum lengkap.", "galat")
        elif (f["komoditas"] not in KOMODITAS or not tanggal_valid(f["mulai"])
              or not c.execute("SELECT 1 FROM petak WHERE id=?", (ke_int(f["petak_id"]),)).fetchone()):
            flash("Data musim tidak valid. Periksa komoditas, petak, dan tanggal mulai.", "galat")
        else:
            c.execute("INSERT INTO musim (komoditas,petak_id,mulai,lama_bulan,target_kg) VALUES (?,?,?,?,?)",
                      (f["komoditas"], ke_int(f["petak_id"]), f["mulai"], num(f["lama_bulan"]), num(f.get("target_kg")) or None))
            flash("Musim baru dibuka.", "sukses")
        c.commit()
        return redirect(url_for("kelola_musim"))
    daftar = c.execute("SELECT m.*, p.nama petak FROM musim m JOIN petak p ON p.id=m.petak_id ORDER BY m.mulai DESC").fetchall()
    petak = c.execute("SELECT * FROM petak").fetchall()
    return render_template("musim.html", daftar=daftar, petak=petak, hari_ini=date.today().isoformat())


@app.route("/petak", methods=["GET", "POST"])
@perlu_login("admin")
def kelola_petak():
    c = conn()
    if request.method == "POST":
        for p in c.execute("SELECT id FROM petak").fetchall():
            v = num(request.form.get(f"luas_{p['id']}"))
            if v > 0:
                c.execute("UPDATE petak SET luas_m2=? WHERE id=?", (v, p["id"]))
        c.commit()
        flash("Luas petak tersimpan.", "sukses")
        return redirect(url_for("kelola_petak"))
    return render_template("petak.html", petak=c.execute("SELECT * FROM petak").fetchall())


@app.route("/pengguna", methods=["GET", "POST"])
@perlu_login("admin")
def kelola_pengguna():
    c = conn()
    if request.method == "POST":
        f = request.form
        if f.get("aksi") == "hapus":
            uid = ke_int(f.get("id"))
            target = c.execute("SELECT * FROM pengguna WHERE id=?", (uid,)).fetchone() if uid is not None else None
            if uid == g.user["id"]:
                flash("Akun sendiri tidak bisa dihapus.", "galat")
            elif target is None:
                flash("Pengguna tidak ditemukan.", "galat")
            elif target["peran"] == "pemilik" and c.execute("SELECT COUNT(*) FROM pengguna WHERE peran='pemilik'").fetchone()[0] <= 1:
                flash("Minimal harus ada satu akun Pemilik Kebun.", "galat")
            else:
                # catatan yang pernah dibuat tetap disimpan; hanya nama pencatatnya dikosongkan
                for tabel in ("biaya", "panen", "penjualan"):
                    c.execute(f"UPDATE {tabel} SET dicatat_oleh=NULL WHERE dicatat_oleh=?", (uid,))
                c.execute("DELETE FROM pengguna WHERE id=?", (uid,))
                flash("Pengguna dihapus.", "sukses")
        elif _wajib(f, "username", "nama", "password"):
            flash("Isi nama, nama pengguna, dan kata sandi.", "galat")
        elif c.execute("SELECT 1 FROM pengguna WHERE username=?", (f["username"].strip(),)).fetchone():
            flash("Nama pengguna sudah dipakai.", "galat")
        else:
            c.execute("INSERT INTO pengguna (username,nama,password_hash,peran) VALUES (?,?,?,'pemilik')",
                      (f["username"].strip(), f["nama"].strip(), generate_password_hash(f["password"])))
            flash("Akun Pemilik Kebun baru ditambahkan.", "sukses")
        c.commit()
        return redirect(url_for("kelola_pengguna"))
    return render_template("pengguna.html", daftar=c.execute("SELECT * FROM pengguna ORDER BY peran, nama").fetchall())


@app.errorhandler(403)
def dilarang(_):
    return render_template("pesan.html", judul="Tidak ada akses", isi="Halaman ini tidak tersedia untuk akun Anda."), 403


@app.errorhandler(400)
def permintaan_salah(_):
    return render_template("pesan.html", judul="Permintaan tidak valid",
                           isi="Formulir kedaluwarsa atau tidak sah. Muat ulang halaman lalu coba lagi."), 400


with app.app_context():
    _c = db.connect()
    db.init(_c)
    _c.close()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=os.environ.get("SIM_DEBUG") == "1")
