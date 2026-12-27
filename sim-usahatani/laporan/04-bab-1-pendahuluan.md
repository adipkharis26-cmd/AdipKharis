# BAB I PENDAHULUAN

> Bagian bertanda **[isi nanti]** menunggu hasil wawancara dengan pemilik lahan (lihat `05-pertanyaan-untuk-bapak.md`).

## 1.1 Latar Belakang

Digitalisasi adalah pemanfaatan teknologi dan data digital agar suatu kegiatan dapat berjalan lebih efektif dan efisien. Pertanian perlu menerapkannya karena kebutuhan pangan terus naik, sedangkan lahan pertanian terus berkurang. Melalui digitalisasi, jalur pemasaran hasil pertanian yang selama ini kurang efektif diharapkan dapat diperbaiki. Petani juga diharapkan lebih mudah memperoleh informasi yang terbuka tentang harga produk, kondisi pasar, dan bahan baku sehingga dapat bekerja lebih efisien dan mandiri (Johan dkk., 2022).

Sistem Informasi Manajemen (SIM) pada intinya adalah cara mengolah data menjadi informasi. Sistem ini memberikan informasi yang tepat dan cepat kepada pengelola untuk mengambil keputusan. Dengan informasi tersebut, perencanaan, pengendalian, dan kegiatan sehari-hari organisasi dapat dijalankan dengan baik. Oleh karena itu, SIM merupakan bagian dari perencanaan dan pengendalian yang melibatkan orang, teknologi, dan tata cara kerja organisasi (Syahputra dkk., 2022).

Petani sebenarnya selalu menghitung untung dan rugi usahanya, meskipun tidak ditulis. Namun, banyak petani belum memahami pentingnya pembukuan dan analisis usaha tani. Penyebabnya adalah pengetahuan, keterampilan, sikap, dan kebiasaan petani dalam hal akuntansi serta analisis usaha tani yang masih rendah (Septiadi dkk., 2021).

Menurut Hermawan dkk. (2022), keuangan hasil panen di Desa Sidodadi belum dikelola dengan suatu sistem karena petani masih mencatatnya secara manual. Banyak petani mengeluhkan cara tersebut sebab menimbulkan kerugian yang tidak diduga. Untuk mengatasinya, peneliti membuat aplikasi keuangan pertanian berbasis web dengan metode *Research and Development* (RnD) model *waterfall*, mulai dari analisis kebutuhan sampai pengoperasian. Aplikasi tersebut memperoleh nilai 90,909% pada *black box testing* dan 85,42% pada angket pengguna serta ahli teknologi informasi, sehingga dinyatakan layak. Peneliti juga mengakui aplikasinya masih sederhana dan perlu dikembangkan agar hasilnya lebih baik.

Penelitian tersebut belum membahas usaha tani yang menanam beberapa komoditas secara bergiliran dalam satu lahan. Kondisi seperti itu terdapat di Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang, dengan luas **[isi nanti]**. Petak utama ditanami padi pada musim hujan dan jagung ketika curah hujan rendah secara bergantian, sedangkan petak kecil di sisinya ditanami pisang. Pekerjaan dilakukan pemilik bersama keluarga, dibantu 2–5 buruh harian saat tanam dan panen, lalu hasil panen dijual kepada pengepul. Pengeluaran selama ini dicatat dengan cara **[isi nanti]**, sehingga biaya tiap musim tanam sulit dipisahkan, biaya bersama seperti pajak lahan belum dibagi ke setiap tanaman, dan tenaga keluarga yang tidak dibayar belum ikut dihitung. Penelitian ini merancang Sistem Informasi Manajemen Keuangan Usaha Tani Padi, Jagung, dan Pisang Berbasis Web Responsif yang memisahkan biaya per komoditas dan per musim tanam, membagi biaya bersama menurut luas petak dan lama tanam, serta membandingkan Harga Pokok Produksi (HPP) dengan harga jual harian dari pengepul.

## 1.2 Rumusan Masalah

Berdasarkan latar belakang yang telah diuraikan, rumusan masalah dalam penelitian ini adalah sebagai berikut:

1. Bagaimana merancang sistem informasi berbasis web responsif untuk mencatat transaksi usaha tani per komoditas dan per musim tanam, termasuk pembagian biaya bersama?
2. Bagaimana merancang fitur pencatatan harga jual harian dari pengepul sebagai acuan nilai jual hasil panen?
3. Bagaimana merancang penyajian HPP, pendapatan, *Revenue Cost Ratio* (R/C *ratio*), dan laporan laba rugi per komoditas untuk mendukung keputusan pemilik lahan?

## 1.3 Tujuan dan Manfaat

### 1.3.1 Tujuan

Sesuai dengan rumusan masalah, tujuan penelitian ini adalah sebagai berikut:

1. Menghasilkan rancangan sistem pencatatan transaksi usaha tani per komoditas dan per musim tanam, termasuk pembagian biaya bersama.
2. Menghasilkan rancangan fitur harga jual harian yang dapat dibandingkan dengan HPP.
3. Menghasilkan rancangan laporan HPP, pendapatan, R/C *ratio*, dan laba rugi per komoditas sebagai pendukung keputusan.

### 1.3.2 Manfaat

Penelitian ini diharapkan memberikan manfaat sebagai berikut:

1. Bagi pemilik lahan, penelitian ini membantu mengetahui keuntungan setiap komoditas dan memberikan acuan harga saat menjual hasil panen kepada pengepul.
2. Bagi penulis, penelitian ini menjadi sarana menerapkan ilmu Sistem Informasi Manajemen, pemodelan *Unified Modeling Language* (UML), dan perancangan antarmuka pada masalah nyata.
3. Bagi akademik, penelitian ini dapat menjadi referensi perancangan sistem informasi keuangan untuk usaha tani yang menanam beberapa komoditas dalam satu lahan.

## 1.4 Batasan Masalah

Agar pembahasan lebih terarah, penelitian ini dibatasi pada hal-hal berikut:

1. Studi kasus dilakukan di Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang.
2. Komoditas yang dicakup adalah padi **[konfirmasi: padi gogo?]** dan jagung yang ditanam bergiliran, serta pisang sebagai komoditas pelengkap.
3. Periode analisis padi dan jagung adalah per musim tanam, sedangkan pisang per tahun.
4. Biaya bersama dibagi berdasarkan luas petak dan lama musim tanam.
5. Upah buruh harian dihitung sebagai biaya tunai, sedangkan tenaga kerja keluarga dihitung sebagai biaya yang diperhitungkan.
6. Harga jual harian diisi secara manual oleh pemilik berdasarkan informasi dari pengepul.
7. Pengguna sistem terdiri atas dua aktor, yaitu Admin dan Pemilik Kebun. Sistem diakses melalui peramban dan memerlukan koneksi internet.
8. Penelitian dibatasi pada perancangan berupa *use case diagram*, *activity diagram*, dan desain antarmuka di Figma, ditambah purwarupa web sederhana sebagai bukti bahwa rancangan dapat dijalankan. Sistem belum diuji pada banyak pengguna.
