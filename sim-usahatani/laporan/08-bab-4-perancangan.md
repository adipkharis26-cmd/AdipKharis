# BAB IV PERANCANGAN SISTEM

Sistem yang dirancang dalam penelitian ini diberi nama *Catat Tuai*. Kata *tuai* berarti memetik hasil panen, sehingga nama ini menggambarkan kegunaan sistem, yaitu mencatat biaya dan hasil panen sampai terlihat untung atau ruginya.

## 4.1 Diagram Use Case

Use case diagram dipakai untuk menunjukkan siapa yang memakai sistem dan apa saja yang bisa mereka lakukan. Ada dua pengguna (aktor), yaitu Admin dan Pemilik Kebun. Tugas keduanya dipisah supaya jelas, sehingga diagramnya juga dibuat sendiri-sendiri. Dengan pembagian ini, menu yang dilihat pemilik menjadi sedikit dan mudah dimengerti.

### 4.1.1 Use Case Admin

Admin hanya menyiapkan sistem, yaitu mengurus akun dan data luas petak. Admin tidak dapat melihat atau mengubah catatan keuangan kebun.

::gambar assets/02-use-case-admin.png | Gambar 4.1 Use Case Diagram Admin

Penjelasan use case Admin:

1. **Login.** Admin masuk ke sistem dengan nama pengguna dan kata sandi. Menu yang muncul sesuai dengan perannya.
2. **Kelola Pengguna.** Admin menambah akun Pemilik Kebun dan menghapus akun yang tidak dipakai lagi. Catatan dari akun yang dihapus tetap tersimpan.
3. **Kelola Petak Lahan.** Admin mengisi luas petak utama dan petak pisang. Luas ini dipakai untuk membagi biaya yang dipakai bersama.

### 4.1.2 Use Case Pemilik Kebun

Pemilik Kebun mengerjakan pekerjaan sehari-hari di kebun, dari mencatat sampai membaca laporan untung rugi.

::gambar assets/02-use-case-pemilik.png | Gambar 4.2 Use Case Diagram Pemilik Kebun

Penjelasan use case Pemilik Kebun:

1. **Login.** Pemilik masuk ke sistem dengan nama pengguna dan kata sandi.
2. **Catat Pengeluaran.** Mencatat uang yang keluar, misalnya untuk benih, pupuk, obat, dan upah buruh. Biaya ditandai dibayar uang atau tenaga sendiri, lalu dikaitkan ke satu tanaman atau ke seluruh lahan.
3. **Catat Hasil Panen.** Mencatat berapa kilogram yang dipanen dari suatu tanaman.
4. **Catat Penjualan ke Pengepul.** Mencatat berapa kilogram yang dijual, harganya per kilogram, dan nama pengepulnya.
5. **Update Harga Harian.** Mengisi harga dari pengepul pada hari itu untuk tiap tanaman.
6. **Kelola Musim Tanam.** Memulai musim tanam baru (padi atau jagung) dan menutupnya setelah panen selesai.
7. **Lihat Dashboard.** Melihat ringkasan biaya musim ini, harga hari ini, dan perbandingannya dengan biaya produksi per kilogram.
8. **Lihat Laporan Laba Rugi.** Melihat hasil jual, biaya, untung, dan biaya produksi per kilogram untuk tiap tanaman atau musim.
9. **Hitung Biaya dan Untung Otomatis** (include). Perhitungan yang selalu berjalan ketika dashboard atau laporan dibuka, memakai rumus (2.1)–(2.8).
10. **Cetak Laporan** (extend). Pilihan tambahan untuk mengunduh laporan dalam bentuk PDF.
11. **Ubah Catatan** (extend). Pilihan tambahan untuk memperbaiki catatan yang salah. Formulir sudah berisi data lama, dan laporan dihitung ulang setelah disimpan.
12. **Hapus Catatan** (extend). Pilihan tambahan untuk membuang catatan yang salah setelah pemilik menyetujui konfirmasi. Laporan dihitung ulang setelah itu.

## 4.2 Diagram Activity

Activity diagram memperlihatkan alur kerja di dalam sebuah use case secara berurutan, dari tindakan pengguna hingga tanggapan sistem. Setiap diagram dibagi menjadi dua lajur: lajur kiri berisi kegiatan pengguna, sedangkan lajur kanan berisi proses yang dijalankan sistem. Setiap use case pada Gambar 4.2 dan 4.2 memiliki satu activity diagram, sehingga ada tiga belas diagram. Empat yang utama dibahas di bawah ini. Use case Hitung Biaya dan Untung Otomatis tidak digambar tersendiri karena prosesnya sudah tampak di dalam diagram Lihat Dashboard dan Lihat Laporan Laba Rugi.

### 4.2.1 Activity Diagram Login

Login menjadi langkah awal sebelum pengguna dapat memakai fungsi lain di dalam sistem.

::gambar assets/06-activity-login.png | Gambar 4.3 Activity Diagram Login

Pengguna membuka halaman login lalu memasukkan nama pengguna dan kata sandi. Sistem mencocokkan data tersebut dengan data yang tersimpan. Bila tidak cocok, sistem memberi tahu bahwa login gagal dan pengguna diminta mengisi ulang. Bila cocok, sistem membuka dashboard yang menunya disesuaikan dengan peran pengguna, yaitu Admin atau Pemilik Kebun.

### 4.2.2 Activity Diagram Catat Pengeluaran

Diagram ini menjawab rumusan masalah pertama tentang pencatatan transaksi per komoditas dan per musim tanam.

::gambar assets/03-activity-catat-pengeluaran.png | Gambar 4.4 Activity Diagram Catat Pengeluaran

Alur dimulai ketika pemilik memilih menu Catat Pengeluaran dan sistem menyiapkan formulir isian. Pemilik kemudian melengkapi tanggal, jenis biaya, nominal, sifat biaya (tunai atau diperhitungkan), serta tujuan pembebanannya, yakni musim tanam, petak pisang, atau biaya bersama. Saat tombol Simpan ditekan, sistem memeriksa apakah semua isian sudah terisi. Isian yang belum lengkap membuat sistem menampilkan pemberitahuan dan pemilik kembali ke formulir, sedangkan isian yang lengkap langsung disimpan lalu sistem menampilkan pesan berhasil.

### 4.2.3 Activity Diagram Update Harga Harian

Diagram ini menjawab rumusan masalah kedua tentang pencatatan harga jual harian sebagai acuan nilai jual.

::gambar assets/04-activity-update-harga.png | Gambar 4.5 Activity Diagram Update Harga Harian

Pemilik membuka menu Catat lalu memilih Harga hari ini, kemudian sistem memperlihatkan harga terakhir yang tercatat untuk padi, jagung, dan pisang. Pemilik memasukkan harga yang diperoleh dari pengepul pada hari itu kemudian menyimpannya. Sistem merekam harga tersebut bersama tanggalnya dan menghitung selisihnya terhadap HPP menggunakan rumus (2.7). Apabila harga berada di atas HPP, sistem menampilkan besar keuntungan per kilogram; apabila berada di bawahnya, sistem memberikan peringatan bahwa harga belum menutup modal.

### 4.2.4 Activity Diagram Lihat Laporan Laba Rugi

Diagram ini menjawab rumusan masalah ketiga tentang penyajian HPP, pendapatan, R/C *ratio*, dan laporan laba rugi.

::gambar assets/05-activity-laporan-laba-rugi.png | Gambar 4.6 Activity Diagram Lihat Laporan Laba Rugi

Pemilik memilih menu Laporan dan menentukan komoditas serta periode yang ingin dilihat. Sistem lalu mengumpulkan data pengeluaran, panen, dan penjualan pada periode itu, membagi biaya bersama dengan rumus (2.8), serta menghitung TC, TR, pendapatan, R/C *ratio*, dan HPP. Hasil perhitungan ditampilkan dalam bentuk laporan laba rugi. Pemilik dapat memilih untuk mencetak laporan, sehingga sistem membuat file PDF untuk diunduh, atau langsung mengakhiri proses tanpa mencetak.

Sembilan use case lainnya memiliki alur yang lebih sederhana. Diagramnya disajikan pada Lampiran 2 agar bab ini tetap ringkas, dan seluruhnya juga tersedia dalam satu berkas draw.io. Ringkasan alurnya:

1. **Kelola Pengguna (L2.1).** Admin membuka menu, mengisi akun baru atau memilih akun yang dihapus, sistem memeriksa lalu menyimpan.
2. **Kelola Petak Lahan (L2.2).** Admin mengisi luas petak, sistem memeriksa angkanya lalu menyimpan.
3. **Catat Hasil Panen (L2.3).** Pemilik memilih tanaman, mengisi kilogram dan tanggal, sistem memeriksa lalu menyimpan.
4. **Catat Penjualan ke Pengepul (L2.4).** Sama dengan catat panen, ditambah harga per kilogram dan nama pengepul.
5. **Kelola Musim Tanam (L2.5).** Pemilik memulai musim baru atau menutup musim yang selesai, sistem memeriksa lalu menyimpan.
6. **Lihat Dashboard (L2.6).** Sistem mengambil data, menghitung biaya dan untung otomatis, lalu menampilkan ringkasan.
7. **Cetak Laporan (L2.7).** Pemilik menekan Cetak, sistem membuat berkas PDF untuk diunduh.
8. **Ubah Catatan (L2.8).** Pemilik memilih catatan, memperbaiki isian di formulir yang sudah terisi, sistem menyimpan dan menghitung ulang laporan.
9. **Hapus Catatan (L2.9).** Pemilik memilih catatan, sistem meminta konfirmasi, bila setuju catatan dihapus dan laporan dihitung ulang.

## 4.3 Tampilan Antarmuka Pengguna

Antarmuka dirancang di Figma sebagai web responsif, yaitu satu rancangan yang menyesuaikan diri dengan dua ukuran layar. Pada HP (360 piksel), isi disusun dalam satu kolom dengan menu di bagian bawah agar mudah dijangkau ibu jari saat mencatat di lahan. Pada komputer (1280 piksel), menu berpindah ke sisi kiri dan isi dibagi menjadi beberapa kolom sehingga ringkasan dan tabel dapat dibaca sekaligus. Gaya visual dibuat sederhana: latar abu kehijauan, kartu putih bersudut bulat, satu warna utama hijau daun, huruf Plus Jakarta Sans, serta label status berbentuk pil berwarna hijau untuk harga di atas modal dan cokelat untuk harga di bawah modal. Rancangan Figma tersebut kemudian diwujudkan menjadi prototipe web, dan gambar pada subbab ini diambil langsung dari prototipe itu. Setiap gambar menampilkan versi komputer di kiri dan versi HP di kanan.

Agar mudah dipakai oleh pemilik yang tidak terbiasa dengan aplikasi, menu utama dibatasi menjadi empat, yaitu Beranda, Catat, Laporan, dan Akun. Semua kegiatan mencatat dikumpulkan di menu Catat, termasuk use case Update Harga Harian yang tampil sebagai pilihan Harga hari ini. Istilah ilmiah juga diganti dengan bahasa sehari-hari petani, misalnya pendapatan ditulis sebagai untung dan HPP ditulis sebagai modal per kilo.

### 4.3.1 Halaman Login

::gambar assets/07-ui-login.png | Gambar 4.7 Tampilan Halaman Login

Halaman login hanya memuat logo, nama sistem (*Catat Tuai*), dua isian, dan tombol Masuk agar pengguna langsung tahu apa yang harus dilakukan.

### 4.3.2 Halaman Dashboard

::gambar assets/08-ui-dashboard.png | Gambar 4.8 Tampilan Halaman Dashboard

Beranda dibuka dengan sapaan dan tanggal hari ini. Kartu hijau memperlihatkan untung musim yang lalu, jumlah panen, dan modal per kilo, disertai tautan ke laporan. Di sebelahnya terdapat tombol Catat yang besar dan kartu musim yang sedang berjalan beserta modal yang sudah keluar. Bagian bawah memuat harga pengepul hari ini untuk tiap tanaman dengan label Untung atau Rugi per kilogram. Jika harga hari ini belum diisi, sistem menampilkan pengingat. Bagi pengguna baru, Beranda juga menampilkan tiga langkah awal: membuka musim tanam, mencatat uang keluar pertama, dan mengisi harga.

### 4.3.3 Halaman Catat Pengeluaran

::gambar assets/09-ui-catat-pengeluaran.png | Gambar 4.9 Tampilan Halaman Catat Pengeluaran

Pencatatan dibuat satu pertanyaan per layar. Langkah pertama menanyakan untuk apa uangnya, dan pemilik cukup menekan salah satu kotak bergambar, misalnya Benih, Pupuk, atau Tenaga sendiri. Langkah berikutnya menanyakan jumlah rupiah, cara pembayaran, tanaman yang dibiayai, dan tanggal. Tautan Salah catat? di bagian bawah membawa pemilik ke catatan sebelumnya bila ada data yang perlu diperbaiki.

### 4.3.4 Halaman Update Harga Harian

::gambar assets/10-ui-harga-harian.png | Gambar 4.10 Tampilan Halaman Update Harga Harian

Halaman ini dibuka dari menu Catat. Pemilik lebih dulu memilih tanggal (hari ini, kemarin, atau tanggal lain), lalu mengisi harga per kilogram untuk tiap tanaman. Harga terakhir ditampilkan sebagai pembanding. Selama pemilik mengetik, label di bawah kotak harga langsung berubah menjadi Untung atau Rugi per kilogram dibandingkan modal per kilo. Riwayat harga hari-hari sebelumnya dapat dibuka di bagian bawah.

### 4.3.5 Halaman Laporan Laba Rugi

::gambar assets/11-ui-laporan.png | Gambar 4.11 Tampilan Halaman Laporan Laba Rugi

Laporan dibuka dengan untung musim ini dan status kelayakan. R/C *ratio* disampaikan dalam kalimat sehari-hari, misalnya "setiap Rp100 modal kembali jadi Rp129". Di bawahnya terdapat tiga angka utama, yaitu uang masuk dari penjualan, modal yang keluar, dan modal per kilo, lalu rincian biaya dan batang yang menunjukkan untuk apa saja modal dipakai. Istilah ilmiah (TR, TC, π, R/C, HPP, dan BEP) tetap tersedia pada bagian yang dapat dibuka untuk keperluan laporan ilmiah. Tombol Unduh PDF dipakai untuk mencetak laporan.

### 4.3.6 Halaman Catatan Sebelumnya, Ubah, dan Hapus

Halaman Catatan Sebelumnya dibuka dari menu Catat melalui pilihan Salah catat?. Catatan dikelompokkan menjadi uang keluar, hasil panen, hasil dijual, dan harga. Setiap catatan memiliki tombol Ubah dan Hapus. Pada HP, kedua tombol diletakkan di bawah teks catatan agar tidak berdesakan.

::gambar assets/12-ui-catatan-sebelumnya.png | Gambar 4.12 Tampilan Halaman Catatan Sebelumnya

Tombol Ubah membuka formulir yang sudah berisi data lama, lengkap dengan keterangan isi catatan saat ini. Pemilik cukup memperbaiki bagian yang salah lalu menekan Simpan perubahan.

::gambar assets/13-ui-ubah-catatan.png | Gambar 4.13 Tampilan Halaman Ubah Catatan

Tombol Hapus lebih dulu menampilkan kotak konfirmasi yang menyebutkan catatan yang akan dihapus, agar catatan tidak hilang karena salah tekan. Setelah pemilik memilih Ya, hapus, laporan dihitung ulang.

::gambar assets/14-ui-hapus-catatan.png | Gambar 4.14 Tampilan Konfirmasi Hapus Catatan

### 4.3.7 Halaman Catat Hasil Dijual

Halaman ini dipakai mencatat penjualan ke pengepul. Jumlah kilogram dan harga per kilogram diisi, lalu sistem langsung menampilkan total uang yang diterima.

::gambar assets/15-ui-catat-dijual.png | Gambar 4.15 Tampilan Halaman Catat Hasil Dijual

Layar lain untuk use case yang tersisa, misalnya Catat Hasil Panen, Kelola Musim Tanam, Kelola Pengguna, Kelola Petak Lahan, dan Cetak Laporan, dibuat dengan gaya yang sama dan tersedia pada prototipe web maupun berkas Figma.
