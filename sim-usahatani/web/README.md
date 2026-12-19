# Catat Tuai — purwarupa web responsif

Implementasi dari rancangan BAB IV (use case, activity diagram, dan desain Figma "Catat Tuai - Rancangan Antarmuka", palet F "Sawah Pagi"). Nama, menu, dan alur mengikuti `../acuan-sinkron.md`.
Satu web yang tampil sebagai **satu kolom + menu bawah di HP** dan **menu samping + beberapa kolom di komputer**.

## Menjalankan

**Windows:** klik dua kali `jalankan.bat`.

**macOS/Linux:**

```bash
./jalankan.sh
```

**Manual (VS Code / Antigravity, terminal di folder `sim-usahatani/web`):**

```bash
python -m venv .venv
```

```bash
.venv/Scripts/pip install -r requirements.txt
```

```bash
.venv/Scripts/python app.py
```

(di macOS/Linux ganti `.venv/Scripts/` dengan `.venv/bin/`)

Buka **http://localhost:5000**. Dari HP yang tersambung ke WiFi yang sama: **http://IP-laptop:5000** (lihat IP dengan `ipconfig` di Windows).

**Akun contoh** (kata sandi `tani123`): `bapak` (Pemilik Kebun) dan `admin` (Admin).

Basis data SQLite dibuat otomatis di `data/tani.db` beserta **data contoh ilustrasi** (angka sama dengan desain Figma). Hapus file itu untuk mulai ulang.

## Pemetaan ke laporan

| Use case (BAB IV) | Halaman | Aktor |
|---|---|---|
| Masuk | `/login` | Admin, Pemilik Kebun |
| Kelola Pengguna | `/pengguna` (menu Pengguna) | Admin |
| Kelola Petak Lahan | `/petak` (menu Petak) | Admin |
| Lihat Beranda | `/` (menu Beranda) | Pemilik Kebun |
| Catat Uang Keluar | `/catat` ((+) → Uang Keluar) | Pemilik Kebun |
| Catat Panen dan Jual | `/catat/panen` ((+) → Panen & Jual) | Pemilik Kebun |
| Isi Harga Hari Ini | `/harga` (tombol Harga di Beranda) | Pemilik Kebun |
| Lihat Laporan Untung Rugi | `/laporan` (menu Laporan) | Pemilik Kebun |
| Bagikan Laporan (PDF atau WhatsApp) | `/laporan` → Unduh PDF / Kirim WA | Pemilik Kebun |
| Lihat Riwayat | `/catatan` (menu Riwayat) | Pemilik Kebun |
| Ubah Catatan / Hapus Catatan | `/catatan/<jenis>/<id>/ubah` (ketuk catatan di Riwayat) | Pemilik Kebun |
| Kelola Musim Tanam | `/musim` (Akun → Musim tanam) | Pemilik Kebun |
| Hitung Untung Rugi Otomatis | `hitung.py` (rumus 2.1–2.8) | otomatis oleh sistem |

Halaman `/catat/jual` tetap ada untuk menjual hasil panen yang sudah dicatat sebelumnya (dari menu (+) → Jual hasil panen sebelumnya).

## Tes otomatis

```bash
python -m pytest -q
```

Menguji (38 tes) rumus (2.1)–(2.8) dengan angka contoh (TR Rp8.040.000, TC Rp6.240.000, HPP Rp5.200, R/C 1,29, biaya bersama terbagi habis Rp600.000) serta alur masuk, hak akses, validasi "data lengkap?", panen dan jual sekaligus, tenaga keluarga otomatis, isi harga, riwayat, dan laporan per tanaman beserta tautan WhatsApp.

## Struktur

```
web/
├── app.py          rute & hak akses
├── db.py           skema SQLite + data contoh
├── hitung.py       rumus analisis usaha tani
├── templates/      halaman (Jinja)
├── static/style.css  desain palet F "Sawah Pagi" (Inter, responsif)
├── static/langkah.js  langkah demi langkah, sembunyikan saldo, konfirmasi hapus
└── tests/          tes otomatis
```

Catatan keamanan: ganti `SIM_SECRET` (variabel lingkungan) dan kata sandi contoh sebelum dipakai sungguhan.

## Keamanan & validasi

- Setiap formulir dilindungi token CSRF.
- Kunci sesi dibuat acak otomatis di `data/secret.key` (tidak ikut git), atau dari variabel `SIM_SECRET`.
- Semua isian divalidasi (tanggal, angka, pilihan, ID musim/petak/pengguna); input rusak ditolak dengan pesan, bukan error.
- Dua peran: **Admin** (akun & luas petak) dan **Pemilik Kebun** (semua pekerjaan harian). Admin tidak bisa membuka catatan keuangan; Pemilik Kebun tidak bisa membuka pengaturan akun.
- Menghapus akun tidak menghapus catatan yang pernah dibuatnya, dan satu-satunya akun Pemilik Kebun tidak bisa dihapus.
- Database dari versi lama (peran `pencatat`) otomatis dimigrasikan: akun lama menjadi Pemilik Kebun dan akun `admin` dibuat bila belum ada.
