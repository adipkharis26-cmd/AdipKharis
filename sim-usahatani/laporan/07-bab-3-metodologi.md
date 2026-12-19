# BAB III METODOLOGI PENELITIAN

## 3.1 Metode Pengembangan Sistem

Penelitian ini menggunakan metode prototyping karena rancangan dapat diperlihatkan kepada pemilik lahan sejak awal, lalu diperbaiki berdasarkan masukannya.

Tahapan dimulai dari pengumpulan data dengan mendengarkan kebutuhan pengguna. Kemudian dibuatlah program prototipe untuk memberikan gambaran sistem perangkat lunak. Selanjutnya adalah tahap pengujian prototipe dimana pengembang akan mendemonstrasikan hasil prototipe yang dibuat kepada pengguna sehingga dapat dievaluasi apakah hasil tersebut telah sesuai dengan kebutuhan. Jika belum akan diperbaiki kembali dengan melakukan perubahan pada kebutuhan perangkat lunak. Iterasi pembuatan prototipe akan terjadi sampai hasilnya sesuai dengan keinginan pengguna (Artini dkk., 2023).

Tahapan tersebut disesuaikan dengan kebutuhan penelitian ini seperti pada Gambar 3.1.

::gambar assets/01-tahapan-prototyping.png | Gambar 3.1 Tahapan Metode Prototyping

1. **Identifikasi kebutuhan.** Penulis mengumpulkan kebutuhan melalui observasi lahan dan wawancara dengan pemilik. Hasilnya berupa daftar kebutuhan, misalnya pencatatan transaksi per musim tanam, pencatatan harga dari pengepul, dan laporan laba rugi per komoditas.
2. **Perancangan prototipe.** Kebutuhan dimodelkan dalam use case diagram dan activity diagram, kemudian diwujudkan menjadi desain antarmuka di Figma dan purwarupa web sederhana (Flask dan SQLite).
3. **Evaluasi prototipe.** Pemilik lahan mencoba prototipe di ponsel, lalu memberi penilaian mengenai kemudahan penggunaan, kelengkapan menu, dan kejelasan informasi.
4. **Perbaikan prototipe.** Masukan dari pemilik digunakan untuk merevisi rancangan. Tahap evaluasi dan perbaikan diulang sampai rancangan dinyatakan sesuai, dengan batas paling banyak tiga kali putaran.
5. **Rancangan final.** Rancangan yang telah disetujui didokumentasikan pada BAB IV sebagai hasil penelitian.

## 3.2 Metode Pengumpulan Data

Pengumpulan data dilakukan di Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang, pada **[isi nanti: bulan]** 2026 dengan tiga teknik berikut:

1. **Observasi.** Penulis mengamati langsung kondisi lahan, pembagian petak padi, jagung, dan pisang, kegiatan tanam dan panen, serta bukti transaksi seperti nota pembelian pupuk dan benih.
2. **Wawancara.** Wawancara dilakukan dengan pemilik lahan menggunakan pedoman pertanyaan yang mencakup pola tanam, rincian biaya, tenaga kerja, penjualan ke pengepul, cara pencatatan selama ini, serta kebutuhan terhadap sistem. Pedoman wawancara dilampirkan pada bagian Lampiran.
3. **Studi pustaka.** Penulis mempelajari jurnal ilmiah terbitan 2021–2026 yang membahas sistem informasi manajemen, analisis usaha tani, metode prototyping, UML, dan perancangan antarmuka. Setiap jurnal dipastikan keasliannya melalui nomor DOI.

## 3.3 Perencanaan Pengembangan Sistem

### a. Ruang Lingkup Proyek

Proyek ini merancang dan membuat purwarupa web responsif untuk mencatat dan melaporkan keuangan usaha tani padi, jagung, dan pisang di Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang. Cakupan pekerjaan adalah sebagai berikut:

1. Pencatatan biaya dan pendapatan per komoditas (padi, jagung, pisang) dan per musim tanam.
2. Pencatatan harga panen harian dari pengepul.
3. Laporan laba rugi per komoditas dan per musim, termasuk penutupan musim.
4. Pengelolaan pengguna dengan dua peran, yaitu Admin dan Pemilik Kebun.
5. Tampilan yang nyaman dipakai di ponsel dengan huruf dan tombol besar serta istilah sehari-hari petani.

Hal-hal berikut berada di luar lingkup proyek: integrasi dengan pembayaran daring, aplikasi *native* Android atau iOS, pencatatan stok sarana produksi secara rinci, dan prakiraan hasil panen.

### b. Estimasi Biaya

Pengembangan memakai perangkat lunak sumber terbuka sehingga tidak ada biaya lisensi. Biaya yang timbul terutama untuk transportasi, kuota data, dan cetak laporan. Rincian di bawah ini adalah perkiraan **[cek: sesuaikan dengan pengeluaran sebenarnya]**.

| No | Komponen | Keterangan | Perkiraan Biaya (Rp) |
|---|---|---|---|
| 1 | Perangkat lunak | Python, Flask, SQLite, draw.io, Figma versi gratis | 0 |
| 2 | Perangkat keras | Laptop dan ponsel milik pribadi | 0 |
| 3 | Transportasi ke lahan | Observasi, wawancara, dan uji coba prototipe | 150.000 |
| 4 | Kuota internet | Selama penelitian | 150.000 |
| 5 | Cetak dan penjilidan laporan | Laporan akhir | 100.000 |
| 6 | Cadangan | Kebutuhan tak terduga | 100.000 |
| | **Total** | | **500.000** |

### c. Penjadwalan

Penelitian direncanakan berlangsung delapan minggu mengikuti tahapan prototyping. Jadwal di bawah ini adalah rencana **[cek: sesuaikan dengan kalender perkuliahan]**.

| Minggu | Kegiatan | Hasil |
|---|---|---|
| 1 | Penentuan judul, batasan masalah, dan studi pustaka | Judul dan referensi |
| 2 | Observasi dan wawancara dengan pemilik lahan | Data kebutuhan |
| 3 | Perancangan use case dan activity diagram | Diagram BAB IV |
| 4 | Perancangan antarmuka | Desain antarmuka |
| 5–6 | Pembuatan purwarupa web, evaluasi, dan perbaikan | Purwarupa web |
| 7 | Pengujian sistem | Hasil pengujian |
| 8 | Penyusunan BAB V dan finalisasi laporan | Laporan akhir |

### d. Manajemen Risiko

| No | Risiko | Dampak | Penanganan |
|---|---|---|---|
| 1 | Pemilik lahan belum sempat memberi data atau penilaian | Jadwal mundur | Menyiapkan lembar pengumpulan data yang singkat dan memakai data contoh sementara |
| 2 | Pemilik kurang terbiasa memakai ponsel atau aplikasi | Sistem tidak dipakai | Tampilan sederhana, langkah demi langkah, dan pendampingan saat uji coba |
| 3 | Sinyal internet lemah di lahan | Data tidak tersimpan | Mencatat saat berada di tempat bersinyal dan menyimpan data di basis data lokal |
| 4 | Kehilangan data | Catatan keuangan hilang | Mencadangkan berkas basis data secara berkala |
| 5 | Kesalahan input angka | Laporan laba rugi keliru | Validasi input, angka terbilang, dan fitur ubah atau hapus catatan |
