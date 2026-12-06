# BAB IV PERANCANGAN SISTEM

## 4.1 Diagram Use Case

Use case diagram menggambarkan siapa saja pengguna sistem dan fungsi apa saja yang dapat mereka jalankan. Sistem ini memiliki dua aktor, yaitu Admin dan Pemilik Kebun, seperti terlihat pada Gambar 4.1.

::gambar assets/02-use-case.png | Gambar 4.1 Use Case Diagram Sistem Informasi Manajemen Keuangan Usaha Tani

Pembagian tugas kedua aktor dibuat tegas. Admin hanya menyiapkan dan merawat sistem, yaitu mengatur akun dan data petak lahan yang jarang berubah. Seluruh pekerjaan harian di kebun, mulai dari mencatat sampai membaca laporan, dilakukan oleh Pemilik Kebun. Dengan begitu menu yang dilihat pemilik tetap singkat dan mudah dipahami. Penjelasan setiap aktor disajikan pada Tabel 4.1.

::tabel Tabel 4.1 Deskripsi Aktor

| No | Aktor | Peran | Deskripsi |
|---|---|---|---|
| 1 | Admin | Penyiap sistem | Mengelola akun pengguna dan data petak lahan. Tidak melihat maupun mengubah catatan keuangan kebun. |
| 2 | Pemilik Kebun | Pengelola usaha tani | Mencatat serta mengubah atau menghapus catatan pengeluaran, hasil panen, dan penjualan, mengatur musim tanam dan harga harian, serta melihat dashboard dan laporan untung rugi. |

Penjelasan setiap use case disajikan pada Tabel 4.2.

::tabel Tabel 4.2 Deskripsi Use Case

| No | Use Case | Aktor | Deskripsi |
|---|---|---|---|
| 1 | Login | Admin, Pemilik Kebun | Masuk ke sistem menggunakan nama pengguna dan kata sandi. Setelah masuk, menu yang tampil menyesuaikan aktor. |
| 2 | Kelola Pengguna | Admin | Menambah akun Pemilik Kebun dan menghapus akun yang tidak dipakai. Catatan yang pernah dibuat suatu akun tetap tersimpan setelah akunnya dihapus. |
| 3 | Kelola Petak Lahan | Admin | Mengisi luas petak utama dan petak pisang sebagai dasar pembagian biaya bersama. |
| 4 | Catat Pengeluaran | Pemilik Kebun | Mencatat biaya seperti benih, pupuk, obat hama, dan upah buruh. Setiap biaya diberi sifat (dibayar uang atau tenaga sendiri) dan dikaitkan ke musim tanam, kebun pisang, atau seluruh lahan. |
| 5 | Catat Hasil Panen | Pemilik Kebun | Mencatat jumlah panen (kg) pada musim tanam atau kebun pisang. |
| 6 | Catat Penjualan ke Pengepul | Pemilik Kebun | Mencatat jumlah yang dijual, harga per kg, dan nama pengepul. |
| 7 | Update Harga Harian | Pemilik Kebun | Memasukkan harga dari pengepul pada hari itu untuk setiap komoditas. |
| 8 | Kelola Musim Tanam | Pemilik Kebun | Membuka musim tanam baru (padi atau jagung) beserta tanggal mulai, lalu menutupnya setelah panen. |
| 9 | Lihat Dashboard | Pemilik Kebun | Melihat ringkasan biaya musim berjalan, harga hari ini, dan selisihnya dengan HPP. |
| 10 | Lihat Laporan Laba Rugi | Pemilik Kebun | Melihat penerimaan, biaya, pendapatan, R/C ratio, dan HPP per komoditas atau per musim tanam. |
| 11 | Hitung HPP, R/C, dan Alokasi Biaya Bersama | Sistem (include) | Proses otomatis yang selalu dijalankan saat dashboard atau laporan dibuka, menggunakan rumus (2.1)–(2.8). |
| 12 | Cetak Laporan | Pemilik Kebun (extend) | Fungsi pilihan untuk mengunduh laporan laba rugi dalam bentuk PDF. |
| 13 | Ubah Catatan | Pemilik Kebun (extend) | Fungsi pilihan untuk memperbaiki catatan pengeluaran, hasil panen, atau penjualan yang salah. Formulir terbuka dengan nilai lama sudah terisi, dan laporan dihitung ulang setelah disimpan. |
| 14 | Hapus Catatan | Pemilik Kebun (extend) | Fungsi pilihan untuk menghapus catatan yang salah setelah pemilik menyetujui pertanyaan konfirmasi. Laporan dihitung ulang setelah catatan dihapus. |

Relasi «include» menunjukkan proses yang **selalu** dijalankan, sedangkan «extend» menunjukkan proses **pilihan**. Perhitungan HPP dan R/C selalu dilakukan setiap kali dashboard atau laporan dibuka, sedangkan mencetak laporan hanya dilakukan apabila pemilik membutuhkannya. Dengan alasan yang sama, Ubah Catatan dan Hapus Catatan berelasi «extend» terhadap ketiga use case pencatatan (pengeluaran, hasil panen, dan penjualan) karena hanya dijalankan ketika pemilik menemukan catatan yang salah.

## 4.2 Diagram Activity

Activity diagram memperlihatkan alur kerja di dalam sebuah use case secara berurutan, dari tindakan pengguna hingga tanggapan sistem. Setiap diagram dibagi menjadi dua lajur: lajur kiri berisi kegiatan pengguna, sedangkan lajur kanan berisi proses yang dijalankan sistem. Penelitian ini menyajikan empat activity diagram, yaitu login sebagai pintu masuk sistem dan tiga diagram lain yang masing-masing menjawab satu rumusan masalah.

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
