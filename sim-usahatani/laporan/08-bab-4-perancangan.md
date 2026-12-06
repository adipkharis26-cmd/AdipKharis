# BAB IV PERANCANGAN SISTEM

## 4.1 Diagram Use Case

Use case diagram dipakai untuk menunjukkan siapa yang memakai sistem dan apa saja yang bisa mereka lakukan. Ada dua pengguna (aktor) dalam sistem ini, yaitu Admin dan Pemilik Kebun, sebagaimana tampak pada Gambar 4.1.

::gambar assets/02-use-case.png | Gambar 4.1 Use Case Diagram Sistem Informasi Manajemen Keuangan Usaha Tani

Tugas kedua aktor dipisah supaya jelas. Admin hanya menyiapkan sistem, yaitu mengurus akun dan data luas petak. Pekerjaan sehari-hari di kebun, dari mencatat sampai membaca laporan, dikerjakan Pemilik Kebun. Dengan pembagian ini, menu yang dilihat pemilik menjadi sedikit dan mudah dimengerti. Rincian kedua aktor ada pada Tabel 4.1.

::tabel Tabel 4.1 Deskripsi Aktor

| No | Aktor | Peran | Deskripsi |
|---|---|---|---|
| 1 | Admin | Menyiapkan sistem | Mengurus akun pengguna dan data petak. Tidak dapat melihat atau mengubah catatan keuangan kebun. |
| 2 | Pemilik Kebun | Mengelola usaha tani | Mencatat pengeluaran, hasil panen, dan penjualan, memperbaiki atau menghapus catatan yang salah, mengatur musim tanam dan harga harian, serta membaca laporan untung rugi. |

Fungsi yang disediakan sistem dijelaskan pada Tabel 4.2.

::tabel Tabel 4.2 Deskripsi Use Case

| No | Use Case | Aktor | Deskripsi |
|---|---|---|---|
| 1 | Login | Admin, Pemilik Kebun | Masuk ke sistem dengan nama pengguna dan kata sandi. Menu yang muncul sesuai dengan aktornya. |
| 2 | Kelola Pengguna | Admin | Menambah akun Pemilik Kebun dan menghapus akun yang tidak dipakai lagi. Catatan dari akun yang dihapus tetap tersimpan. |
| 3 | Kelola Petak Lahan | Admin | Mengisi luas petak utama dan petak pisang. Luas ini dipakai untuk membagi biaya yang dipakai bersama. |
| 4 | Catat Pengeluaran | Pemilik Kebun | Mencatat uang yang keluar, misalnya untuk benih, pupuk, obat, dan upah buruh. Biaya ditandai dibayar uang atau tenaga sendiri, lalu dikaitkan ke satu tanaman atau ke seluruh lahan. |
| 5 | Catat Hasil Panen | Pemilik Kebun | Mencatat berapa kilogram yang dipanen dari suatu tanaman. |
| 6 | Catat Penjualan ke Pengepul | Pemilik Kebun | Mencatat berapa kilogram yang dijual, harganya per kilogram, dan nama pengepulnya. |
| 7 | Update Harga Harian | Pemilik Kebun | Mengisi harga dari pengepul pada hari itu untuk tiap tanaman. |
| 8 | Kelola Musim Tanam | Pemilik Kebun | Memulai musim tanam baru (padi atau jagung) dan menutupnya setelah panen selesai. |
| 9 | Lihat Dashboard | Pemilik Kebun | Melihat ringkasan biaya musim ini, harga hari ini, dan perbandingannya dengan biaya produksi per kilogram. |
| 10 | Lihat Laporan Laba Rugi | Pemilik Kebun | Melihat hasil jual, biaya, untung, dan biaya produksi per kilogram untuk tiap tanaman atau musim. |
| 11 | Hitung Biaya dan Untung Otomatis | Sistem (include) | Perhitungan otomatis yang selalu berjalan ketika dashboard atau laporan dibuka, memakai rumus (2.1)–(2.8). |
| 12 | Cetak Laporan | Pemilik Kebun (extend) | Pilihan tambahan untuk mengunduh laporan dalam bentuk PDF. |
| 13 | Ubah Catatan | Pemilik Kebun (extend) | Pilihan tambahan untuk memperbaiki catatan yang salah. Formulir sudah berisi data lama, dan laporan dihitung ulang setelah disimpan. |
| 14 | Hapus Catatan | Pemilik Kebun (extend) | Pilihan tambahan untuk membuang catatan yang salah setelah pemilik menyetujui konfirmasi. Laporan dihitung ulang setelah itu. |

## 4.2 Diagram Activity

Activity diagram memperlihatkan alur kerja di dalam sebuah use case secara berurutan, dari tindakan pengguna hingga tanggapan sistem. Setiap diagram dibagi menjadi dua lajur: lajur kiri berisi kegiatan pengguna, sedangkan lajur kanan berisi proses yang dijalankan sistem. Setiap use case pada Gambar 4.1 memiliki satu activity diagram, sehingga ada tiga belas diagram. Empat yang utama dibahas di bawah ini. Use case Hitung Biaya dan Untung Otomatis tidak digambar tersendiri karena prosesnya sudah tampak di dalam diagram Lihat Dashboard dan Lihat Laporan Laba Rugi.

### 4.2.1 Activity Diagram Login

Login menjadi langkah awal sebelum pengguna dapat memakai fungsi lain di dalam sistem.

::gambar assets/06-activity-login.png | Gambar 4.2 Activity Diagram Login

Pengguna membuka halaman login lalu memasukkan nama pengguna dan kata sandi. Sistem mencocokkan data tersebut dengan data yang tersimpan. Bila tidak cocok, sistem memberi tahu bahwa login gagal dan pengguna diminta mengisi ulang. Bila cocok, sistem membuka dashboard yang menunya disesuaikan dengan peran pengguna, yaitu Admin atau Pemilik Kebun.

### 4.2.2 Activity Diagram Catat Pengeluaran

Diagram ini menjawab rumusan masalah pertama tentang pencatatan transaksi per komoditas dan per musim tanam.

::gambar assets/03-activity-catat-pengeluaran.png | Gambar 4.3 Activity Diagram Catat Pengeluaran

Alur dimulai ketika pemilik memilih menu Catat Pengeluaran dan sistem menyiapkan formulir isian. Pemilik kemudian melengkapi tanggal, jenis biaya, nominal, sifat biaya (tunai atau diperhitungkan), serta tujuan pembebanannya, yakni musim tanam, petak pisang, atau biaya bersama. Saat tombol Simpan ditekan, sistem memeriksa apakah semua isian sudah terisi. Isian yang belum lengkap membuat sistem menampilkan pemberitahuan dan pemilik kembali ke formulir, sedangkan isian yang lengkap langsung disimpan lalu sistem menampilkan pesan berhasil.

### 4.2.3 Activity Diagram Update Harga Harian

Diagram ini menjawab rumusan masalah kedua tentang pencatatan harga jual harian sebagai acuan nilai jual.

::gambar assets/04-activity-update-harga.png | Gambar 4.4 Activity Diagram Update Harga Harian

Pemilik memilih menu Harga Harian, lalu sistem memperlihatkan harga terakhir yang tercatat untuk padi, jagung, dan pisang. Pemilik memasukkan harga yang diperoleh dari pengepul pada hari itu kemudian menyimpannya. Sistem merekam harga tersebut bersama tanggalnya dan menghitung selisihnya terhadap HPP menggunakan rumus (2.7). Apabila harga berada di atas HPP, sistem menampilkan besar keuntungan per kilogram; apabila berada di bawahnya, sistem memberikan peringatan bahwa harga belum menutup modal.

### 4.2.4 Activity Diagram Lihat Laporan Laba Rugi

Diagram ini menjawab rumusan masalah ketiga tentang penyajian HPP, pendapatan, R/C ratio, dan laporan laba rugi.

::gambar assets/05-activity-laporan-laba-rugi.png | Gambar 4.5 Activity Diagram Lihat Laporan Laba Rugi

Pemilik memilih menu Laporan dan menentukan komoditas serta periode yang ingin dilihat. Sistem lalu mengumpulkan data pengeluaran, panen, dan penjualan pada periode itu, membagi biaya bersama dengan rumus (2.8), serta menghitung TC, TR, pendapatan, R/C ratio, dan HPP. Hasil perhitungan ditampilkan dalam bentuk laporan laba rugi. Pemilik dapat memilih untuk mencetak laporan, sehingga sistem membuat file PDF untuk diunduh, atau langsung mengakhiri proses tanpa mencetak.

Sembilan use case lainnya memiliki alur yang lebih sederhana. Diagramnya disajikan pada Lampiran 2 agar bab ini tetap ringkas, dan seluruhnya juga tersedia dalam satu berkas draw.io. Ringkasannya ada pada Tabel 4.3.

::tabel Tabel 4.3 Ringkasan Activity Diagram Lainnya

| No | Use Case | Alur singkat | Gambar |
|---|---|---|---|
| 1 | Kelola Pengguna | Admin membuka menu, mengisi akun baru atau memilih akun yang dihapus, sistem memeriksa lalu menyimpan | L2.1 |
| 2 | Kelola Petak Lahan | Admin mengisi luas petak, sistem memeriksa angkanya lalu menyimpan | L2.2 |
| 3 | Catat Hasil Panen | Pemilik memilih tanaman, mengisi kilogram dan tanggal, sistem memeriksa lalu menyimpan | L2.3 |
| 4 | Catat Penjualan ke Pengepul | Sama dengan catat panen, ditambah harga per kilogram dan nama pengepul | L2.4 |
| 5 | Kelola Musim Tanam | Pemilik memulai musim baru atau menutup musim yang selesai, sistem memeriksa lalu menyimpan | L2.5 |
| 6 | Lihat Dashboard | Sistem mengambil data, menghitung biaya dan untung otomatis, lalu menampilkan ringkasan | L2.6 |
| 7 | Cetak Laporan | Pemilik menekan Cetak, sistem membuat berkas PDF untuk diunduh | L2.7 |
| 8 | Ubah Catatan | Pemilik memilih catatan, memperbaiki isian di formulir yang sudah terisi, sistem menyimpan dan menghitung ulang laporan | L2.8 |
| 9 | Hapus Catatan | Pemilik memilih catatan, sistem meminta konfirmasi, bila setuju catatan dihapus dan laporan dihitung ulang | L2.9 |

## 4.3 Tampilan Antarmuka Pengguna

Antarmuka dirancang di Figma sebagai web responsif, yaitu satu rancangan yang menyesuaikan diri dengan dua ukuran layar. Pada HP (360 piksel), isi disusun dalam satu kolom dengan menu di bagian bawah agar mudah dijangkau ibu jari saat mencatat di lahan. Pada komputer (1280 piksel), menu berpindah ke sisi kiri dan isi dibagi menjadi beberapa kolom sehingga ringkasan dan tabel dapat dibaca sekaligus. Gaya visual dibuat sederhana: latar abu kehijauan, kartu putih bersudut bulat, satu warna utama hijau daun, huruf Plus Jakarta Sans, serta label status berbentuk pil berwarna hijau untuk harga di atas modal dan cokelat untuk harga di bawah modal. Setiap gambar berikut menampilkan versi komputer di kiri dan versi HP di kanan. Agar muat pada menu, beberapa nama dipersingkat: use case Catat Pengeluaran tampil sebagai menu Catat Biaya, dan use case Update Harga Harian tampil sebagai menu Harga Hari Ini.

### 4.3.1 Halaman Login

::gambar assets/07-ui-login.png | Gambar 4.6 Tampilan Halaman Login

Halaman login hanya memuat logo, nama sistem, dua isian, dan tombol Masuk agar pengguna langsung tahu apa yang harus dilakukan.

### 4.3.2 Halaman Dashboard

::gambar assets/08-ui-dashboard.png | Gambar 4.7 Tampilan Halaman Dashboard

Bagian paling menonjol adalah kartu hijau berisi pendapatan musim terakhir beserta R/C ratio-nya. Di bawahnya tampil harga pengepul hari ini untuk setiap komoditas lengkap dengan selisihnya terhadap HPP, sehingga pemilik dapat menilai harga hanya dengan sekali lihat. Versi komputer menambahkan progres musim berjalan dan komposisi biaya.

### 4.3.3 Halaman Catat Pengeluaran

::gambar assets/09-ui-catat-pengeluaran.png | Gambar 4.8 Tampilan Halaman Catat Pengeluaran

Nominal biaya ditampilkan besar di bagian atas, sedangkan jenis biaya, cara pembayaran (tunai atau tenaga keluarga), dan tujuan biaya dipilih dengan menekan tombol pilihan tanpa mengetik. Pada komputer, daftar catatan terakhir ditampilkan di sisi kanan sebagai pengecekan.

### 4.3.4 Halaman Update Harga Harian

::gambar assets/10-ui-harga-harian.png | Gambar 4.9 Tampilan Halaman Update Harga Harian

Setiap komoditas memiliki satu kotak harga besar dengan harga kemarin sebagai pembanding. Label di bawahnya langsung menunjukkan apakah harga berada di atas atau di bawah modal. Versi komputer menambahkan tabel riwayat harga beberapa hari terakhir.

### 4.3.5 Halaman Laporan Laba Rugi

::gambar assets/11-ui-laporan.png | Gambar 4.10 Tampilan Halaman Laporan Laba Rugi

Laporan dibuka dengan pendapatan bersih dan status kelayakan, diikuti rincian penerimaan, biaya tunai, biaya diperhitungkan, bagian biaya bersama, R/C ratio, dan HPP. Batang komposisi biaya memperlihatkan porsi setiap jenis biaya, dan tombol Unduh PDF tersedia untuk mencetak laporan.
