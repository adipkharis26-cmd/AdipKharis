# Rancangan Antarmuka Catat Tuai (Figma)

> Acuan nama, menu, alur, dan warna: `acuan-sinkron.md`. Gaya F "Sawah Pagi": hijau sawah `#127A43`, mint `#E3F5E8`, latar `#F7FAF7`, garis `#E3EDE5`, tanah `#FBF0E4`/`#7C3F12`, uang keluar `#C2410C`, teks `#111827`/`#6B7280`, font **Inter**, ikon garis tanpa emoji.

## Berkas Figma

Berkas **Catat Tuai - Rancangan Antarmuka** (https://www.figma.com/design/inLHvZLBJVNwNIOUQQ9ECU), halaman "Catat Tuai":

- Warna F disimpan sebagai *variable* (koleksi "Catat Tuai / Warna F"), jadi semua bingkai memakai warna yang sama.
- Komponen: 30 ikon garis (`ikon/...`), Tombol Utama, Baris Mutasi, Nav Bawah.
- Bingkai HP (17 layar): Beranda, Uang Keluar 1–4 (Pilih, Jumlah, Periksa, Tersimpan), Panen & Jual 1–4 (Pilih Tanaman, Berat dan Harga, Periksa, Tersimpan), Masuk, Harga Hari Ini, Laporan, Riwayat, Ubah Catatan + Konfirmasi Hapus, Musim Tanam, Admin - Kelola Pengguna, Admin - Kelola Petak Lahan.
- Bingkai komputer: Beranda dan Laporan (menu samping).

## Ukuran bingkai

- HP: 360 × 780 piksel, menu bawah: Beranda · Laporan · **(+) Catat** · Riwayat · Akun.
- Komputer: 1280 × 800 piksel, menu samping: Beranda · Laporan · Riwayat · Akun + tombol **Catat**.
- Admin: Pengguna · Petak · Akun.

## Daftar bingkai = gambar di BAB IV

| Bingkai Figma | Use case | Gambar BAB IV | Berkas web |
|---|---|---|---|
| Masuk | Masuk | Gambar 4.8 | `login.html` |
| Beranda | Lihat Beranda (+ include Hitung Untung Rugi Otomatis) | Gambar 4.9 | `beranda.html` |
| Uang Keluar 1–4 | Catat Uang Keluar | Gambar 4.10 | `catat.html`, `tersimpan.html` |
| Panen & Jual 1–4 | Catat Panen dan Jual | Gambar 4.11 | `catat_panen.html`, `tersimpan.html` |
| Harga hari ini | Isi Harga Hari Ini | Gambar 4.12 | `harga.html` |
| Laporan | Lihat Laporan Untung Rugi, Bagikan Laporan | Gambar 4.13 | `laporan.html` |
| Riwayat | Lihat Riwayat | Gambar 4.14 | `catatan.html` |
| Ubah catatan + konfirmasi hapus | Ubah Catatan, Hapus Catatan | Gambar 4.15 | `ubah_catatan.html` |
| Musim Tanam | Kelola Musim Tanam | Gambar 4.16 | `musim.html` |
| Kelola Pengguna | Kelola Pengguna | Gambar 4.17 | `pengguna.html` |
| Kelola Petak Lahan | Kelola Petak Lahan | Gambar 4.18 | `petak.html` |

## Angka contoh (sama di Figma, web, dan BAB IV)

Laporan padi musim 1 Jun – 30 Sep 2026: uang masuk Rp8.040.000 (1.200 kg × Rp6.700), modal Rp6.240.000, untung bersih Rp1.800.000, modal per kilo Rp5.200, "setiap Rp100 modal kembali jadi Rp129", panen minimal supaya tidak rugi 931 kg.
