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

Pengembangan memakai perangkat lunak gratis, yaitu Python, Flask, SQLite, draw.io, dan Figma versi gratis, serta laptop dan ponsel milik pribadi, sehingga tidak ada biaya perangkat. Biaya yang timbul diperkirakan Rp500.000 **[cek: sesuaikan dengan pengeluaran sebenarnya]** dengan rincian sebagai berikut:

1. Transportasi ke lahan untuk observasi, wawancara, dan uji coba sebesar Rp150.000.
2. Kuota internet selama penelitian sebesar Rp150.000.
3. Cetak dan penjilidan laporan sebesar Rp100.000.
4. Dana cadangan untuk kebutuhan tak terduga sebesar Rp100.000.

### c. Penjadwalan

Penelitian direncanakan berlangsung delapan minggu mengikuti tahapan *prototyping* **[cek: sesuaikan dengan kalender perkuliahan]** dengan urutan sebagai berikut:

1. Minggu ke-1: menentukan judul dan batasan masalah serta mempelajari jurnal.
2. Minggu ke-2: melakukan observasi dan wawancara dengan pemilik lahan.
3. Minggu ke-3: membuat *use case diagram* dan *activity diagram*.
4. Minggu ke-4: merancang tampilan di Figma.
5. Minggu ke-5 dan ke-6: membuat purwarupa web, mengujikannya kepada pemilik lahan, lalu memperbaikinya.
6. Minggu ke-7: menguji fungsi sistem.
7. Minggu ke-8: menyusun BAB V dan merampungkan laporan.

### d. Manajemen Risiko

Beberapa risiko yang mungkin terjadi beserta cara menanganinya adalah sebagai berikut:

1. Pemilik lahan belum sempat memberi data atau penilaian sehingga jadwal mundur. Penanganannya adalah menyiapkan lembar isian data yang singkat dan memakai data contoh sementara.
2. Pemilik lahan kurang terbiasa memakai ponsel sehingga sistem tidak dipakai. Penanganannya adalah membuat tampilan sederhana dengan langkah demi langkah serta mendampingi saat uji coba.
3. Sinyal internet di lahan lemah sehingga data gagal tersimpan. Penanganannya adalah mencatat saat berada di tempat yang bersinyal.
4. Data hilang sehingga catatan keuangan ikut hilang. Penanganannya adalah menyalin berkas basis data secara berkala.
5. Salah memasukkan angka sehingga laporan untung rugi keliru. Penanganannya adalah pemeriksaan isian, penampilan angka dalam bentuk kata (terbilang), serta fitur ubah dan hapus catatan.
