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

- **(+) Catat** membuka dua pilihan: Uang Keluar dan Panen & Jual.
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
| 9 | Hapus Catatan | Riwayat → pilih catatan → Hapus | Hapus Catatan |
| 10 | Kelola Musim Tanam | Akun → Musim tanam | Kelola Musim Tanam |

Relasi: "Lihat Beranda" dan "Lihat Laporan Untung Rugi" «include» "Hitung Untung Rugi Otomatis". "Bagikan Laporan" «extend» "Lihat Laporan Untung Rugi". "Ubah Catatan" dan "Hapus Catatan" «extend» dari Riwayat (daftar catatan).

### Admin

| No | Nama use case | Di web | Activity diagram |
|---|---|---|---|
| 1 | Masuk | Halaman Masuk | (sama dengan Pemilik) |
| 2 | Kelola Pengguna | Menu Pengguna | Kelola Pengguna |
| 3 | Kelola Petak Lahan | Menu Petak | Kelola Petak Lahan |

Jumlah *activity diagram*: 12 (Masuk, Lihat Beranda, Catat Uang Keluar, Catat Panen dan Jual, Isi Harga Hari Ini, Lihat Laporan Untung Rugi, Bagikan Laporan, Ubah Catatan, Hapus Catatan, Kelola Musim Tanam, Kelola Pengguna, Kelola Petak Lahan).

## 5. Alur langkah (sama di web, activity diagram, dan Figma)

**Catat Uang Keluar:**
1. Pilih tanaman (Padi / Jagung / Pisang / Semua lahan)
2. Pilih jenis biaya (tombol bergambar)
3. Isi jumlah Rp
4. Periksa ringkasan "Sudah benar?"
5. Simpan
6. Lihat hasil: "Modal [tanaman] musim ini sekarang Rp …"

**Catat Panen dan Jual:**
1. Pilih tanaman
2. Isi berapa kg dipanen
3. Jawab "Dijual sekarang?" (Ya / Belum)
4. Kalau Ya: harga per kg (otomatis terisi harga hari ini) → total
5. Periksa ringkasan "Sudah benar?"
6. Simpan
7. Lihat hasil

**Isi Harga Hari Ini:** pilih tanaman → isi harga per kg → simpan.

**Lihat Laporan Untung Rugi:** pilih tanaman (tab) → pilih musim → lihat untung/rugi → (pilihan) Bagikan.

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

- [ ] Web (`web/templates`, `web/app.py`)
- [ ] *Use case diagram* (`diagram/02-use-case-*.drawio`, lalu ekspor ke `assets/`)
- [ ] *Activity diagram* (`diagram/03-activity-diagram.drawio`, lalu ekspor ke `assets/`)
- [ ] Figma (bingkai HP dan desktop)
- [ ] BAB IV: teks 4.1, 4.2, dan 4.3 serta tangkapan layar
- [ ] BAB I 1.4 Batasan Masalah, BAB III 3.3 Ruang Lingkup, BAB V Kesimpulan (jumlah dan nama fitur)
