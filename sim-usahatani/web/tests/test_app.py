"""Tes rumus (BAB II) dan alur utama (activity diagram BAB IV).

Jalankan dari folder web/:  python -m pytest -q
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture()
def klien(tmp_path, monkeypatch):
    monkeypatch.setenv("SIM_DB", str(tmp_path / "uji.db"))
    import importlib
    import db
    importlib.reload(db)
    import app as aplikasi
    importlib.reload(aplikasi)
    aplikasi.app.config["TESTING"] = True
    with aplikasi.app.test_client() as c:
        yield c


def token(c):
    c.get("/login")
    with c.session_transaction() as s:
        return s["csrf"]


def kirim(c, path, data, **kw):
    return c.post(path, data=dict(data, csrf=token(c)), **kw)


def masuk(c, user="bapak"):
    return kirim(c, "/login", {"username": user, "password": "tani123"}, follow_redirects=True)


# ---- rumus
def test_alokasi_bersama_rumus_2_8():
    import hitung
    # contoh panduan presentasi: B=600.000, petak 1.800/2.000 m², padi 4 dari 7 bulan
    assert round(hitung.alokasi_bersama(600000, 1800, 2000, 4, 7)) == 308571
    assert round(hitung.alokasi_bersama(600000, 1800, 2000, 3, 7)) == 231429
    assert round(hitung.alokasi_bersama(600000, 200, 2000, 12, 12)) == 60000
    assert hitung.alokasi_bersama(600000, 1800, 2000, 4, 0) == 0


def test_ringkasan_musim_padi(klien):
    import db, hitung
    c = db.connect()
    r = hitung.ringkasan(c, 1)
    assert round(r["TR"]) == 8040000                 # (2.2) 1.200 kg × Rp6.700
    assert round(r["TC"]) == 6240000                 # (2.1)
    assert round(r["pendapatan"]) == 1800000         # (2.3)
    assert round(r["rc_total"], 2) == 1.29           # (2.4)
    assert round(r["hpp"]) == 5200                   # (2.5)
    assert round(r["bep_kg"]) == 931                 # (2.6)
    h = hitung.harga_terakhir(c, "padi", 1)
    assert round(h["margin"]) == 1600                # (2.7) 6.800 − 5.200


def test_biaya_bersama_terbagi_habis(klien):
    import db, hitung
    c = db.connect()
    total = sum(hitung.ringkasan(c, i)["bersama"] for i in (1, 2, 3))
    assert round(total) == 600000


# ---- alur
def test_login_gagal_dan_berhasil(klien):
    r = kirim(klien, "/login", {"username": "bapak", "password": "salah"}, follow_redirects=True)
    assert "salah" in r.get_data(as_text=True)
    r = masuk(klien)
    assert "musim ini" in r.get_data(as_text=True) and "Riwayat" in r.get_data(as_text=True)


def test_admin_tidak_bisa_buka_halaman_pemilik(klien):
    r = masuk(klien, "admin")
    assert "Kelola Pengguna" in r.get_data(as_text=True)      # admin mendarat di Kelola Pengguna
    for hal in ("/laporan", "/harga", "/catat", "/catat/menu", "/musim", "/"):
        r = klien.get(hal)
        assert r.status_code in (403, 302), hal
    assert klien.get("/laporan").status_code == 403
    assert klien.get("/pengguna").status_code == 200 and klien.get("/petak").status_code == 200


def test_pemilik_tidak_bisa_buka_halaman_admin(klien):
    masuk(klien, "bapak")
    assert klien.get("/pengguna").status_code == 403
    assert klien.get("/petak").status_code == 403
    assert klien.get("/musim").status_code == 200


def test_catat_biaya_validasi_dan_simpan(klien):
    masuk(klien, "bapak")
    r = kirim(klien, "/catat", {"tanggal": "2026-11-28", "jumlah": "", "sifat": "tunai", "tujuan": "2"}, follow_redirects=True)
    assert "belum lengkap" in r.get_data(as_text=True)
    r = kirim(klien, "/catat", {"tanggal": "2026-11-28", "jenis": "Pupuk", "jumlah": "250.000", "sifat": "tunai", "tujuan": "2"}, follow_redirects=True)
    assert "Tersimpan: Pupuk Rp250.000" in r.get_data(as_text=True)


def test_update_harga_dan_laporan(klien):
    masuk(klien)
    r = kirim(klien, "/harga", {"tanggal": "2026-11-28", "padi": "7.000"}, follow_redirects=True)
    t = r.get_data(as_text=True)
    assert "Harga tersimpan" in t and "Untung Rp1.800 setiap kg" in t
    t = klien.get("/laporan?musim=1").get_data(as_text=True)
    assert "Rp1.800.000" in t and "Layak" in t


# ---- regresi bug yang pernah ditemukan
INPUT_RUSAK = [
    ("/catat", {"tanggal": "2026-11-28", "jenis": "Pupuk", "jumlah": "1000", "sifat": "tunai", "tujuan": "abc"}),
    ("/catat", {"tanggal": "2026-11-28", "jenis": "Pupuk", "jumlah": "1000", "sifat": "tunai", "tujuan": "999"}),
    ("/catat", {"tanggal": "2026-11-28", "jenis": "Pupuk", "jumlah": "1000", "sifat": "gratis", "tujuan": "2"}),
    ("/catat", {"tanggal": "2026-11-28", "jenis": "Pupuk", "jumlah": "1000", "sifat": "tunai", "tujuan": "1"}),  # musim sudah ditutup
    ("/catat", {"tanggal": "kemarin", "jenis": "Pupuk", "jumlah": "1000", "sifat": "tunai", "tujuan": "2"}),
    ("/catat/panen", {"tanggal": "2026-11-28", "musim_id": "x", "kg": "10"}),
    ("/catat/jual", {"tanggal": "2026-11-28", "musim_id": "77", "kg": "10", "harga": "5000"}),
    ("/musim", {"aksi": "tutup", "id": "zz"}),
    ("/musim", {"aksi": "tutup", "id": "2", "selesai": "2020-01-01"}),
    ("/musim", {"komoditas": "kopi", "petak_id": "1", "mulai": "2026-12-01", "lama_bulan": "3"}),
    ("/musim", {"komoditas": "padi", "petak_id": "9", "mulai": "2026-12-01", "lama_bulan": "3"}),
    ("/musim", {"komoditas": "padi", "petak_id": "1", "mulai": "besok", "lama_bulan": "3"}),
    ("/pengguna", {"aksi": "hapus", "id": "q"}),
    ("/harga", {"tanggal": "xx", "padi": "7000"}),
]


@pytest.mark.parametrize("path,data", INPUT_RUSAK)
def test_input_rusak_ditolak_tanpa_error(klien, path, data):
    import db
    masuk(klien, "admin" if path == "/pengguna" else "bapak")
    c = db.connect()
    sebelum = [c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("biaya", "panen", "penjualan", "musim", "harga_harian")]
    r = kirim(klien, path, data, follow_redirects=True)
    assert r.status_code == 200
    assert "tidak valid" in r.get_data(as_text=True) or "tidak ditemukan" in r.get_data(as_text=True) or "tidak boleh" in r.get_data(as_text=True)
    sesudah = [c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("biaya", "panen", "penjualan", "musim", "harga_harian")]
    assert sebelum == sesudah                       # tidak ada data rusak yang tersimpan
    halaman = ("/pengguna", "/petak", "/akun") if path == "/pengguna" else ("/", "/catat", "/harga", "/laporan", "/musim")
    for hal in halaman:
        assert klien.get(hal).status_code == 200


SKEMA_LAMA = """
CREATE TABLE pengguna (id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, nama TEXT NOT NULL,
  password_hash TEXT NOT NULL, peran TEXT NOT NULL CHECK (peran IN ('pemilik','pencatat')));
CREATE TABLE petak (id INTEGER PRIMARY KEY, nama TEXT NOT NULL, luas_m2 REAL NOT NULL);
CREATE TABLE musim (id INTEGER PRIMARY KEY, komoditas TEXT NOT NULL, petak_id INTEGER NOT NULL REFERENCES petak(id),
  mulai TEXT NOT NULL, selesai TEXT, lama_bulan REAL NOT NULL, target_kg REAL);
CREATE TABLE biaya (id INTEGER PRIMARY KEY, tanggal TEXT NOT NULL, jenis TEXT NOT NULL, jumlah REAL NOT NULL,
  sifat TEXT NOT NULL, musim_id INTEGER REFERENCES musim(id), keterangan TEXT, dicatat_oleh INTEGER REFERENCES pengguna(id));
CREATE TABLE panen (id INTEGER PRIMARY KEY, musim_id INTEGER NOT NULL REFERENCES musim(id), tanggal TEXT NOT NULL,
  kg REAL NOT NULL, dicatat_oleh INTEGER REFERENCES pengguna(id));
CREATE TABLE penjualan (id INTEGER PRIMARY KEY, musim_id INTEGER NOT NULL REFERENCES musim(id), tanggal TEXT NOT NULL,
  kg REAL NOT NULL, harga_per_kg REAL NOT NULL, pengepul TEXT, dicatat_oleh INTEGER REFERENCES pengguna(id));
CREATE TABLE harga_harian (id INTEGER PRIMARY KEY, tanggal TEXT NOT NULL, komoditas TEXT NOT NULL,
  harga_per_kg REAL NOT NULL, UNIQUE (tanggal, komoditas));
"""


def _db_lama(path, pemilik_contoh_ada=True):
    import sqlite3
    c = sqlite3.connect(path)
    c.executescript(SKEMA_LAMA)
    if pemilik_contoh_ada:
        c.execute("INSERT INTO pengguna VALUES (1,'bapak','Bapak','x','pemilik')")
    c.execute("INSERT INTO pengguna VALUES (2,'pencatat','Ibu','x','pencatat')")
    c.execute("INSERT INTO pengguna VALUES (3,'baru','Akun Baru','x','pemilik')")
    c.execute("INSERT INTO petak VALUES (1,'Petak utama',1800)")
    c.execute("INSERT INTO musim (id,komoditas,petak_id,mulai,lama_bulan) VALUES (1,'padi',1,'2026-06-01',4)")
    c.execute("INSERT INTO biaya (tanggal,jenis,jumlah,sifat,musim_id,dicatat_oleh) VALUES ('2026-06-02','Pupuk',5000,'tunai',1,NULL)")
    c.execute("INSERT INTO biaya (tanggal,jenis,jumlah,sifat,musim_id,dicatat_oleh) VALUES ('2026-06-03','Pajak lahan',700,'tunai',NULL,NULL)")
    c.execute("INSERT INTO harga_harian (tanggal,komoditas,harga_per_kg) VALUES ('2026-06-02','padi',6000)")
    c.commit(); c.close()


def test_migrasi_database_lama_dengan_peran_pencatat(tmp_path):
    """Database versi sebelumnya (peran 'pencatat', data belum dipisah per pemilik) tetap bisa dipakai."""
    import db
    path = str(tmp_path / "lama.db")
    _db_lama(path)
    k = db.connect(path)
    db.init(k, contoh=False)
    peran = {r["username"]: r["peran"] for r in k.execute("SELECT * FROM pengguna")}
    assert peran == {"bapak": "pemilik", "pencatat": "pemilik", "baru": "pemilik", "admin": "admin"}
    assert k.execute("SELECT COUNT(*) FROM biaya").fetchone()[0] == 2
    # data lama jatuh ke akun contoh (id 1), bukan ke akun lain
    assert {r[0] for r in k.execute("SELECT pemilik_id FROM biaya")} == {1}
    assert k.execute("SELECT pemilik_id FROM petak").fetchone()[0] == 1
    assert k.execute("SELECT pemilik_id FROM harga_harian").fetchone()[0] == 1
    assert k.execute("PRAGMA foreign_key_check").fetchall() == []
    db.init(k, contoh=False)  # dijalankan dua kali: aman


def test_migrasi_tanpa_akun_contoh_tidak_mengalihkan_data(tmp_path):
    """Bila akun contoh sudah dihapus, data lamanya tidak boleh muncul di akun lain."""
    import db
    path = str(tmp_path / "lama.db")
    _db_lama(path, pemilik_contoh_ada=False)
    k = db.connect(path)
    db.init(k, contoh=False)
    assert k.execute("SELECT COUNT(*) FROM biaya WHERE pemilik_id IS NOT NULL").fetchone()[0] == 0
    assert k.execute("SELECT COUNT(*) FROM petak WHERE pemilik_id IS NOT NULL").fetchone()[0] == 0
    assert k.execute("SELECT COUNT(*) FROM harga_harian WHERE pemilik_id IS NOT NULL").fetchone()[0] == 0


def _akun_baru(klien, username="ibu", luas=None):
    masuk(klien, "admin")
    data = {"nama": "Ibu Sari", "username": username, "password": "rahasia1"}
    if luas:
        data["luas"] = luas
    r = kirim(klien, "/pengguna", data, follow_redirects=True)
    assert "Akun Pemilik Kebun baru ditambahkan" in r.get_data(as_text=True)
    klien.get("/keluar")
    kirim(klien, "/login", {"username": username, "password": "rahasia1"})


def test_akun_baru_mulai_dari_nol(klien):
    """Bug: akun baru dari Admin ikut melihat riwayat dan angka milik pemilik lain."""
    _akun_baru(klien)
    beranda = klien.get("/").get_data(as_text=True)
    assert "Rp8.040.000" not in beranda and "Pak Darto" not in beranda
    riwayat = klien.get("/catatan").get_data(as_text=True)
    assert 'class="m"' not in riwayat
    harga = klien.get("/harga").get_data(as_text=True)
    assert "Belum ada harga" in harga and "6.800" not in harga
    lap = klien.get("/laporan").get_data(as_text=True)
    assert "8.040.000" not in lap
    musim = klien.get("/musim").get_data(as_text=True)
    assert "Belum ada musim" in musim and "belum punya petak" in musim
    for hal in ("/", "/catat", "/catat/panen", "/catat/jual", "/catat/menu", "/laporan", "/harga", "/catatan", "/musim", "/akun"):
        assert klien.get(hal).status_code == 200, hal


def test_tidak_bisa_membuka_atau_mengubah_catatan_pemilik_lain(klien):
    _akun_baru(klien)
    for jenis in ("biaya", "panen", "jual", "harga"):
        assert klien.get(f"/catatan/{jenis}/1/ubah").status_code == 404, jenis
        assert kirim(klien, f"/catatan/{jenis}/1/hapus", {}).status_code == 404, jenis
    # tidak bisa mencatat ke musim atau petak milik pemilik lain
    r = kirim(klien, "/catat", {"tanggal": "2026-11-28", "jenis": "Pupuk", "jumlah": "1000", "tujuan": "2"}, follow_redirects=True)
    assert "Data tidak valid" in r.get_data(as_text=True)
    r = kirim(klien, "/catat/panen", {"tanggal": "2026-11-28", "musim_id": "1", "kg": "10"}, follow_redirects=True)
    assert "Data tidak valid" in r.get_data(as_text=True)
    r = kirim(klien, "/musim", {"komoditas": "padi", "petak_id": "1", "mulai": "2026-11-28", "lama_bulan": "4"}, follow_redirects=True)
    assert "tidak valid" in r.get_data(as_text=True)
    r = kirim(klien, "/musim", {"aksi": "tutup", "id": "2"}, follow_redirects=True)
    assert "tidak ditemukan" in r.get_data(as_text=True)


def test_akun_baru_dengan_lahan_bisa_mencatat_sendiri(klien):
    import db, hitung
    _akun_baru(klien, luas="1.000")
    c = db.connect()
    uid = c.execute("SELECT id FROM pengguna WHERE username='ibu'").fetchone()["id"]
    pid = c.execute("SELECT id FROM petak WHERE pemilik_id=?", (uid,)).fetchone()["id"]
    r = kirim(klien, "/musim", {"komoditas": "jagung", "petak_id": str(pid), "mulai": "2026-11-01", "lama_bulan": "3"},
              follow_redirects=True)
    assert "Musim baru dibuka" in r.get_data(as_text=True)
    mid = c.execute("SELECT id FROM musim WHERE petak_id=?", (pid,)).fetchone()["id"]
    kirim(klien, "/catat", {"tanggal": "2026-11-02", "jenis": "Benih", "jumlah": "300.000", "tujuan": str(mid)})
    kirim(klien, "/catat", {"tanggal": "2026-11-03", "jenis": "Pajak lahan", "jumlah": "100.000", "tujuan": "bersama"})
    kirim(klien, "/harga", {"tanggal": "2026-11-28", "jagung": "5.000"})
    data = klien.get("/catatan").get_data(as_text=True)
    assert data.count('class="m"') == 2
    r = hitung.ringkasan(c, mid)
    assert round(r["TC"]) == 400000  # biaya bersama hanya milik Ibu, seluruh lahannya 1 petak
    # harga Ibu tidak mengubah harga pemilik lain, dan sebaliknya
    assert hitung.harga_terakhir(c, "jagung", uid)["sekarang"]["harga_per_kg"] == 5000
    assert hitung.harga_terakhir(c, "jagung", 1)["sekarang"]["harga_per_kg"] == 5100
    # ringkasan pemilik contoh tidak berubah oleh biaya bersama milik Ibu
    assert round(hitung.ringkasan(c, 1)["TC"]) == 6240000


def test_hapus_pemilik_menghapus_semua_catatannya(klien):
    import db
    _akun_baru(klien, luas="500")
    c = db.connect()
    uid = c.execute("SELECT id FROM pengguna WHERE username='ibu'").fetchone()["id"]
    pid = c.execute("SELECT id FROM petak WHERE pemilik_id=?", (uid,)).fetchone()["id"]
    kirim(klien, "/musim", {"komoditas": "padi", "petak_id": str(pid), "mulai": "2026-11-01", "lama_bulan": "4"})
    mid = c.execute("SELECT id FROM musim WHERE petak_id=?", (pid,)).fetchone()["id"]
    kirim(klien, "/catat", {"tanggal": "2026-11-02", "jenis": "Pupuk", "jumlah": "1000", "tujuan": str(mid)})
    kirim(klien, "/catat/panen", {"tanggal": "2026-11-20", "musim_id": str(mid), "kg": "50", "dijual": "ya", "harga": "6000"})
    kirim(klien, "/harga", {"tanggal": "2026-11-28", "padi": "6.500"})
    klien.get("/keluar")
    masuk(klien, "admin")
    r = kirim(klien, "/pengguna", {"aksi": "hapus", "id": str(uid)}, follow_redirects=True)
    assert "semua catatannya dihapus" in r.get_data(as_text=True)
    for tabel in ("biaya", "harga_harian", "petak"):
        assert c.execute(f"SELECT COUNT(*) FROM {tabel} WHERE pemilik_id=?", (uid,)).fetchone()[0] == 0
    assert c.execute("SELECT COUNT(*) FROM musim WHERE id=?", (mid,)).fetchone()[0] == 0
    assert c.execute("SELECT COUNT(*) FROM panen WHERE musim_id=?", (mid,)).fetchone()[0] == 0
    # data pemilik contoh tetap utuh
    assert c.execute("SELECT COUNT(*) FROM biaya WHERE pemilik_id=1").fetchone()[0] == 18
    # akun baru dengan username sama mulai dari nol lagi
    klien.get("/keluar")
    _akun_baru(klien)
    assert 'class="m"' not in klien.get("/catatan").get_data(as_text=True)


def test_admin_menambah_petak_untuk_pemilik(klien):
    import db
    _akun_baru(klien)
    klien.get("/keluar")
    masuk(klien, "admin")
    c = db.connect()
    uid = c.execute("SELECT id FROM pengguna WHERE username='ibu'").fetchone()["id"]
    r = kirim(klien, "/petak", {"aksi": "tambah", "pemilik_id": str(uid), "nama": "Sawah timur", "luas": "1.200"}, follow_redirects=True)
    assert "Petak ditambahkan" in r.get_data(as_text=True) and "Sawah timur" in r.get_data(as_text=True)
    r = kirim(klien, "/petak", {"aksi": "tambah", "pemilik_id": str(uid), "nama": "Kosong", "luas": "0"}, follow_redirects=True)
    assert "lebih dari 0" in r.get_data(as_text=True)
    pid = c.execute("SELECT id FROM petak WHERE nama='Sawah timur'").fetchone()["id"]
    r = kirim(klien, "/petak", {f"luas_{pid}": "0"}, follow_redirects=True)
    assert "Belum diubah: Sawah timur" in r.get_data(as_text=True)
    r = kirim(klien, "/petak", {"aksi": "hapus", "id": "1"}, follow_redirects=True)
    assert "tidak bisa dihapus" in r.get_data(as_text=True)  # petak contoh sudah dipakai musim


def test_validasi_akun_baru(klien):
    masuk(klien, "admin")
    for data, pesan in [({"username": "a b"}, "tidak boleh memakai spasi"), ({"password": "123"}, "minimal 6"),
                        ({"username": "BAPAK"}, "sudah dipakai"), ({"luas": "0"}, "lebih dari 0")]:
        isi = dict({"nama": "Uji", "username": "uji", "password": "rahasia1"}, **data)
        assert pesan in kirim(klien, "/pengguna", isi, follow_redirects=True).get_data(as_text=True), pesan


def test_tanpa_token_csrf_ditolak(klien):
    masuk(klien)
    r = klien.post("/harga", data={"tanggal": "2026-11-28", "padi": "9000"})
    assert r.status_code == 400
    r = klien.post("/login", data={"username": "bapak", "password": "tani123"})
    assert r.status_code == 400


def test_tutup_musim_valid(klien):
    masuk(klien)
    r = kirim(klien, "/musim", {"aksi": "tutup", "id": "2", "selesai": "2026-11-28"}, follow_redirects=True)
    assert "Musim ditutup" in r.get_data(as_text=True)
    assert klien.get("/").status_code == 200


# ---- ubah / hapus catatan


def _id_terakhir(tabel):
    import db
    c = db.connect()
    return c.execute(f"SELECT MAX(id) FROM {tabel}").fetchone()[0]


def test_ubah_biaya_menghitung_ulang_dan_validasi(klien):
    masuk(klien, "bapak")
    kirim(klien, "/catat", {"tanggal": "2026-11-28", "jenis": "Pupuk", "jumlah": "250.000", "sifat": "tunai", "tujuan": "2"})
    bid = _id_terakhir("biaya")
    assert "250.000" in klien.get(f"/catatan/biaya/{bid}/ubah").get_data(as_text=True) or "250000" in klien.get(f"/catatan/biaya/{bid}/ubah").get_data(as_text=True)
    r = kirim(klien, f"/catatan/biaya/{bid}/ubah", {"tanggal": "2026-11-28", "jenis": "Pupuk", "jumlah": "0", "sifat": "tunai", "tujuan": "2"})
    assert "tidak valid" in r.get_data(as_text=True)
    kirim(klien, f"/catatan/biaya/{bid}/ubah", {"tanggal": "2026-11-29", "jenis": "Obat", "jumlah": "300.000", "sifat": "tunai", "tujuan": "2"})
    import db
    b = db.connect().execute("SELECT * FROM biaya WHERE id=?", (bid,)).fetchone()
    assert (b["jenis"], b["jumlah"], b["tanggal"]) == ("Obat", 300000, "2026-11-29") and b["diubah"]


def test_hapus_catatan_dan_hak_akses(klien):
    masuk(klien, "bapak")
    kirim(klien, "/catat/panen", {"tanggal": "2026-11-28", "musim_id": "2", "kg": "100"})
    pid = _id_terakhir("panen")
    assert "Panen jagung" in klien.get("/catatan").get_data(as_text=True)
    assert "Hapus catatan" in klien.get(f"/catatan/panen/{pid}/ubah").get_data(as_text=True)
    kirim(klien, f"/catatan/panen/{pid}/hapus", {})
    import db
    assert db.connect().execute("SELECT 1 FROM panen WHERE id=?", (pid,)).fetchone() is None
    assert kirim(klien, "/catatan/panen/99999/hapus", {}).status_code == 404
    masuk(klien, "admin")
    assert klien.get("/catatan").status_code == 403
    assert kirim(klien, f"/catatan/biaya/1/hapus", {}).status_code == 403


def test_ubah_harga_bentrok_tanggal_ditolak(klien):
    masuk(klien, "bapak")
    kirim(klien, "/harga", {"tanggal": "2026-12-01", "padi": "6.000"})
    kirim(klien, "/harga", {"tanggal": "2026-12-02", "padi": "6.100"})
    hid = _id_terakhir("harga_harian")
    r = kirim(klien, f"/catatan/harga/{hid}/ubah", {"tanggal": "2026-12-01", "komoditas": "padi", "harga": "6.200"})
    assert "sudah ada" in r.get_data(as_text=True)


def test_halaman_ubah_dan_hapus_harga_bisa_dibuka(klien):
    masuk(klien, "bapak")
    kirim(klien, "/harga", {"tanggal": "2026-12-05", "padi": "6.000"})
    hid = _id_terakhir("harga_harian")
    assert klien.get(f"/catatan/harga/{hid}/ubah").status_code == 200
    assert kirim(klien, f"/catatan/harga/{hid}/hapus", {}).status_code == 302
    import db
    assert db.connect().execute("SELECT 1 FROM harga_harian WHERE id=?", (hid,)).fetchone() is None


# ---- kemudahan pakai
def test_menu_pemilik_ringkas_dan_harga_lewat_catat(klien):
    t = masuk(klien).get_data(as_text=True)
    menu = t.split('aria-label="Menu bawah"')[1]
    assert "Harga" not in menu and "Catat" in menu and "Laporan" in menu
    assert "/harga" in klien.get("/catat/menu").get_data(as_text=True)


def test_laporan_bahasa_petani(klien):
    masuk(klien)
    t = klien.get("/laporan?musim=1").get_data(as_text=True)
    utama = t.split("Istilah untuk laporan ilmiah")[0]
    assert "Setiap <b>Rp100</b> modal kembali jadi <b>Rp129</b>" in utama
    assert "Rp1,29" not in t and "(π)" not in utama and "rumus 2.8" not in utama
    assert "1,29" in t.split("Istilah untuk laporan ilmiah")[1]   # istilah ilmiah tetap tersedia untuk dosen


def test_beranda_langkah_awal_untuk_pengguna_baru(klien):
    masuk(klien)
    assert "Mulai dari sini" not in klien.get("/").get_data(as_text=True)
    import db
    k = db.connect()
    k.execute("DELETE FROM biaya")
    k.commit()
    t = klien.get("/").get_data(as_text=True)
    assert "Mulai dari sini" in t and "Catat uang keluar pertama" in t


def test_musim_selesai_dipisah_saat_catat_panen(klien):
    masuk(klien)
    t = klien.get("/catat/panen").get_data(as_text=True)
    assert "Musim yang sudah selesai" in t
    assert t.index("musim sekarang") < t.index("Musim yang sudah selesai")


# ---- tampilan baru Catat Tuai (acuan-sinkron.md)
def test_panen_dan_jual_sekaligus(klien):
    import db
    masuk(klien)
    r = kirim(klien, "/catat/panen", {"tanggal": "2026-12-10", "musim_id": "2", "kg": "500", "dijual": "ya", "harga": "5.000", "pengepul": "Pak Karto"},
              follow_redirects=True)
    t = r.get_data(as_text=True)
    assert "Catatan tersimpan" in t and "+Rp2.500.000" in t
    c = db.connect()
    assert c.execute("SELECT COUNT(*) FROM panen WHERE kg=500").fetchone()[0] == 1
    assert c.execute("SELECT COUNT(*) FROM penjualan WHERE kg=500 AND harga_per_kg=5000").fetchone()[0] == 1
    r = kirim(klien, "/catat/panen", {"tanggal": "2026-12-10", "musim_id": "2", "kg": "300", "dijual": "ya", "harga": ""}, follow_redirects=True)
    assert "belum lengkap" in r.get_data(as_text=True)          # dijual tanpa harga ditolak


def test_tenaga_keluarga_otomatis_tidak_bayar_uang(klien):
    import db
    masuk(klien)
    r = kirim(klien, "/catat", {"tanggal": "2026-12-10", "jenis": "Tenaga keluarga", "jumlah": "100.000", "tujuan": "2"}, follow_redirects=True)
    t = r.get_data(as_text=True)
    assert "Catatan tersimpan" in t and "Modal jagung musim ini sekarang" in t
    b = db.connect().execute("SELECT sifat FROM biaya ORDER BY id DESC LIMIT 1").fetchone()
    assert b["sifat"] == "diperhitungkan"


def test_riwayat_seperti_mutasi_dan_filter_tanaman(klien):
    masuk(klien)
    t = klien.get("/catatan").get_data(as_text=True)
    assert "−Rp" in t and "+Rp" in t
    t = klien.get("/catatan?t=pisang").get_data(as_text=True)
    assert "Panen padi" not in t and "Jual padi" not in t


def test_laporan_per_tanaman_dan_kirim_wa(klien):
    masuk(klien)
    t = klien.get("/laporan?k=padi").get_data(as_text=True)
    assert "Rp1.800.000" in t and "https://wa.me/?text=" in t and "Unduh PDF" in t
    assert klien.get("/laporan?k=jagung").status_code == 200
    assert klien.get("/?t=jagung").status_code == 200


# ---- perbaikan hal yang ambigu
def test_angka_desimal_tidak_dibaca_puluhan():
    import app
    assert app.num("3.5") == 3.5 and app.num("2,5") == 2.5
    assert app.num("1.200") == 1200 and app.num("1.200.000") == 1200000


def test_lama_musim_tidak_masuk_akal_ditolak(klien):
    masuk(klien)
    r = kirim(klien, "/musim", {"komoditas": "padi", "petak_id": "1", "mulai": "2026-12-01", "lama_bulan": "35"}, follow_redirects=True)
    assert "paling lama 24 bulan" in r.get_data(as_text=True)
    r = kirim(klien, "/musim", {"komoditas": "padi", "petak_id": "1", "mulai": "2026-12-01", "lama_bulan": "3.5"}, follow_redirects=True)
    assert "Musim baru dibuka" in r.get_data(as_text=True)
    import db
    assert db.connect().execute("SELECT lama_bulan FROM musim ORDER BY id DESC").fetchone()[0] == 3.5


def test_jual_tidak_boleh_melebihi_panen(klien):
    masuk(klien)
    # musim padi (1): panen 1.200 kg, sudah dijual 1.200 kg
    r = kirim(klien, "/catat/jual", {"tanggal": "2026-10-01", "musim_id": "1", "kg": "10", "harga": "6000"}, follow_redirects=True)
    assert "melebihi hasil panen" in r.get_data(as_text=True)
    import db
    jid = db.connect().execute("SELECT id FROM penjualan WHERE musim_id=1").fetchone()[0]
    r = kirim(klien, f"/catatan/jual/{jid}/ubah", {"tanggal": "2026-09-30", "musim_id": "1", "kg": "1300", "harga": "6700"},
              follow_redirects=True)
    assert "melebihi hasil panen" in r.get_data(as_text=True)


def test_panen_yang_sudah_dijual_tidak_bisa_dikecilkan_atau_dihapus(klien):
    masuk(klien)
    import db
    pid = db.connect().execute("SELECT id FROM panen WHERE musim_id=1").fetchone()[0]
    r = kirim(klien, f"/catatan/panen/{pid}/ubah", {"tanggal": "2026-09-28", "musim_id": "1", "kg": "100"}, follow_redirects=True)
    assert "tidak boleh lebih kecil" in r.get_data(as_text=True)
    r = kirim(klien, f"/catatan/panen/{pid}/hapus", {}, follow_redirects=True)
    assert "tidak bisa dihapus" in r.get_data(as_text=True)
    assert db.connect().execute("SELECT 1 FROM panen WHERE id=?", (pid,)).fetchone() is not None


def test_ganti_kata_sandi_dan_masuk_tanpa_peduli_huruf_besar(klien):
    masuk(klien)
    r = kirim(klien, "/akun", {"lama": "salah", "baru": "rahasia9", "ulang": "rahasia9"}, follow_redirects=True)
    assert "Kata sandi lama salah" in r.get_data(as_text=True)
    r = kirim(klien, "/akun", {"lama": "tani123", "baru": "rahasia9", "ulang": "beda"}, follow_redirects=True)
    assert "tidak sama" in r.get_data(as_text=True)
    r = kirim(klien, "/akun", {"lama": "tani123", "baru": "rahasia9", "ulang": "rahasia9"}, follow_redirects=True)
    assert "sudah diganti" in r.get_data(as_text=True)
    klien.get("/keluar")
    r = kirim(klien, "/login", {"username": "Bapak ", "password": "rahasia9"}, follow_redirects=True)
    assert "Beranda" in r.get_data(as_text=True) and "salah" not in r.get_data(as_text=True)


def test_halaman_panen_tanpa_musim_memberi_arahan(klien):
    _akun_baru(klien)
    for hal in ("/catat/panen", "/catat/jual"):
        t = klien.get(hal).get_data(as_text=True)
        assert "Belum ada musim tanam" in t and "Buka musim tanam" in t, hal
    assert "Tegal Miring" not in klien.get("/").get_data(as_text=True)
