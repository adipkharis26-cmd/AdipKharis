# BAB I PENDAHULUAN

> Bagian bertanda **[isi nanti]** menunggu hasil wawancara dengan pemilik lahan (lihat `05-pertanyaan-untuk-bapak.md`).

## 1.1 Latar Belakang

Digitalisasi adalah pemanfaatan teknologi dan data digital agar suatu kegiatan dapat berjalan lebih efektif dan efisien. Di bidang pertanian, digitalisasi sudah menjadi kebutuhan karena permintaan pangan terus meningkat, sedangkan luas lahan pertanian semakin berkurang. Melalui digitalisasi, petani diharapkan memperoleh informasi yang lebih terbuka mengenai harga hasil pertanian, kondisi pasar, dan bahan baku, sehingga usaha taninya menjadi lebih efisien dan petani dapat lebih mandiri (Johan dkk., 2022).

Sistem Informasi Manajemen (SIM) pada dasarnya berkaitan dengan pengolahan data menjadi informasi. SIM menyediakan informasi yang akurat dan tepat waktu bagi pengelola, sehingga keputusan lebih mudah diambil dan kegiatan perencanaan, pengendalian, serta operasional dapat berjalan efektif. SIM juga menjadi bagian dari seluruh kegiatan perencanaan dan pengendalian yang melibatkan manusia, teknologi, dan prosedur dalam suatu organisasi (Syahputra dkk., 2022).

Petani selalu memperhitungkan untung dan rugi dari usahanya, meskipun perhitungan tersebut tidak dituliskan. Di Desa Otak Rarangan, Kabupaten Lombok Timur, petani belum memahami pentingnya pembukuan dan analisis usaha tani. Kondisi ini disebabkan oleh masih rendahnya perilaku, sikap, pengetahuan, dan keterampilan petani dalam hal akuntansi dan analisis usaha tani (Septiadi dkk., 2021).

Menurut Hermawan dkk. (2022), Desa Sidodadi, Kabupaten Blitar, belum memiliki sistem pengelolaan keuangan hasil panen. Petani di desa tersebut masih mencatat keuangan secara manual dan sering mengeluhkan kerugian tak terduga yang dapat berujung pada gagal panen atau hasil yang kurang dari harapan. Penelitian tersebut membangun aplikasi keuangan pertanian berbasis web dengan metode *Research and Development* (R&D) model *waterfall*, yang terdiri atas tahap penentuan kebutuhan, analisis, desain, pengodean, pengujian, dan operasi. Aplikasi tersebut memperoleh hasil pengujian *black box* sebesar 90,909% dan penilaian pengguna serta ahli teknologi informasi sebesar 85,42%, sehingga dinyatakan layak. Penulisnya juga menyatakan bahwa aplikasi tersebut masih sangat sederhana dan perlu dikembangkan dengan kriteria yang lebih luas.

Penelitian tersebut belum membahas usaha tani yang menanam beberapa komoditas secara bergiliran dalam satu lahan. Kondisi seperti itu terdapat di Lahan Tegal Miring, Desa Sidomulyo, Kabupaten Batang, dengan luas **[isi nanti]**. Petak utama ditanami padi pada musim hujan dan jagung ketika curah hujan rendah secara bergantian, sedangkan petak kecil di sisinya ditanami pisang. Pekerjaan dilakukan pemilik bersama keluarga, dibantu 2–5 buruh harian saat tanam dan panen, lalu hasil panen dijual kepada pengepul. Pengeluaran selama ini dicatat dengan cara **[isi nanti]**, sehingga biaya tiap musim tanam sulit dipisahkan, biaya bersama seperti pajak lahan belum dibagi ke setiap tanaman, dan tenaga keluarga yang tidak dibayar belum ikut dihitung. Penelitian ini merancang Sistem Informasi Manajemen Keuangan Usaha Tani Multi-Komoditas Berbasis Web Responsif yang memisahkan biaya per komoditas dan per musim tanam, membagi biaya bersama menurut luas petak dan lama tanam, serta membandingkan Harga Pokok Produksi (HPP) dengan harga jual harian dari pengepul.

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
3. Bagi akademik, penelitian ini dapat menjadi referensi perancangan sistem informasi keuangan untuk usaha tani multi-komoditas.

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
