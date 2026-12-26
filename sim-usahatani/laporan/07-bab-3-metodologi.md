# BAB III METODOLOGI PENELITIAN

## 3.1 Metode Pengembangan Sistem

Penelitian ini menggunakan metode prototyping karena rancangan dapat diperlihatkan kepada pemilik lahan sejak awal, lalu diperbaiki berdasarkan masukannya.

Tahapan dimulai dari pengumpulan data dengan mendengarkan kebutuhan pengguna. Kemudian dibuatlah program prototipe untuk memberikan gambaran sistem perangkat lunak. Selanjutnya adalah tahap pengujian prototipe dimana pengembang akan mendemonstrasikan hasil prototipe yang dibuat kepada pengguna sehingga dapat dievaluasi apakah hasil tersebut telah sesuai dengan kebutuhan. Jika belum akan diperbaiki kembali dengan melakukan perubahan pada kebutuhan perangkat lunak. Iterasi pembuatan prototipe akan terjadi sampai hasilnya sesuai dengan keinginan pengguna (Artini dkk., 2023).

Tahapan tersebut disesuaikan dengan kebutuhan penelitian ini seperti pada Gambar 3.1.

::gambar assets/01-tahapan-prototyping.png | Gambar 3.1 Tahapan Metode Prototyping

Tahapan pada Gambar 3.1 dijelaskan sebagai berikut:

1. Identifikasi kebutuhan, yaitu mengumpulkan kebutuhan pemilik lahan melalui observasi dan wawancara. Hasilnya berupa daftar kebutuhan, misalnya pencatatan biaya per musim tanam, pencatatan harga dari pengepul, dan laporan untung rugi per komoditas.
2. Perancangan prototipe, yaitu menggambarkan kebutuhan dalam *use case diagram* dan *activity diagram*, lalu mewujudkannya menjadi desain tampilan di Figma dan purwarupa web sederhana dengan Flask dan SQLite.
3. Evaluasi prototipe, yaitu pemilik lahan mencoba purwarupa di ponsel, lalu menilai kemudahan pemakaian, kelengkapan menu, dan kejelasan informasi.
4. Perbaikan prototipe, yaitu merevisi rancangan berdasarkan masukan pemilik lahan. Tahap evaluasi dan perbaikan diulang sampai rancangan dinyatakan sesuai, paling banyak tiga kali.
5. Rancangan akhir, yaitu rancangan yang sudah disetujui dan dijelaskan pada BAB IV sebagai hasil penelitian.

## 3.2 Metode Pengumpulan Data

Pengumpulan data dilakukan di Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang, pada **[isi nanti: bulan]** 2026 dengan tiga teknik berikut:

1. Observasi, yaitu mengamati langsung kondisi lahan, pembagian petak padi, jagung, dan pisang, kegiatan tanam dan panen, serta bukti transaksi seperti nota pembelian pupuk dan benih.
2. Wawancara, yaitu tanya jawab dengan pemilik lahan berdasarkan daftar pertanyaan tentang pola tanam, rincian biaya, tenaga kerja, penjualan ke pengepul, cara mencatat selama ini, dan kebutuhan terhadap sistem. Daftar pertanyaan dilampirkan pada bagian Lampiran.
3. Studi pustaka, yaitu mempelajari jurnal ilmiah terbitan 2021–2026 tentang sistem informasi manajemen, analisis usaha tani, metode *prototyping*, *Unified Modeling Language* (UML), dan perancangan tampilan. Keaslian setiap jurnal diperiksa melalui nomor *Digital Object Identifier* (DOI) di Crossref.

## 3.3 Perencanaan Pengembangan Sistem

### a. Ruang Lingkup Proyek

Proyek ini merancang dan membuat purwarupa web responsif untuk mencatat dan melaporkan keuangan usaha tani padi, jagung, dan pisang di Lahan Tegal Miring. Pekerjaan yang dicakup adalah sebagai berikut:

1. Pencatatan biaya dan pendapatan per komoditas dan per musim tanam.
2. Pencatatan harga panen harian dari pengepul.
3. Laporan untung rugi per komoditas dan per musim, termasuk penutupan musim serta berbagi laporan dalam bentuk PDF atau lewat WhatsApp.
4. Pengelolaan pengguna dengan dua peran, yaitu Admin dan Pemilik Kebun.
5. Tampilan yang nyaman dipakai di ponsel, dengan huruf dan tombol besar serta istilah sehari-hari petani.

Pekerjaan yang tidak dicakup adalah pembayaran daring, aplikasi khusus Android atau iOS, pencatatan stok pupuk dan benih secara rinci, serta perkiraan hasil panen.

### b. Estimasi Biaya

Pengembangan memakai perangkat lunak gratis, yaitu Python, Flask, SQLite, draw.io, dan Figma versi gratis, serta laptop dan ponsel milik pribadi, sehingga tidak ada biaya perangkat. Biaya yang timbul diperkirakan Rp500.000 **[cek: sesuaikan dengan pengeluaran sebenarnya]** dengan rincian seperti pada Tabel 3.1.

::tabel Tabel 3.1 Estimasi Biaya

| No | Kebutuhan | Biaya (Rp) |
|---|---|---|
| 1 | Transportasi ke lahan untuk observasi, wawancara, dan uji coba | 150.000 |
| 2 | Kuota internet selama penelitian | 150.000 |
| 3 | Cetak dan penjilidan laporan | 100.000 |
| 4 | Dana cadangan untuk kebutuhan tak terduga | 100.000 |
| | Jumlah | 500.000 |

### c. Penjadwalan

Penelitian direncanakan berlangsung 63 hari atau sembilan minggu **[cek: sesuaikan dengan kalender perkuliahan]**. Urutan, lama, dan biaya setiap kegiatan disajikan pada Tabel 3.2.

::tabel Tabel 3.2 Jadwal dan Biaya Kegiatan

| Kode | Kegiatan | Kegiatan Sebelumnya | Lama (hari) | Hari ke- | Biaya (Rp) |
|---|---|---|---|---|---|
| A | Menentukan judul dan batasan masalah serta mempelajari jurnal | - | 7 | 1–7 | 30.000 |
| B | Observasi dan wawancara dengan pemilik lahan | A | 7 | 8–14 | 75.000 |
| C | Menyusun BAB I sampai BAB III | A | 14 | 8–21 | 15.000 |
| D | Membuat *use case diagram* dan *activity diagram* | B | 7 | 15–21 | 15.000 |
| E | Merancang tampilan di Figma | D | 7 | 22–28 | 20.000 |
| F | Membuat purwarupa web | E | 14 | 29–42 | 40.000 |
| G | Uji coba oleh pemilik lahan dan perbaikan | F | 7 | 43–49 | 85.000 |
| H | Menguji fungsi sistem | G | 7 | 50–56 | 10.000 |
| I | Menyusun BAB IV dan BAB V serta merampungkan laporan | C, H | 7 | 57–63 | 110.000 |
| | Dana cadangan | | | | 100.000 |
| | Jumlah | | | | 500.000 |

Hubungan antarkegiatan pada Tabel 3.2 digambarkan dalam jaringan *Activity on Node* (AON) seperti pada Gambar 3.2.

::gambar diagram/05-aon-jadwal-penelitian.png | Gambar 3.2 Jaringan Activity on Node Jadwal Penelitian

Setiap kotak pada Gambar 3.2 memuat waktu mulai dan selesai paling awal (*Earliest Start* dan *Earliest Finish*), waktu mulai dan selesai paling lambat (*Latest Start* dan *Latest Finish*), lama kegiatan, serta waktu longgar (*slack*). Berdasarkan gambar tersebut, dapat dijelaskan hal berikut:

1. Jalur kritis adalah A, B, D, E, F, G, H, dan I dengan lama 63 hari. Keterlambatan pada salah satu kegiatan ini membuat penelitian ikut terlambat.
2. Kegiatan C memiliki waktu longgar 35 hari karena penulisan BAB I sampai BAB III dapat berjalan bersamaan dengan kegiatan lain.

### d. Manajemen Risiko

Beberapa risiko yang mungkin terjadi beserta cara menanganinya adalah sebagai berikut:

1. Pemilik lahan belum sempat memberi data atau penilaian sehingga jadwal mundur. Penanganannya adalah menyiapkan lembar isian data yang singkat dan memakai data contoh sementara.
2. Pemilik lahan kurang terbiasa memakai ponsel sehingga sistem tidak dipakai. Penanganannya adalah membuat tampilan sederhana dengan langkah demi langkah serta mendampingi saat uji coba.
3. Sinyal internet di lahan lemah sehingga data gagal tersimpan. Penanganannya adalah mencatat saat berada di tempat yang bersinyal.
4. Data hilang sehingga catatan keuangan ikut hilang. Penanganannya adalah menyalin berkas basis data secara berkala.
5. Salah memasukkan angka sehingga laporan untung rugi keliru. Penanganannya adalah pemeriksaan isian, penampilan angka dalam bentuk kata (terbilang), serta fitur ubah dan hapus catatan.
