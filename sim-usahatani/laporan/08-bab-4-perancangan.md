# BAB IV PERANCANGAN SISTEM

Sistem yang dirancang dalam penelitian ini diberi nama *Catat Tuai*. Kata *tuai* berarti memetik hasil panen, sehingga nama ini menggambarkan kegunaan sistem, yaitu mencatat biaya dan hasil panen sampai terlihat untung atau ruginya.

## 4.1 Diagram Use Case

*Use case diagram* dipakai untuk menunjukkan siapa yang memakai sistem dan apa saja yang bisa mereka lakukan. Ada dua pengguna (aktor), yaitu Admin dan Pemilik Kebun. Tugas keduanya dipisah supaya jelas, sehingga diagramnya juga dibuat sendiri-sendiri. Kotak batas sistem pada kedua diagram diberi label *Catat Tuai*, dan nama setiap *use case* dibuat sama dengan nama tombol atau menu di web agar mudah dicocokkan.

### 4.1.1 Use Case Admin

Admin hanya menyiapkan sistem, yaitu mengurus akun dan data luas petak. Admin tidak dapat melihat atau mengubah catatan keuangan kebun.

::gambar assets/02-use-case-admin.png | Gambar 4.1 Use Case Diagram Admin

Penjelasan *use case* Admin:

1. **Masuk.** Admin masuk ke sistem dengan nama pengguna dan kata sandi, lalu sistem membuka menu Pengguna.
2. **Kelola Pengguna.** Admin menambah akun Pemilik Kebun dan menghapus akun yang tidak dipakai lagi.
3. **Kelola Petak Lahan.** Admin mengisi luas petak utama dan petak pisang. Luas ini dipakai untuk membagi biaya yang dipakai bersama.

### 4.1.2 Use Case Pemilik Kebun

Pemilik Kebun mengerjakan pekerjaan sehari-hari di kebun, dari mencatat sampai membaca dan membagikan laporan untung rugi.

::gambar assets/02-use-case-pemilik.png | Gambar 4.2 Use Case Diagram Pemilik Kebun

Penjelasan *use case* Pemilik Kebun:

1. **Masuk.** Pemilik masuk ke sistem dengan nama pengguna dan kata sandi, lalu sistem membuka Beranda.
2. **Catat Uang Keluar.** Mencatat uang yang keluar, misalnya untuk pupuk, benih, obat hama, dan upah buruh, untuk satu tanaman atau untuk semua lahan. Jenis Tenaga keluarga otomatis dicatat sebagai biaya yang tidak dibayar dengan uang (biaya diperhitungkan).
3. **Catat Panen dan Jual.** Mencatat berapa kilogram yang dipanen. Bila hasilnya langsung dijual, harga per kilogram dan nama pembeli diisi pada langkah yang sama.
4. **Isi Harga Hari Ini.** Mengisi harga dari pengepul pada hari itu untuk tanaman yang harganya berubah.
5. **Kelola Musim Tanam.** Membuka musim tanam baru dan menutupnya setelah panen selesai.
6. **Lihat Beranda.** Melihat untung atau rugi musim ini seperti saldo rekening, ditambah uang masuk, modal, harga hari ini, dan riwayat terakhir.
7. **Lihat Laporan Untung Rugi.** Melihat uang masuk, modal, untung bersih, modal per kilo, dan rinciannya untuk tiap tanaman dan musim.
8. **Lihat Riwayat.** Melihat semua catatan yang diurutkan per tanggal, seperti mutasi rekening.
9. **Hitung Untung Rugi Otomatis** («*include*»). Perhitungan yang selalu berjalan ketika Beranda atau Laporan dibuka, memakai rumus (2.1) sampai (2.8).
10. **Bagikan Laporan** («*extend*»). Pilihan tambahan di halaman Laporan untuk mengunduh laporan sebagai PDF atau mengirim ringkasannya lewat WhatsApp.
11. **Ubah Catatan** («*extend*»). Pilihan tambahan di Riwayat untuk memperbaiki catatan yang salah. Formulir sudah berisi data lama, dan untung rugi dihitung ulang setelah disimpan.
12. **Hapus Catatan** («*extend*»). Pilihan tambahan di Riwayat untuk membuang catatan yang salah setelah pemilik menyetujui pertanyaan konfirmasi.

## 4.2 Diagram Activity

*Activity diagram* memperlihatkan alur kerja di dalam sebuah *use case* secara berurutan, dari tindakan pengguna hingga tanggapan sistem. Setiap diagram dibagi menjadi dua lajur: lajur kiri berisi kegiatan pengguna, sedangkan lajur kanan berisi proses yang dijalankan sistem. Ada tiga belas *activity diagram*, yaitu satu untuk setiap *use case* pada Gambar 4.1 dan Gambar 4.2. *Use case* Hitung Untung Rugi Otomatis tidak digambar tersendiri karena prosesnya sudah tampak di dalam diagram Lihat Beranda dan Lihat Laporan Untung Rugi. Lima diagram utama dibahas di bawah ini.

### 4.2.1 Activity Diagram Masuk

Masuk menjadi langkah awal sebelum pengguna dapat memakai fungsi lain di dalam sistem.

::gambar assets/act-01-masuk.png | Gambar 4.3 Activity Diagram Masuk

Pengguna membuka halaman Masuk lalu mengisi nama pengguna dan kata sandi. Sistem mencocokkan data tersebut dengan data yang tersimpan. Bila tidak cocok, sistem memberi tahu bahwa nama pengguna atau kata sandi salah dan pengguna diminta mengisi ulang. Bila cocok, sistem membuka halaman awal sesuai peran, yaitu Beranda untuk Pemilik Kebun dan menu Pengguna untuk Admin.

### 4.2.2 Activity Diagram Catat Uang Keluar

Diagram ini menjawab rumusan masalah pertama tentang pencatatan transaksi per komoditas dan per musim tanam.

::gambar assets/act-03-catat-uang-keluar.png | Gambar 4.4 Activity Diagram Catat Uang Keluar

Pemilik menekan tombol (+) lalu memilih Uang Keluar, kemudian sistem menampilkan pilihan tanaman dan jenis biaya. Pemilik memilih tanaman dan jenis biaya, lalu mengisi jumlah rupiah dan tanggal. Sistem menampilkan ringkasan agar pemilik dapat memeriksa isiannya sebelum menekan Simpan. Bila isian belum lengkap, sistem menampilkan pesan dan pemilik kembali mengisi jumlah. Bila lengkap, sistem menyimpan catatan. Jenis Tenaga keluarga otomatis dicatat sebagai biaya yang tidak dibayar dengan uang, sehingga pemilik tidak perlu memilih sifat biaya sendiri. Terakhir, sistem menampilkan bukti tersimpan beserta modal tanaman yang terbaru.

### 4.2.3 Activity Diagram Catat Panen dan Jual

Diagram ini juga menjawab rumusan masalah pertama, khususnya pencatatan hasil panen dan penjualan.

::gambar assets/act-04-catat-panen-jual.png | Gambar 4.5 Activity Diagram Catat Panen dan Jual

Pemilik menekan tombol (+) lalu memilih Panen & Jual, kemudian memilih tanaman dan mengisi berat panen serta tanggal. Pemilik lalu menjawab apakah hasil panen dijual sekarang. Bila ya, pemilik mengisi harga per kilogram, yang sudah terisi dengan harga hari ini, dan nama pembeli. Bila belum, langkah harga dilewati. Sistem menampilkan ringkasan, pemilik menekan Simpan, dan sistem memeriksa kelengkapan isian. Isian yang lengkap disimpan sebagai catatan panen, ditambah catatan penjualan bila dijual, lalu sistem menampilkan bukti tersimpan beserta modal per kilo yang terbaru.

### 4.2.4 Activity Diagram Isi Harga Hari Ini

Diagram ini menjawab rumusan masalah kedua tentang pencatatan harga jual harian sebagai acuan nilai jual.

::gambar assets/act-05-isi-harga.png | Gambar 4.6 Activity Diagram Isi Harga Hari Ini

Pemilik menekan tombol Harga di Beranda, lalu sistem menampilkan harga terakhir dan modal per kilo untuk padi, jagung, dan pisang. Pemilik mengisi harga per kilogram hanya untuk tanaman yang harganya berubah, memilih tanggal, lalu menekan Simpan harga. Bila belum ada harga yang diisi, sistem menampilkan pesan. Bila ada, sistem menyimpan harga beserta tanggalnya, lalu menampilkan untung atau rugi per kilogram dibandingkan modal per kilo dengan rumus (2.7).

### 4.2.5 Activity Diagram Lihat Laporan Untung Rugi

Diagram ini menjawab rumusan masalah ketiga tentang penyajian HPP, pendapatan, R/C *ratio*, dan laporan laba rugi per komoditas. Di web, laporan ini diberi nama Laporan Untung Rugi agar mudah dipahami petani.

::gambar assets/act-06-lihat-laporan.png | Gambar 4.7 Activity Diagram Lihat Laporan Untung Rugi

Pemilik membuka menu Laporan lalu memilih tanaman dan musim. Sistem mengambil catatan biaya, panen, dan penjualan pada musim itu, membagi biaya bersama dengan rumus (2.8), lalu menghitung biaya total, penerimaan, pendapatan, R/C *ratio*, HPP, dan titik impas dengan rumus (2.1) sampai (2.7). Hasilnya ditampilkan sebagai untung bersih, modal per kilo, dan rincian biaya.

Delapan *use case* lainnya memiliki alur yang lebih sederhana. Diagramnya disajikan pada Lampiran 2 agar bab ini tetap ringkas, dan seluruhnya juga tersedia dalam satu berkas draw.io. Ringkasan alurnya adalah sebagai berikut:

1. **Lihat Beranda (L2.1).** Sistem mengambil catatan musim yang berjalan, menghitung untung rugi otomatis, lalu menampilkan ringkasannya. Pemilik dapat memilih tab tanaman.
2. **Bagikan Laporan (L2.2).** Pemilik memilih Kirim WA, sehingga sistem membuka WhatsApp berisi ringkasan laporan, atau Unduh PDF, sehingga sistem menampilkan laporan siap cetak untuk disimpan sebagai PDF.
3. **Lihat Riwayat (L2.3).** Sistem menampilkan semua catatan per tanggal, dan pemilik dapat memilih tab tanaman.
4. **Ubah Catatan (L2.4).** Pemilik menekan catatan di Riwayat, memperbaiki isian di formulir yang sudah terisi, lalu sistem menyimpan dan menghitung ulang untung rugi.
5. **Hapus Catatan (L2.5).** Pemilik menekan Hapus catatan, sistem meminta konfirmasi, dan bila disetujui catatan dihapus lalu untung rugi dihitung ulang.
6. **Kelola Musim Tanam (L2.6).** Pemilik membuka musim baru atau menutup musim yang selesai, lalu sistem memeriksa dan menyimpannya.
7. **Kelola Pengguna (L2.7).** Admin mengisi akun baru atau memilih akun yang dihapus, lalu sistem memeriksa dan menyimpannya.
8. **Kelola Petak Lahan (L2.8).** Admin mengisi luas petak, lalu sistem memeriksa angkanya dan menyimpannya.

## 4.3 Tampilan Antarmuka Pengguna

Antarmuka dirancang di Figma sebagai web responsif, yaitu satu rancangan yang menyesuaikan diri dengan dua ukuran layar. Pada HP, isi disusun dalam satu kolom dengan menu di bagian bawah agar mudah dijangkau ibu jari saat mencatat di lahan. Pada komputer, menu berpindah ke sisi kiri dan isi dibagi menjadi dua kolom sehingga ringkasan dan rincian dapat dibaca sekaligus. Rancangan Figma tersebut kemudian diwujudkan menjadi purwarupa web, dan gambar pada subbab ini diambil langsung dari purwarupa itu. Gambar satu halaman menampilkan versi komputer di kiri dan versi HP di kanan, sedangkan gambar alur pencatatan menampilkan beberapa layar HP secara berurutan.

Gaya tampilan meniru aplikasi bank di ponsel yang sudah akrab bagi banyak orang. Angka utama di Beranda, yaitu untung atau rugi musim ini, ditampilkan besar seperti saldo rekening, dan daftar catatan ditampilkan seperti mutasi rekening. Warna utama adalah hijau sawah (#127A43) di atas latar putih kehijauan, uang masuk ditulis hijau, dan uang keluar ditulis jingga tanah (#C2410C). Huruf yang dipakai adalah Inter, dan ikon dibuat berupa garis sederhana, termasuk ikon khusus padi, jagung, dan pisang. Menu pemilik dibatasi menjadi Beranda, Laporan, Riwayat, dan Akun, ditambah tombol (+) Catat di tengah. Istilah ilmiah diganti dengan bahasa sehari-hari petani, misalnya pendapatan ditulis untung, biaya total ditulis modal, dan HPP ditulis modal per kilo.

### 4.3.1 Halaman Masuk

::gambar assets/ui-01-masuk.png | Gambar 4.8 Tampilan Halaman Masuk

Halaman Masuk hanya memuat logo, nama sistem (*Catat Tuai*), dua isian, dan tombol Masuk agar pengguna langsung tahu apa yang harus dilakukan.

### 4.3.2 Halaman Beranda

::gambar assets/ui-02-beranda.png | Gambar 4.9 Tampilan Halaman Beranda

Beranda dibuka dengan sapaan dan tab tanaman (Semua, Padi, Jagung, Pisang). Kartu hijau muda menampilkan untung atau rugi musim ini sebagai angka utama, disertai uang masuk dan modal. Angka tersebut dapat disembunyikan dengan ikon mata. Di bawahnya ada empat tombol cepat, yaitu Uang Keluar, Panen & Jual, Harga, dan Laporan, lalu pengingat harga hari ini dan riwayat catatan terakhir. Pada komputer, Beranda juga menampilkan untung per tanaman.

### 4.3.3 Halaman Catat Uang Keluar

::gambar assets/ui-03-catat-uang-keluar.png | Gambar 4.10 Tampilan Alur Catat Uang Keluar

Pencatatan dibuat bertahap dengan garis kemajuan di bagian atas. Layar pertama menanyakan tanaman dan untuk apa uangnya, dan pemilik cukup menekan salah satu pilihan berikon. Layar kedua menanyakan jumlah rupiah dengan tombol cepat (+10 rb, +50 rb, dan seterusnya) serta tanggal. Layar ketiga menampilkan ringkasan untuk diperiksa sebelum disimpan. Setelah disimpan, sistem menampilkan bukti seperti struk transfer, lengkap dengan modal tanaman yang terbaru.

### 4.3.4 Halaman Catat Panen dan Jual

::gambar assets/ui-04-catat-panen-jual.png | Gambar 4.11 Tampilan Alur Catat Panen dan Jual

Panen dan penjualan dicatat dalam satu alur. Setelah memilih tanaman, pemilik mengisi berat panen lalu menjawab apakah hasilnya dijual sekarang. Bila dijual, harga per kilogram sudah terisi dengan harga hari ini dan sistem langsung menghitung uang yang diterima. Bukti tersimpan menampilkan uang masuk dan modal per kilo yang terbaru.

### 4.3.5 Halaman Harga Hari Ini

::gambar assets/ui-05-isi-harga.png | Gambar 4.12 Tampilan Halaman Harga Hari Ini

Halaman ini dibuka dari tombol Harga di Beranda. Setiap tanaman menampilkan harga terakhir, modal per kilo, dan keterangan untung atau rugi setiap kilogram. Pemilik cukup mengisi harga tanaman yang berubah, memilih tanggal, lalu menekan Simpan harga. Riwayat harga sebelumnya ditampilkan di bagian bawah.

### 4.3.6 Halaman Laporan Untung Rugi

::gambar assets/ui-06-laporan.png | Gambar 4.13 Tampilan Halaman Laporan Untung Rugi

Laporan dibuka dengan tab tanaman dan pilihan musim. Kartu utama menampilkan untung bersih dan status kelayakan, sedangkan R/C *ratio* disampaikan dalam kalimat sehari-hari, misalnya "setiap Rp100 modal kembali jadi Rp129". Di bawahnya terdapat uang masuk, modal, modal per kilo, hasil panen, dan batang yang menunjukkan untuk apa saja modal dipakai. Bagian Rinciannya memuat perhitungan lengkap, termasuk bagian pajak dan biaya bersama serta panen minimal supaya tidak rugi. Istilah ilmiah (TR, TC, π, R/C, HPP, dan BEP) tersedia pada bagian yang dapat dibuka. Tombol Unduh PDF dan Kirim WA dipakai untuk membagikan laporan.

### 4.3.7 Halaman Riwayat

::gambar assets/ui-07-riwayat.png | Gambar 4.14 Tampilan Halaman Riwayat

Riwayat menampilkan semua catatan yang dikelompokkan per tanggal seperti mutasi rekening. Uang keluar ditulis dengan tanda minus berwarna jingga, sedangkan uang masuk ditulis dengan tanda plus berwarna hijau. Tab tanaman di bagian atas dipakai untuk menyaring catatan.

### 4.3.8 Halaman Ubah dan Hapus Catatan

::gambar assets/ui-08-ubah-hapus.png | Gambar 4.15 Tampilan Halaman Ubah dan Hapus Catatan

Catatan di Riwayat yang diketuk akan membuka formulir Ubah catatan yang sudah berisi data lama, lengkap dengan keterangan isi catatan saat ini. Tombol Hapus catatan lebih dulu menampilkan kotak konfirmasi yang menyebutkan catatan yang akan dihapus, agar catatan tidak hilang karena salah tekan.

### 4.3.9 Halaman Musim Tanam

::gambar assets/ui-09-musim.png | Gambar 4.16 Tampilan Halaman Musim Tanam

Halaman ini dibuka dari menu Akun. Bagian atas menampilkan daftar musim beserta statusnya, sedangkan bagian bawah dipakai untuk membuka musim baru dengan memilih tanaman, petak, dan tanggal mulai.

### 4.3.10 Halaman Admin

::gambar assets/ui-10-pengguna.png | Gambar 4.17 Tampilan Halaman Kelola Pengguna

::gambar assets/ui-11-petak.png | Gambar 4.18 Tampilan Halaman Kelola Petak Lahan

Admin hanya memiliki menu Pengguna, Petak, dan Akun. Halaman Kelola Pengguna dipakai untuk menambah dan menghapus akun Pemilik Kebun, sedangkan halaman Kelola Petak Lahan dipakai untuk mengisi luas petak utama dan petak pisang.
