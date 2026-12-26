# Acuan Sinkron Catat Tuai

Dokumen ini adalah **satu-satunya acuan** nama, menu, alur, dan istilah. Web, *use case diagram*, *activity diagram*, Figma, dan BAB IV wajib memakai isi yang sama persis. Kalau ada perubahan, ubah dokumen ini dulu, baru bagian lainnya.

---

## 1. Nama

| Hal | Isi |
|---|---|
| Nama sistem (merek) | **Catat Tuai** |
| Keterangan di bawah nama | Lahan Tegal Miring, Sidomulyo |
| Nama di judul laporan | Sistem Informasi Manajemen Keuangan Usaha Tani Padi, Jagung, dan Pisang Berbasis Web Responsif |
| Label batas sistem di *use case diagram* | Catat Tuai |
| Kalimat di BAB IV | "Sistem yang dirancang dalam penelitian ini diberi nama *Catat Tuai*." |

## 2. Aktor

| Aktor | Tugas |
|---|---|
| Pemilik Kebun | Mencatat, melihat hasil, dan membagikan laporan |
| Admin | Menyiapkan akun dan luas petak lahan, tanpa akses ke catatan keuangan |

## 3. Menu web

| Aktor | HP (menu bawah) | Komputer (menu samping) |
|---|---|---|
| Pemilik Kebun | Beranda · Laporan · **(+) Catat** di tengah · Riwayat · Akun | Beranda · Laporan · Riwayat · Akun + tombol **Catat** |
| Admin | Pengguna · Petak · Akun | Pengguna · Petak · Akun |

- **(+) Catat** membuka dua pilihan utama: Uang Keluar dan Panen & Jual. Di bawahnya ada bagian "Lainnya": Harga hari ini, Jual hasil panen sebelumnya (untuk panen yang dicatat "Belum" dijual), dan Salah catat? (menuju Riwayat).
- **Riwayat** adalah daftar semua catatan, seperti mutasi rekening. Catatan diubah atau dihapus dari halaman ini.
- Beranda memakai gaya aplikasi bank: satu angka utama "Untung musim ini" (seperti saldo), uang masuk dan uang keluar, tombol aksi (Uang Keluar, Panen & Jual, Harga, Laporan), kartu harga hari ini, dan riwayat terakhir.

## 3a. Warna dan gaya (pilihan F, Sawah Pagi)

| Nama | Kode warna | Dipakai untuk |
|---|---|---|
| Hijau sawah (utama) | #127A43 | Tombol utama, menu aktif, tombol (+) |
| Mint terang | #E3F5E8 | Kartu saldo, kotak informasi |
| Latar | #F7FAF7 | Latar halaman |
| Garis | #E3EDE5 | Garis tepi kartu |
| Tanah hangat | #FBF0E4 / #7C3F12 | Kartu harga hari ini, inisial pengguna |
| Uang masuk | #127A43 | Angka "+Rp" |
| Uang keluar | #C2410C | Angka "−Rp" |
| Teks | #111827 / #6B7280 | Teks utama / teks keterangan |

- Huruf: Inter. Ikon: garis tipis (tanpa emoji). Ikon tanaman khusus: padi, jagung, pisang.
- Hiasan: garis halus batang padi di pojok kartu saldo.
- Contoh tampilan: `mockup/CatatTuai_F_1_HP_beranda_catat.png`, `mockup/CatatTuai_F_2_HP_panen_laporan.png`, `mockup/CatatTuai_F_3_Komputer.png`.

## 4. Daftar use case (nama di diagram = tombol/judul di web)

### Pemilik Kebun

| No | Nama use case | Di web | Activity diagram |
|---|---|---|---|
| 1 | Masuk | Halaman Masuk | Masuk |
| 2 | Lihat Beranda | Menu Beranda | Lihat Beranda |
| 3 | Catat Uang Keluar | (+) → Uang Keluar, atau tombol Uang Keluar di Beranda | Catat Uang Keluar |
| 4 | Catat Panen dan Jual | (+) → Panen & Jual, atau tombol di Beranda | Catat Panen dan Jual |
| 5 | Isi Harga Hari Ini | Tombol Harga di Beranda | Isi Harga Hari Ini |
| 6 | Lihat Laporan Untung Rugi | Menu Laporan | Lihat Laporan Untung Rugi |
| 7 | Bagikan Laporan (PDF atau WhatsApp) | Laporan → Unduh PDF / Kirim ke WhatsApp | Bagikan Laporan |
| 8 | Ubah Catatan | Riwayat → pilih catatan → Ubah | Ubah Catatan |
| 9 | Hapus Catatan | Riwayat → pilih catatan → Hapus catatan | Hapus Catatan |
| 10 | Kelola Musim Tanam | Akun → Musim tanam | Kelola Musim Tanam |
| 11 | Lihat Riwayat | Menu Riwayat | Lihat Riwayat |

Relasi: "Lihat Beranda" dan "Lihat Laporan Untung Rugi" «include» "Hitung Untung Rugi Otomatis". "Bagikan Laporan" «extend» "Lihat Laporan Untung Rugi". "Ubah Catatan" dan "Hapus Catatan" «extend» "Lihat Riwayat".

Urutan elips di diagram (atas ke bawah): Masuk, Catat Uang Keluar, Catat Panen dan Jual, Isi Harga Hari Ini, Kelola Musim Tanam, Lihat Beranda, Lihat Laporan Untung Rugi, Lihat Riwayat.

### Admin

| No | Nama use case | Di web | Activity diagram |
|---|---|---|---|
| 1 | Masuk | Halaman Masuk | (sama dengan Pemilik) |
| 2 | Kelola Pengguna | Menu Pengguna | Kelola Pengguna |
| 3 | Kelola Petak Lahan | Menu Petak | Kelola Petak Lahan |

Jumlah *activity diagram*: 13, berkas `assets/act-01` sampai `act-13` (Masuk, Lihat Beranda, Catat Uang Keluar, Catat Panen dan Jual, Isi Harga Hari Ini, Lihat Laporan Untung Rugi, Bagikan Laporan, Lihat Riwayat, Ubah Catatan, Hapus Catatan, Kelola Musim Tanam, Kelola Pengguna, Kelola Petak Lahan). "Hitung Untung Rugi Otomatis" tidak digambar tersendiri karena sudah tampak di Lihat Beranda dan Lihat Laporan Untung Rugi.

## 5. Alur langkah (sama di web, activity diagram, dan Figma)

**Catat Uang Keluar:**
1. Pilih tanaman (Padi / Jagung / Pisang / Semua lahan)
2. Pilih jenis biaya (daftar berikon; Tenaga keluarga otomatis dihitung "tidak bayar uang")
3. Isi jumlah Rp dan tanggal, lalu Lanjut
4. Periksa ringkasan "Periksa lagi"
5. Simpan
6. Lihat bukti "Catatan tersimpan": "Modal [tanaman] musim ini sekarang Rp …"

**Catat Panen dan Jual:**
1. Pilih tanaman
2. Isi berapa kg dipanen dan tanggal
3. Jawab "Dijual sekarang?" (Ya, dijual / Belum)
4. Kalau Ya: harga per kg (otomatis terisi harga hari ini) dan nama pembeli → uang diterima
5. Periksa ringkasan "Periksa lagi"
6. Simpan
7. Lihat bukti "Catatan tersimpan"

**Isi Harga Hari Ini:** buka Harga → isi harga per kg untuk tanaman yang harganya berubah (boleh hanya satu) → pilih tanggal → Simpan harga → lihat untung atau rugi per kg dibanding modal per kilo.

**Lihat Laporan Untung Rugi:** pilih tanaman (tab) → pilih musim → lihat untung/rugi → (pilihan) Bagikan.

**Bagikan Laporan:** di halaman Laporan pilih Unduh PDF (tampilan cetak → simpan PDF) atau Kirim WA (ringkasan laporan dibuka di WhatsApp, siap dikirim).

**Lihat Riwayat:** buka Riwayat → (pilihan) pilih tab tanaman → ketuk catatan untuk mengubah atau menghapus.

## 6. Istilah (web memakai bahasa petani, laporan ilmiah memakai istilah BAB II)

| Di web | Di laporan ilmiah (BAB II) |
|---|---|
| Uang Keluar | Biaya |
| Uang dibayar | Biaya tunai (biaya dibayarkan) |
| Tenaga sendiri (otomatis, tidak ditanyakan) | Biaya diperhitungkan (biaya tidak dibayarkan) |
| Bagian pajak dan biaya bersama | Biaya bersama yang dibebankan (rumus 2.8) |
| Uang masuk dari penjualan | Penerimaan (TR) |
| Modal | Biaya total (TC) |
| Untung / Rugi | Pendapatan (π = TR − TC) |
| Modal per kilo | Harga pokok produksi (HPP) |
| Supaya tidak rugi, panen minimal | Titik impas (BEP) |
| Setiap Rp100 modal kembali jadi … | R/C *ratio* |
| Harga hari ini | Harga jual harian dari pengepul |

## 7. Bagian yang wajib disinkronkan setiap ada perubahan

- [x] Web (`web/templates`, `web/app.py`)
- [x] *Use case diagram* (`diagram/02-use-case-*.drawio`, lalu ekspor ke `assets/`)
- [x] *Activity diagram* (`diagram/03-activity-diagram.drawio`, lalu ekspor ke `assets/`)
- [x] Figma (bingkai HP dan desktop): berkas "Catat Tuai - Rancangan Antarmuka", halaman "Catat Tuai"
- [x] BAB IV: teks 4.1, 4.2, dan 4.3 serta tangkapan layar
- [x] BAB I 1.4 Batasan Masalah, BAB III 3.3 Ruang Lingkup, BAB V Kesimpulan (jumlah dan nama fitur)

## Jadwal penelitian (BAB III 3.3, permintaan dosen: AON)

63 hari (sembilan minggu), anggaran Rp500.000. Sumber angka: `tools/make_aon.py` (JADWAL, DURASI_JADWAL);
tabel: `laporan/07-bab-3-metodologi.md` (Tabel 3.1, 3.2); gambar: `diagram/05-aon-jadwal-penelitian` (Gambar 3.2).
Jalur kritis A-B-D-E-F-G-H-I; kegiatan C (BAB I-III) longgar 35 hari.
`diagram/04-aon-network*` adalah latihan kuliah, tidak masuk laporan.
